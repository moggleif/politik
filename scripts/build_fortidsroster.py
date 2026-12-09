#!/usr/bin/env python3
"""Bygger docs/data-fortidsroster/<kod>.json: förtidsröstningen i varje
kommun, varje län och riket, dag för dag, ställd mot förra riksdagsvalet,
samt docs/data-fortidsroster/index.json med områdeslistan till sidans
väljare.

Läser:
  data/fortidsroster/mottagna_<år>.csv    (från hamta_fortidsroster.py,
                                           Valmyndighetens filer orörda)
  data/fortidsroster/hamtad.json          (när varje fil senast ändrades)
  data/fortidsroster/rostberattigade.json (från hamta_rostberattigade.py)
  data/fortidsroster/angerroster.json     (avskrift ur Valmyndighetens
                                           erfarenhetsrapport; rikssiffror)
  data/fortidsroster/prognos.json         (den engångsprognos som ställdes
                                           en gång av gor_prognos.py; läggs
                                           in oförändrad hos de områden den
                                           gäller, och räknas aldrig om här)

Skriver:
  docs/data-fortidsroster/<kod>.json      kommun (fyra siffror), län (två)
                                           eller riket ("00")
  docs/data-fortidsroster/index.json

Valen ligger inte på samma kalenderdatum – valdagen 2026 är söndagen
den 13 september, 2022 var den söndagen den 11 september – så åren
jämförs på **dagar kvar till valdagen**, med valdagen som 0. Då hamnar
samma veckodag på samma plats i alla serierna, vilket spelar roll:
röstmottagningen dippar tydligt de dagar lokalerna har kortare öppettider.

Dagar som ännu inte inträffat står som 0 i Valmyndighetens fil och
utelämnas här i stället för att ritas som nollor. Regeln följer
tidsstämpeln i hamtad.json: dagar före hämtningsdagen tas med,
hämtningsdagen själv bara om den har röster, senare dagar utelämnas.

Vilken dag som *pågår* (och därför har en ofullständig siffra – filen
uppdateras kl. 06 och 14) avgörs inte här utan i webbläsaren, som vet
vilken dag det är när sidan laddas. Byggskriptet lämnar bara fakta.

Områdena och deras adresser ligger i fortidsroster_omraden.py, ett val i
ett område i fortidsroster_val.py.

Körs:  python3 scripts/build_fortidsroster.py
"""

from dataclasses import dataclass
from pathlib import Path

from filer import lasa_json, skriv_json
from fortidsroster_omraden import RIKET, omradesregister, rader_for
from fortidsroster_val import Uttag, bygg_val
from hamta_fortidsroster import tolka_csv

ROT = Path(__file__).resolve().parent.parent
IN_MAPP = ROT / "data" / "fortidsroster"
UT_MAPP = ROT / "docs" / "data-fortidsroster"

# Området sidan visar när adressraden inte säger något annat
STANDARD_OMRADE = "1384"   # Kungsbacka
ORDNING = {"riket": 0, "lan": 1, "kommun": 2}


@dataclass(frozen=True)
class Indata:
    """Indatafilerna. csvs är {år: (datum, rader)} som tolka_csv ger dem,
    hamtad {år: tidsstämpel}; de tre sista är None när filen saknas."""
    csvs: dict
    hamtad: dict
    rostberattigade: dict | None = None
    angerroster: dict | None = None
    prognos: dict | None = None

    def uttag(self, omrade: dict):
        """Områdets uttag år för år, bara de år området har lokaler."""
        rb_val = (self.rostberattigade or {}).get("val", {})
        for ar in sorted(self.csvs):
            datum, rader = self.csvs[ar]
            egna = rader_for(omrade, rader)
            if egna:
                yield Uttag(ar, datum, egna, self.hamtad[str(ar)], rb_val.get(str(ar)))


def prognos_for(omrade: dict, prognos) -> dict:
    """Den ställda prognosen för ett område, om den gäller området.
    Innehållet följer med oförändrat – det här skriptet räknar inte om
    den, och ska inte göra det: den är ställd en gång, vid en dag som
    står i filen, och ska gå att jämföra med utfallet efteråt."""
    if not prognos:
        return None
    egen = prognos.get("omraden", {}).get(omrade["kod"])
    if not egen:
        return None
    ut = {k: v for k, v in prognos.items() if k != "omraden"}
    ut.update(egen)
    return ut


def bygg_omrade(omrade: dict, indata: Indata) -> dict:
    val = {str(u.ar): bygg_val(omrade, u) for u in indata.uttag(omrade)}
    aren = sorted(int(a) for a in val)
    aktuellt = val[str(aren[-1])]
    return {
        "kod": omrade["kod"],
        "omrade": omrade["namn"],
        "typ": omrade["typ"],
        "lan": omrade["lan"],
        "kalla": "Valmyndigheten",
        "kallaUrl": aktuellt["sidaUrl"],
        "aktuellt": aren[-1],
        "forra": aren[-2] if len(aren) > 1 else None,
        "senastUppdaterad": aktuellt["hamtad"],
        "preliminarTom": aktuellt["preliminarTom"],
        "val": val,
        "angerroster": indata.angerroster,
        "prognos": prognos_for(omrade, indata.prognos),
    }


def bygg(indata: Indata) -> tuple:
    """Hela utdatan som en ren funktion av indatafilerna, så att den går
    att kontrollräkna i testerna: ({kod: områdesfil}, index)."""
    register = omradesregister(indata.csvs)
    filer = {kod: bygg_omrade(o, indata) for kod, o in register.items()}
    index = {
        "standard": STANDARD_OMRADE,
        "senastUppdaterad": filer[RIKET]["senastUppdaterad"],
        "omraden": [
            {"kod": o["kod"], "namn": o["namn"], "typ": o["typ"], "lan": o["lan"],
             "slug": o["slug"]}
            for o in sorted(register.values(),
                            key=lambda o: (ORDNING[o["typ"]], o["namn"]))
        ],
    }
    return filer, index


def las_om_finns(namn: str):
    fil = IN_MAPP / namn
    return lasa_json(fil) if fil.exists() else None


def las_indata() -> Indata:
    csvs = {}
    for f in sorted(IN_MAPP.glob("mottagna_*.csv")):
        ar = int(f.stem.split("_")[1])
        csvs[ar] = tolka_csv(f.read_bytes())
    if not csvs:
        raise SystemExit("Inga datafiler i data/fortidsroster/")
    return Indata(csvs, lasa_json(IN_MAPP / "hamtad.json"),
                  las_om_finns("rostberattigade.json"),
                  las_om_finns("angerroster.json"),
                  las_om_finns("prognos.json"))


def skriv_filer(filer: dict, index: dict) -> set:
    """Skriver områdesfilerna och index och tar bort filer som blivit över."""
    UT_MAPP.mkdir(parents=True, exist_ok=True)
    skrivna = set()
    for kod, inneh in filer.items():
        skriv_json(UT_MAPP / f"{kod}.json", inneh)
        skrivna.add(f"{kod}.json")
    skriv_json(UT_MAPP / "index.json", index)
    skrivna.add("index.json")
    for gammal in UT_MAPP.glob("*.json"):
        if gammal.name not in skrivna:
            gammal.unlink()
            print(f"Tog bort {gammal.relative_to(ROT)}")
    return skrivna


def main() -> None:
    filer, index = bygg(las_indata())
    skrivna = skriv_filer(filer, index)
    r = filer[RIKET]["val"][str(filer[RIKET]["aktuellt"])]
    s = filer[STANDARD_OMRADE]["val"][str(filer[STANDARD_OMRADE]["aktuellt"])]
    print(f"Skrev {len(skrivna)} filer i {UT_MAPP.relative_to(ROT)}/: "
          f"riket {r['total']} och {s['omrade']} {s['total']} förtidsröster "
          f"{r['ar']}, {len(r['dagar'])} dagar")


if __name__ == "__main__":
    main()
