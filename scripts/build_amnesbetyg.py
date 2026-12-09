#!/usr/bin/env python3
"""Bygger docs/data-amnesbetyg.json av data/amnesbetyg/.

Sätter ihop läsåren till tidsserier, ett ämne per serie, för hela
Kungsbacka kommun (huvudmannatypen "Samtliga" i Skolverkets rapport).

Två mått följer med, och de blandas aldrig i samma diagram eftersom de
har olika skalor:

  betygspoang   genomsnittlig betygspoäng i ämnet, 0–20
                (A=20, B=17,5, C=15, D=12,5, E=10, F=0)
  andelAE       andelen elever som fick godkänt betyg, 0–100 %

För varje ämne räknas dessutom skillnaden mellan flickors och pojkars
betygspoäng fram, och för varje läsår ett medelvärde över ett fast urval
ämnen – de som redovisas samtliga läsår. Se kommentaren vid `karnamnen`
för varför urvalet är fast och varför snittet inte elevviktas.

Dubbelprickning: uppgifter som bygger på färre än tio elever redovisas
inte av Skolverket. Ämnen som aldrig når över gränsen – i Kungsbacka
teckenspråk och delar av moderna språk – får inga värden alls. De tas
med i utdatan ändå, markerade, så att sidan kan skriva ut att de finns
men inte går att redovisa.

Körs:  python3 scripts/build_amnesbetyg.py
"""

import math
from pathlib import Path

from amnesbetyg_serier import HUVUDMAN, amnen
from filer import lasa_json, skriv_json
from program import POANG_MAX

ROT = Path(__file__).resolve().parent.parent
KALLFALT = ("ar", "lasar", "rapportTitel", "kalla", "kallaUrl", "statistikUrl", "hamtad")


def karnamnen(serier: list, antal_ar: int) -> list:
    """Det fasta ämnesurvalet: de ämnen som har betygspoäng samtliga läsår.

    Årssnittet räknas över det urvalet, av två skäl:

     1. Annars driver sammansättningen serien. Faller ett ämne bort ett
        år ändras snittet av vilka ämnen som ingår, inte av betygen.
     2. Elevantalet går inte att vikta med. Läsåret 2024/25 dubbelprickar
        Skolverket antalet elever i engelska, matematik och svenska men
        redovisar ändå betygen. En elevviktning skulle tyst utesluta just
        de ämnena och lyfta snittet – matematik är ett av de lägsta.

    Ämnena läses av samma årskull och är nästan lika stora, så ett ovägt
    medelvärde över det fasta urvalet ligger mycket nära ett elevviktat.
    """
    return [x["namn"] for x in serier if x["arMedPoang"] == antal_ar]


def medel(varden):
    v = [x for x in varden if x is not None]
    return round(math.fsum(v) / len(v), 2) if v else None


def arssumma(d: dict, serier: list, karn: list) -> dict:
    """Ett läsårs snitt över kärnämnena och antalet ämnen som redovisas."""
    a = d["ar"]
    karna = [x["varden"][a] for x in serier
             if x["namn"] in karn and x["varden"].get(a)]
    alla = [x["varden"][a] for x in serier
            if x["varden"].get(a) and x["varden"][a]["betygspoang"] is not None]
    antal = [r["antal"] for r in alla if r["antal"]]
    return {
        "ar": a,
        "lasar": d.get("lasar"),
        "antalAmnen": len([x for x in serier if x["varden"].get(a)]),
        "amnenMedPoang": len(alla),
        "betygspoang": medel([r["betygspoang"] for r in karna]),
        "andelAE": medel([r["andelAE"] for r in karna]),
        "elever": max(antal) if antal else None,
    }


def bygg(arsfiler: list) -> dict:
    """Hela utdatan som en ren funktion av läsårsfilerna, så att den går
    att kontrollräkna i testerna utan att skriva någon fil.

    Stegen: en serie per ämne (amnesbetyg_serier.py), kärnämnena och
    snittet per läsår.
    """
    ar = [d["ar"] for d in arsfiler]
    serier = amnen(arsfiler)
    karn = karnamnen(serier, len(ar))
    return {
        "kommun": arsfiler[-1]["kommun"],
        "serie": "Slutbetyg per ämne i årskurs 9",
        "niva": arsfiler[-1]["niva"],
        "matt": "Genomsnittlig betygspoäng (0–20) och andel med betyget A–E (%)",
        "maxPoang": POANG_MAX,
        "huvudman": HUVUDMAN,
        "karnamnen": karn,
        "ar": ar,
        "lasar": {d["ar"]: d.get("lasar") for d in arsfiler},
        "amnen": serier,
        "sammanfattning": [arssumma(d, serier, karn) for d in arsfiler],
        "kallor": [{k: d.get(k) for k in KALLFALT} for d in arsfiler],
    }


def main() -> None:
    filer = sorted((ROT / "data" / "amnesbetyg").glob("amnesbetyg_*.json"))
    if not filer:
        raise SystemExit("Inga filer i data/amnesbetyg/ – kör hamta_amnesbetyg.py först")

    arsfiler = [lasa_json(f) for f in filer]
    ut = bygg(arsfiler)
    ar, amnen = ut["ar"], ut["amnen"]
    utfil = ROT / "docs" / "data-amnesbetyg.json"
    skriv_json(utfil, ut)

    redovisade = [a for a in amnen if a["redovisas"]]
    print(f"Skrev {utfil.name}: {len(amnen)} ämnen ({len(redovisade)} med värden), "
          f"{len(ar)} läsår ({ar[0]}–{ar[-1]})")
    for a in amnen:
        if not a["redovisas"]:
            print(f"  utan värden (dubbelprickat alla år): {a['namn']}")
        elif a["arMedPoang"] < len(ar):
            print(f"  ofullständig: {a['namn']} ({a['arMedPoang']}/{len(ar)} år)")


if __name__ == "__main__":
    main()
