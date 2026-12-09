#!/usr/bin/env python3
"""Hämtar nyckeltal ur Kolada, för Kungsbacka och riket.

Tre delar, som svarar på olika frågor och därför skrivs till var sin fil:

  --del kostnader   Vad grundskolan kostar per elev (kostnadssidan)
  --del resurser    Vad kommunen valt att lägga, jämfört med vad
                    strukturen motiverar (resurssidan)
  --del invanare    Hur många invånare som är 15 och 16 år den 31
                    december (feriejobbssidan: hur många som kunde söka)

Gemensamt för alla: samma API, samma två områden, och talen oavrundade.

Kolada drivs av Rådet för främjande av kommunala analyser (RKA) och
samlar kommunernas nyckeltal. Kostnadsnyckeltalen bygger på kommunernas
räkenskapssammandrag och är samma underlag som Skolverket publicerar –
men Kolada redovisar också **riket** som ett eget område (kommunkod
0000), och gör det oavrundat. Det är därför sidans huvudkälla:
riksgenomsnittet blir ett publicerat tal i stället för ett vi räknar
fram själva, och Kungsbacka går att ställa mot det utan mellanled.

Två sätt att räkna kostnaden hämtas, för att de svarar på olika frågor:

  hemkommun (N15006)  Vad kommunen lägger på de elever som *bor* i
                      kommunen, oavsett var de går i skolan – alltså
                      inklusive ersättning till fristående skolor och
                      andra kommuner, och inklusive skolskjuts.
  kommunal (N15008)   Vad kommunens *egna* skolor kostar, per elev i dem.
                      Skolskjuts ingår inte. Det är det mått Skolverket
                      publicerar, och det enda som går att bryta ned på
                      kostnadsslag.

Kostnadsslagen (undervisning, lokaler, måltider, lärverktyg, elevhälsa,
övrigt) hör till det senare måttet och summerar till det.

Kostnadstalen är i löpande priser; omräkningen till fasta priser görs i
bygget, med KPI från hamta_kpi.py.

RESURSDELEN

Kostnad per elev svarar på vad skolan kostade, inte på vad kommunen
valde. Talet rör sig när elevantalet ändras, när avtalen höjer lönerna
och när priserna stiger – ingenting av det är ett beslut. Resursdelen
hämtar de mått som ligger närmare beslutet:

  avvikelseProcent (N15001)  Hur mycket kommunen lägger över eller under
                             sin referenskostnad – det utjämningssystemet
                             räknar fram att en kommun med den här
                             demografin och strukturen förväntas lägga.
                             Det som återstår när omständigheterna räknats
                             bort är ungefär det utrymme där kommunen
                             bestämmer själv.
  avvikelseMkr (N15045)      Samma avvikelse i pengar i stället för
                             procent. Procenten ger riktningen, kronorna
                             storleken.
  faktisk (U15011)           Kommunens *nettokostnad* per elev, F–9 – alltså
                             efter intäkter, avgifter och riktade
                             statsbidrag. Det är kommunens egna pengar.
  referens (N15058)          Referenskostnaden per elev, samma avgränsning.

Att det ska vara nettokostnaden och inte bruttokostnaden är avgörande, och
lätt att få om bakfoten: avvikelsen är definierad mot nettokostnaden, och
Kungsbackas bruttokostnad per elev ligger *över* referenskostnaden samtidigt
som nettokostnaden ligger under den. Ritas fel serie motsäger sidan sig
själv. Kvoten nettokostnad/referenskostnad − 1 ska ge exakt avvikelsen; ett
test räknar av det mot alla år.
  andelDrift (N10103)        Grundskolans andel av kommunens totala
                             driftkostnad. Inom kommunens budget är det
                             nollsummespel: mer till skolan är mindre till
                             något annat.
  perInvanare (N15025)       Grundskolans kostnad per invånare, F–9. För
                             riket blir det, ställt mot BNP, ett mått på
                             om måttstocken själv rört sig: avvikelsen
                             mäts mot en referenskostnad som räknas fram
                             ur vad kommunerna lägger, så drar alla ner
                             samtidigt sjunker referensen med dem.

**Inget av resursmåtten ska prisomräknas.** Varje tal är en jämförelse
inom samma år – en kvot eller en differens där inflationen finns i båda
leden och tar ut sig själv. Det är därför de är robustare än kronor per
elev när frågan gäller vad politiken beslutat, och därför resurssidan
inte läser KPI-filen alls.

Två varningar som hör till avvikelsen och som sidan skriver ut: den mäter
inte bara politisk vilja (också effektivitet, kostnadsstruktur som
modellen inte träffar och redovisningspraxis), och referenskostnads-
modellen har byggts om under periodens gång – 2014 och 2020 – vilket
flyttar avvikelsen utan att kommunen gjort något.

Riket saknas för avvikelsemåtten, och det är riktigt: rikets avvikelse är
noll per konstruktion. Nollinjen *är* riket.

API:t (v3; v2 är avvecklat):

  https://api.kolada.se/v3/data/kpi/<nyckeltal>/municipality/<kommuner>

Resultatet sparas till data/kolada/<del>_grundskola.json, med nyckeltalens
egna definitioner så att sidorna kan visa vad varje serie faktiskt mäter.
Nyckeltalen och delarna står i `kolada_nyckeltal.py`.

Körs:  python3 scripts/hamta_kolada.py                  (båda delarna)
       python3 scripts/hamta_kolada.py --del resurser   (en av dem)
"""

import argparse
from datetime import date
from pathlib import Path

from filer import skriv_json
from hamtning import hamta_json
from kolada_nyckeltal import DELAR, OMRADEN

ROT = Path(__file__).resolve().parent.parent

API = "https://api.kolada.se/v3"
# Mänsklig ingång till samma siffror, för källförteckningen på hemsidan.
KOLADA_URL = "https://www.kolada.se/"


def hamta_definitioner(nyckeltal: list) -> dict:
    """Nyckeltalens titel och definition, som de står i Kolada."""
    svar = hamta_json(f"{API}/kpi/{','.join(nyckeltal)}")
    return {k["id"]: {"titel": k["title"],
                      "definition": " ".join(k["description"].split()),
                      "kalla": k.get("auspice"),
                      "publicerad": k.get("publication_date")}
            for k in svar.get("values", [])}


def varden(rad: dict):
    """Postens värden för hela befolkningen; poster utan värde (status
    "Missing") hoppas över i stället för att bli nollor."""
    for v in rad.get("values", []):
        if v.get("gender") in (None, "T") and v.get("value") is not None:
            yield v["value"]


def lagg_till_sidan(ut: dict, svar: dict) -> None:
    for rad in svar.get("values", []):
        for varde in varden(rad):
            (ut.setdefault(rad["kpi"], {})
               .setdefault(rad["municipality"], {})[str(rad["period"])]) = varde


def hamta_serier(nyckeltal: list, omraden: list) -> dict:
    """{nyckeltal: {kommunkod: {år: värde}}}, oavrundat.

    Kolada svarar med en post per nyckeltal, område och år, och sidbryter
    svaret (högst 5000 poster åt gången) – nästa sida pekas ut av
    `next_url`, som följs tills den tar slut. Serierna är inte
    könsuppdelade."""
    url = (f"{API}/data/kpi/{','.join(nyckeltal)}"
           f"/municipality/{','.join(omraden)}?per_page=5000")
    ut = {}
    while url:
        svar = hamta_json(url)
        lagg_till_sidan(ut, svar)
        url = svar.get("next_url") if svar.get("values") else None
    return ut


def nyckeltalspost(m: dict, definition: dict, serie: dict, koder: list) -> dict:
    """Måttet med Koladas titel och definition och en serie per område."""
    return {**m, "definition": definition.get("definition"), "koladaTitel": definition.get("titel"),
            "omraden": {kod: dict(sorted(serie.get(kod, {}).items())) for kod in koder}}


def bygg_del(del_: dict) -> tuple:
    """Hämtar en del och returnerar (utdata, sökväg)."""
    nyckeltal = [m["kolada"] for m in del_["nyckeltal"]]
    koder = [o["kod"] for o in OMRADEN]
    definitioner = hamta_definitioner(nyckeltal)
    serier = hamta_serier(nyckeltal, koder)
    saknade = [n for n in nyckeltal if n not in serier]
    if saknade:
        raise SystemExit(f"Kolada svarade utan data för {', '.join(saknade)} – "
                         "nyckeltalen kan ha bytt beteckning.")
    poster = [nyckeltalspost(m, definitioner.get(m["kolada"], {}), serier[m["kolada"]], koder)
              for m in del_["nyckeltal"]]
    return {"omraden": OMRADEN, "matt": del_["matt"], "kalla": del_["kalla"], "kallaUrl": KOLADA_URL,
            "apiUrl": f"{API}/data/kpi/{','.join(nyckeltal)}/municipality/{','.join(koder)}",
            "hamtad": date.today().isoformat(), "nyckeltal": poster}, ROT / "data" / "kolada" / del_["fil"]


def seriens_rad(rad: dict, kod: str, varden: dict) -> str:
    """En rad per serie. Saknad riketserie är riktigt för avvikelsemåtten:
    rikets avvikelse är noll per konstruktion."""
    if not varden:
        return f"  {rad['kolada']} {rad['nyckel']:17s} {kod}: inga år"
    ar = sorted(varden)
    return (f"  {rad['kolada']} {rad['nyckel']:17s} {kod}: "
            f"{ar[0]}–{ar[-1]} ({len(ar)} år), senast {varden[ar[-1]]:.1f}")


def skriv_del(ut: dict, utfil: Path) -> None:
    utfil.parent.mkdir(parents=True, exist_ok=True)
    skriv_json(utfil, ut)
    print(f"Skrev {len(ut['nyckeltal'])} nyckeltal till {utfil}")
    for rad in ut["nyckeltal"]:
        for kod, serie in rad["omraden"].items():
            print(seriens_rad(rad, kod, serie))


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--del", dest="delen", choices=sorted(DELAR),
                   help="hämta bara den här delen (standard: alla)")
    args = p.parse_args()
    for namn in [args.delen] if args.delen else sorted(DELAR):
        skriv_del(*bygg_del(DELAR[namn]))


if __name__ == "__main__":
    main()
