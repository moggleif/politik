#!/usr/bin/env python3
"""Hämtar årskurs 9-resultaten per skolenhet i Kungsbacka ur Skolverket.

Sidan "Grundskolorna i årskurs 9" följer varje skola i nian över tid, och
hämtar därför två rapporter i Skolverkets exporttjänst – samma tjänst som
ämnesbetygen och kullkedjan, men på *skolenhetsnivå*:

  139  Grundskola – Slutbetyg årskurs 9, samtliga elever.
       Genomsnittligt meritvärde (17 ämnen), andel som uppfyllt
       betygskriterierna i alla ämnen och andel behöriga till
       yrkesprogram, per skolenhet, med antal elever.
    5  Grundskola – Behörighet till gymnasieskolan, fr.o.m. 2011.
       Andel behöriga till yrkesprogram och till de tre
       högskoleförberedande programgrupperna, per skolenhet och kön.
       Bara raden för "Samtliga" används här.

  https://siris.skolverket.se/siris/reports/export_api/runexport/
      ?pFormat=csv&pExportID=<rapport>&pAr=<år>&pKommun=1384&pFlikar=0

`pAr` är det år eleverna gick ut nian (läsåret 2025/26 är 2026).
Urvalet är skolkommun, alltså alla skolenheter som ligger i Kungsbacka –
även de fristående. Rapport 139 ("samtliga elever") är den som också tar
med nyinvandrade; systerrapporten 110 utan dem ger lägre spridning men
inte de siffror som skolorna själva möts av.

**Skolenheter, inte skolor.** Skolverket redovisar per skolenhet, och en
skola kan bestå av flera enheter (Varlaskolan Nord/Syd/Sydväst) eller byta
enhetskod när den byter namn eller årskurser. Att föra ihop enheterna till
skolor är ett arbete för byggskriptet (`build_grundskolor.py`, och
`program.py` för själva mappningen) – här sparas enheterna som de kommer.

Prickningen bevaras: `..` = färre än tio elever, `.` = uppgiften saknas,
`~100` = 1–4 elever saknade måttet. Värdet blir då `null` och tecknet
sparas under `markor`, så att det går att skilja från "fanns inte".

Hellre stanna än spara fel: kolumnrubrikerna kontrolleras mot de
förväntade, och de två rapporterna kontrolleras mot varandra (samma
enhet ska ha samma andel behöriga till yrkesprogram i båda).

**Kommunsnitt.** Rapport 138 och 53 är motsvarigheterna till 139 och 5 på
kommunnivå, med en rad för samtliga skolor i Kungsbacka och en för de
kommunala respektive fristående. De sparas under `snitt` och används som
snittlinjer: Skolverkets eget tal, inte ett medelvärde av skolorna. Rikssnitt
finns inte som egen rad i exporten och hämtas inte.

Filerna sparas som data/grundskolor/grundskolor_<år>.json.

Rubrikerna står i grundskolor_rubriker.py, enheterna läses i
grundskolor_enheter.py och kommunen som helhet i grundskolor_kommunen.py;
här hämtas rapporterna och årsfilerna skrivs.

Körs:  python3 scripts/hamta_grundskolor.py            (alla år)
       python3 scripts/hamta_grundskolor.py --ar 2026  (ett år)
"""

import argparse
import json
from datetime import date
from pathlib import Path

import skolverket
from grundskolor_enheter import BEHORIGHET, BETYG, enheterna, lasa_rapport
from grundskolor_kommunen import kommunens_snitt
from hamtning import las_aren
from skolverket import KOMMUN, KOMMUNNAMN

ROT = Path(__file__).resolve().parent.parent

KOMMUN_BETYG_ID = 138
KOMMUN_BEHORIGHET_ID = 53
FORSTA_AR = 2017          # tio läsår: 2016/17–2025/26

RAPPORTTITLAR = {
    BETYG.id: "Grundskola – Slutbetyg årskurs 9, samtliga elever",
    BEHORIGHET.id: "Grundskola – Behörighet till gymnasieskolan, fr.o.m. 2011",
    KOMMUN_BETYG_ID: "Grundskola – Slutbetyg årskurs 9, samtliga elever "
                     "(Kungsbacka som helhet)",
    KOMMUN_BEHORIGHET_ID: "Grundskola – Behörighet till gymnasieskolan "
                          "(Kungsbacka som helhet)",
}


def rapportens_rader(rapport: int, ar: int) -> list:
    return skolverket.rader_i(skolverket.hamta_csv(rapport, ar))


def lasa_kommun(ar: int, lasar: str) -> dict:
    """Kungsbacka som helhet, per huvudmannatyp, ur rapport 138 och 53."""
    rapporter = (rapportens_rader(KOMMUN_BETYG_ID, ar),
                 rapportens_rader(KOMMUN_BEHORIGHET_ID, ar))
    for rader, rapport in zip(rapporter, (KOMMUN_BETYG_ID, KOMMUN_BEHORIGHET_ID)):
        if skolverket.lasar_ur(rader, "Valt läsår") != lasar:
            raise SystemExit(f"{ar}: rapport {rapport} gäller ett annat läsår")
    return kommunens_snitt(rapporter, ar)


def kallor(ar: int) -> list:
    return [{"rapport": rapport, "rapportTitel": titel,
             "kallaUrl": skolverket.export_url(rapport, ar)}
            for rapport, titel in RAPPORTTITLAR.items()]


def arsfil(ar: int, lasar: str, enheter: list) -> dict:
    return {
        "ar": ar,
        "lasar": lasar,
        "kommun": KOMMUNNAMN,
        "kommunkod": KOMMUN,
        "niva": "Skolenhet, skolkommun Kungsbacka",
        "kallor": kallor(ar),
        "snitt": lasa_kommun(ar, lasar),
        "kalla": "Skolverket, utbildningsstatistik",
        "statistikUrl": skolverket.STATISTIK_URL,
        "hamtad": date.today().isoformat(),
        "enheter": enheter,
    }


def lasa_ar(ar: int) -> dict | None:
    rader_b = rapportens_rader(BETYG.id, ar)
    betyg = lasa_rapport(rader_b, BETYG)
    if not betyg:
        return None
    lasar = skolverket.lasar_ur(rader_b, "Valt läsår")
    rader_h = rapportens_rader(BEHORIGHET.id, ar)
    behorighet = lasa_rapport(rader_h, BEHORIGHET)
    if skolverket.lasar_ur(rader_h, "Valt läsår") != lasar:
        raise SystemExit(f"{ar}: rapporterna gäller olika läsår")
    return arsfil(ar, lasar, enheterna(betyg, behorighet, ar))


def argument():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--ar", type=int, help="hämta bara det här året")
    p.add_argument("--tom", type=int, default=date.today().year,
                   help="sista år att försöka med")
    return p.parse_args()


def main() -> None:
    args = argument()
    ut = ROT / "data" / "grundskolor"
    ut.mkdir(parents=True, exist_ok=True)
    ar_lista = [args.ar] if args.ar else range(FORSTA_AR, args.tom + 1)
    skrivna = 0
    for ar, data in las_aren(ar_lista, lasa_ar):
        fil = ut / f"grundskolor_{ar}.json"
        fil.write_text(json.dumps(data, ensure_ascii=False, indent=1) + "\n",
                       encoding="utf-8")
        print(f"  {ar} ({data['lasar']}): {len(data['enheter'])} skolenheter "
              f"→ {fil.name}")
        skrivna += 1
    print(f"Skrev {skrivna} läsår till {ut}")


if __name__ == "__main__":
    main()
