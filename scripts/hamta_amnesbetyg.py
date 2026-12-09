#!/usr/bin/env python3
"""Hämtar slutbetygen per ämne i årskurs 9 ur Skolverkets exporttjänst.

Skolverket publicerar varje höst hur niondeklassarna klarade varje enskilt
ämne: genomsnittlig betygspoäng och andelen som fick godkänt (A–E).
Statistiken börjar läsåret 2012/13.

Samma exporttjänst som slutbetygen från gymnasiet använder, men rapport 92
i stället för 88:

  https://siris.skolverket.se/siris/reports/export_api/runexport/
      ?pFormat=csv&pExportID=92&pAr=<år>&pKommun=1384&pFlikar=0

`pAr` är det år eleverna gick ut nian och `pKommun` skolkommunen. Ett år
som ännu inte publicerats svarar med en tom tabell i stället för ett fel –
hämtningen stannar då av sig själv. Läsåret publiceras i november.

**Kommunnivå, inte skolenhet.** Rapport 92 redovisar hela kommunen; det
finns en systerrapport (93) per skolenhet som medvetet inte används här.
Urvalet är skolkommun, alltså alla skolor som ligger i Kungsbacka –
även de fristående.

Filerna sparas som data/amnesbetyg/amnesbetyg_<år>.json, ett läsår per fil.
Alla tre huvudmannatyper som rapporten redovisar sparas (Samtliga,
Kommunal, Enskild); sidan använder Samtliga.

Körs:  python3 scripts/hamta_amnesbetyg.py            (alla år)
       python3 scripts/hamta_amnesbetyg.py --ar 2025  (ett år)
"""

from datetime import date
from pathlib import Path

import skolverket
from filer import skriv_json
from hamtning import las_aren
from skolverket import KOMMUN, KOMMUNNAMN, tal

ROT = Path(__file__).resolve().parent.parent

EXPORT_ID = 92
FORSTA_AR = 2013

# Kolumnernas ordning i CSV:en. Rubrikraden är tvådelad (en rad med
# grupprubriker och en med kolumnnamn), så positionerna läses direkt.
KOL = {
    "kommun": 0, "kommunkod": 1, "huvudman": 4, "amne": 5,
    "antal": 6, "antalFlickor": 7, "antalPojkar": 8,
    "betygspoang": 9, "andelAE": 10,
    "betygspoangFlickor": 11, "andelAEFlickor": 12,
    "betygspoangPojkar": 13, "andelAEPojkar": 14,
}
TAL_FALT = [k for k in KOL if k not in ("kommun", "kommunkod", "huvudman", "amne")]


def ar_kommunens(rad: list) -> bool:
    return (len(rad) > KOL["andelAEPojkar"] and rad[KOL["kommun"]] == KOMMUNNAMN
            and rad[KOL["kommunkod"]] == KOMMUN)


def amnespost(rad: list) -> dict:
    betygspoang = rad[KOL["betygspoang"]]
    return {
        "amne": rad[KOL["amne"]].strip(),
        "huvudman": rad[KOL["huvudman"]].strip(),
        # Behåll originaltecknet, så att '..' (dolt) går att skilja
        # från '.' (saknas) längre fram i bygget.
        "markor": betygspoang.strip() if tal(betygspoang) is None else None,
        **{falt: tal(rad[KOL[falt]]) for falt in TAL_FALT},
    }


def lasa_ar(ar: int) -> dict | None:
    rader = skolverket.rader_i(skolverket.hamta_csv(EXPORT_ID, ar))
    amnen = [amnespost(rad) for rad in rader if ar_kommunens(rad)]
    if not amnen:
        return None
    return {
        "ar": ar,
        "lasar": skolverket.lasar_ur(rader, "Valt läsår"),
        "kommun": KOMMUNNAMN,
        "kommunkod": KOMMUN,
        "niva": "Skolkommun, samtliga skolor i kommunen",
        "rapportTitel": "Grundskola – Slutbetyg per ämne årskurs 9",
        "kalla": "Skolverket, utbildningsstatistik",
        "kallaUrl": skolverket.export_url(EXPORT_ID, ar),
        "statistikUrl": skolverket.STATISTIK_URL,
        "hamtad": date.today().isoformat(),
        "amnen": amnen,
    }


def main() -> None:
    aren = skolverket.arsval(__doc__, FORSTA_AR)
    ut = ROT / "data" / "amnesbetyg"
    ut.mkdir(parents=True, exist_ok=True)
    skrivna = 0
    for ar, data in las_aren(aren, lasa_ar):
        fil = ut / f"amnesbetyg_{ar}.json"
        skriv_json(fil, data)
        samtliga = [a for a in data["amnen"] if a["huvudman"] == "Samtliga"]
        print(f"  {ar} ({data['lasar']}): {len(samtliga)} ämnen → {fil.name}")
        skrivna += 1
    print(f"Skrev {skrivna} läsår till {ut}")


if __name__ == "__main__":
    main()
