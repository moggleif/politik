#!/usr/bin/env python3
"""Hämtar andelen med minst E i de gymnasiegemensamma kurserna ur Skolverket.

Skolverkets rapport *Avgångselever, nationella program* finns i två
versioner i exporttjänsten: 88 per skolenhet (den hamta_slutbetyg.py
läser) och 89 per kommun. Båda har, utöver examen och betygspoäng, en
kolumn per gymnasiegemensam kurs: andelen avgångselever med minst
betyget E i Engelska 5, Historia 1, Idrott och hälsa 1, Matematik 1,
Naturvetenskap 1, Religionskunskap 1, Samhällskunskap 1, Svenska 1,
Svenska som andraspråk 1 och gymnasiearbetet. Här läses rapport 89:

  https://siris.skolverket.se/siris/reports/export_api/runexport/
      ?pFormat=csv&pExportID=89&pAr=<år>&pKommun=<kommun>&pFlikar=0

  pAr       det år eleverna gick ut, alltså läsårets senare halva
  pKommun   1384 = Kungsbacka; tom ger alla kommuner, en rad per kommun

**Kungsbacka** sparas rad för rad, alla tre huvudmannatyper (Samtliga,
Kommunal, Enskild). Kommunal är nämndens egna skolor, och de talen är
samma som tabellen över kursbetyg i nämndens huvudmannarapport.

**Riket** finns inte som egen rad i rapporten. Det räknas fram ur
kommunernas rader i kursbetyg_riket.py, som också beskriver hur.

Andelens nämnare är avgångseleverna, och antalet sparas, så att sidan
kan visa hur många elever ett värde bygger på. Prickningen sparas som den
står: ".." färre än tio elever, "." uppgiften saknas – Naturvetenskap 1
läses till exempel inte på Natur- och Teknikprogrammen.

Filerna sparas som data/kursbetyg/kursbetyg_<år>.json, ett läsår per fil.

Körs:  python3 scripts/hamta_kursbetyg.py            (alla år)
       python3 scripts/hamta_kursbetyg.py --ar 2026  (ett år)
"""

from datetime import date
from pathlib import Path

import skolverket
from filer import skriv_json
from hamtning import las_aren
from kursbetyg_riket import riket
from skolverket import KOMMUN, tal

ROT = Path(__file__).resolve().parent.parent

EXPORT_ID = 89
FORSTA_AR = 2014         # rapporten börjar läsåret 2013/14

RUBRIKER = {"kommun": "Kommun", "kommunkod": "Kommun-kod",
            "huvudman": "Typ av huvudman", "program": "Program", "antal": "Totalt antal"}
KURSER = ["Eng 5", "Historia 1", "Idrott 1", "Ma 1", "Na 1", "Re 1", "Sam 1",
          "Sv 1", "Sv andraspr. 1", "Gymnarb."]


def tabell(text: str) -> tuple:
    """(dataraderna, {fält: kolumn}, {kurs: kolumn}) ur en rapport."""
    rader = skolverket.rader_i(text)
    start = skolverket.rubrikrad(rader, "Kommun")
    namn = [c.strip() for c in rader[start]]
    kol = skolverket.kolumner(namn, RUBRIKER, EXPORT_ID)
    kurser = skolverket.kolumner(namn, {k: k for k in KURSER}, EXPORT_ID)
    langd = max(kurser.values()) + 1
    data = [r for r in rader[start + 1:] if len(r) >= langd]
    return data, kol, kurser


def prickar(rad: list, kurser: dict) -> dict:
    """Kursernas prickning, bara för de kurser som har en."""
    return {k: rad[i].strip() for k, i in kurser.items() if tal(rad[i]) is None}


def kommunrad(rad: list, kol: dict, kurser: dict) -> dict:
    antal = rad[kol["antal"]]
    return {
        "huvudman": rad[kol["huvudman"]].strip(),
        "program": rad[kol["program"]].strip(),
        "antal": tal(antal),
        "antalPrickat": antal.strip() if tal(antal) is None else None,
        "andelar": {k: tal(rad[i]) for k, i in kurser.items()},
        "prickar": prickar(rad, kurser),
    }


def kungsbackas(rader: list, kol: dict, kurser: dict) -> list:
    return [kommunrad(r, kol, kurser) for r in rader if r[kol["kommunkod"]] == KOMMUN]


def las_ar(ar: int) -> dict | None:
    text = skolverket.hamta_csv(EXPORT_ID, ar)
    egna = kungsbackas(*tabell(text))
    if not egna:
        return None
    alla, kol_r, kurser_r = tabell(skolverket.hamta_csv(EXPORT_ID, ar, kommun=""))
    return {
        "ar": ar,
        "lasar": skolverket.lasar_ur(skolverket.rader_i(text), "Valt läsår"),
        "kommun": skolverket.KOMMUNNAMN,
        "kommunkod": KOMMUN,
        "rapportTitel": "Gymnasieskola – Avgångselever, nationella program, per kommun",
        "kalla": "Skolverket, utbildningsstatistik",
        "kallaUrl": skolverket.export_url(EXPORT_ID, ar),
        "kallaRiketUrl": skolverket.export_url(EXPORT_ID, ar, kommun=""),
        "statistikUrl": skolverket.STATISTIK_URL,
        "hamtad": date.today().isoformat(),
        "kurser": KURSER,
        "rader": egna,
        "riket": riket(alla, kol_r, kurser_r),
    }


def main() -> None:
    aren = skolverket.arsval(__doc__, FORSTA_AR)
    ut = ROT / "data" / "kursbetyg"
    ut.mkdir(parents=True, exist_ok=True)
    for ar, data in las_aren(aren, las_ar):
        fil = ut / f"kursbetyg_{ar}.json"
        skriv_json(fil, data)
        print(f"  {ar} ({data['lasar']}): {len(data['rader'])} rader, "
              f"{len(data['riket'])} program i riket → {fil.name}")


if __name__ == "__main__":
    main()
