#!/usr/bin/env python3
"""Bygger docs/data-kursbetyg.json av data/kursbetyg/ och docs/data-amnesbetyg.json.

Måttet är Skolverkets: andelen avgångselever med minst betyget E i var
och en av de gymnasiegemensamma kurserna och gymnasiearbetet, per
program och läsår. Sidan visar **Kungsbackas kommunala skolor**
(huvudmannatypen Kommunal), alltså de skolor nämnden ansvarar för, och
rikets värde för samma program som jämförelse. Hur riket räknas fram
står i kursbetyg_riket.py.

Antalet avgångselever följer med varje värde. Det är nämnaren i
andelen, så en elev är 100 / antal procentenheter: på ett program med
20 elever flyttar en elev andelen fem enheter.

Programmen läggs under dagens namn (program.py, PROGRAM_BYTT_NAMN):
Handels- och administrationsprogrammet blev Försäljnings- och
serviceprogrammet vid reformen 2021.

**Kopplingen till nian.** Eleverna som gick ut gymnasiet läsåret X
gick i regel ut nian läsåret X − 3 (program.FORSKJUTNING). För de kurser
som har ett ämne i nian bärs andelen med A–E i ämnet över ur
data-amnesbetyg.json, för hela kommunen (alla skolor i Kungsbacka). Det
är inte exakt samma elever: en del gick nian i en annan kommun, och en
del av Kungsbackas niondeklassare går gymnasiet någon annanstans.

Körs:  python3 scripts/bygg_kursbetyg.py
"""

from pathlib import Path

from filer import las_json, skriv_json
from kursbetyg_serier import GRUPPER, HUVUDMAN, KURSER, programserier
from program import FORSKJUTNING

ROT = Path(__file__).resolve().parent.parent
KALLFALT = ("ar", "lasar", "rapportTitel", "kalla", "kallaUrl", "kallaRiketUrl",
            "statistikUrl", "hamtad")


def nian(amnesbetyg: dict) -> dict:
    """{ämne: {år i nian: andel A–E}} för ämnena som svarar mot en kurs."""
    amnen = {nio for _, _, _, nio in KURSER if nio}
    return {a["namn"]: {ar: (v or {}).get("andelAE") for ar, v in a["varden"].items()}
            for a in amnesbetyg["amnen"] if a["namn"] in amnen}


def kurslista() -> list:
    return [{"id": id_, "namn": namn, "nian": nio} for _, id_, namn, nio in KURSER]


def bygg(arsfiler: list, amnesbetyg: dict) -> dict:
    """Hela utdatan som en ren funktion av läsårsfilerna och nians ämnesbetyg."""
    return {
        "kommun": arsfiler[-1]["kommun"],
        "serie": "Andel avgångselever med minst E i de gymnasiegemensamma kurserna",
        "huvudman": HUVUDMAN,
        "forskjutning": FORSKJUTNING,
        "ar": [d["ar"] for d in arsfiler],
        "lasar": {d["ar"]: d["lasar"] for d in arsfiler},
        "lasarNian": amnesbetyg["lasar"],
        "kurser": kurslista(),
        "grupper": GRUPPER,
        "program": programserier(arsfiler),
        "nian": nian(amnesbetyg),
        "kallor": [{k: d.get(k) for k in KALLFALT} for d in arsfiler],
    }


def main() -> None:
    filer = sorted((ROT / "data" / "kursbetyg").glob("kursbetyg_*.json"))
    if not filer:
        raise SystemExit("Inga filer i data/kursbetyg/ – kör hamta_kursbetyg.py först")
    ut = bygg([las_json(f) for f in filer], las_json(ROT / "docs" / "data-amnesbetyg.json"))
    utfil = ROT / "docs" / "data-kursbetyg.json"
    skriv_json(utfil, ut)
    print(f"Skrev {utfil.name}: {len(ut['program'])} program, "
          f"{len(ut['ar'])} läsår ({ut['ar'][0]}–{ut['ar'][-1]})")


if __name__ == "__main__":
    main()
