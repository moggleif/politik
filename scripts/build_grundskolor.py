#!/usr/bin/env python3
"""Bygger docs/data-grundskolor.json av data/grundskolor/.

Sätter ihop Skolverkets skolenheter (en rad per enhet och år) till
skolor med en tidsserie vardera. Vilka enheter som hör till vilken skola
står i `program.GRUNDSKOLOR`; en enhet som saknas där stoppar bygget.

Fyra mått följer med per skola och år, alla ur årskurs 9:

  meritvarde          genomsnittligt meritvärde, 17 ämnen, max 340
  behorigYrkes        andel (%) behöriga till yrkesprogram
  behorigEstetiskt    … till estetiska programmet
  behorigEkoHumSam    … till ekonomi-, humanistiska och
                      samhällsvetenskapsprogrammen
  behorigNaturTeknik  … till naturvetenskaps- och teknikprogrammen

**Enheter blir skolor genom elevviktat medelvärde.** Varlaskolans
meritvärde är medelvärdet av dess enheters meritvärden, vägt med antalet
elever i varje enhet; det ger de tal skolornas egna sammanställningar
visar. Andelarna vägs med antalet elever i behörighetsrapporten och
meritvärdet med antalet i betygsrapporten – de två är lika, men varje mått
vägs med siffran i sin egen rapport.

**Prickning.** Är en enhets värde dolt (`..`, färre än tio elever) blir
skolans värde för året `null` med märket `dolt`: ett medelvärde av det
som syns vore ett annat mått än det som anges. Utan värde blir det aldrig
en nolla. En skola som saknar rad ett år (ingen årskurs 9 det året – det
händer de skolor vars nior växlar mellan enheter) får ingen post alls för
det året, vilket är något annat än dolt.

**≈100.** Skolverket skriver `~100` när 1–4 elever saknade behörigheten.
Det går inte att räkna med; sidan ritar det som **99 %**, och märket
`ca100` (alla enheter ≈100) eller `ungefar` (någon enhet ≈100, resten
exakta) följer med så att sidan kan säga det. Det sanna värdet ligger
under 100 men över 100 − 4/n för en skola med n elever, och kan för en
liten skola alltså vara klart lägre än 99.

**Kommunsnitt.** Skolverkets egna tal för Kungsbacka som helhet – alla,
kommunala och fristående skolor – följer med som `snitt`, med samma mått.
De är inte ett medelvärde av skolorna utan en egen rad i Skolverkets
kommunrapporter, och används därför också som kontroll: summan av enheternas
elevantal ska vara exakt kommunens, och det elevviktade meritvärdet över
enheterna ska ligga inom avrundningen (0,2) från kommunens. Avviker något
stannar bygget – då har en enhet fallit bort eller hamnat i fel skola.

Körs:  python3 scripts/build_grundskolor.py
"""

from pathlib import Path

from filer import lasa_json, skriv_json
from grundskolor_skolor import skolor
from grundskolor_snitt import bygg_snitt, kontrollera_snitt
from program import MERIT_MAX

ROT = Path(__file__).resolve().parent.parent


def kallpost(d: dict) -> dict:
    return {"ar": d["ar"], "lasar": d.get("lasar"),
            "kalla": d.get("kalla"), "statistikUrl": d.get("statistikUrl"),
            "hamtad": d.get("hamtad"), "rapporter": d.get("kallor")}


def bygg(arsfiler: list) -> dict:
    """Hela utdatan som en ren funktion av årsfilerna, så att den går att
    kontrollräkna i testerna utan att skriva någon fil.

    Stegen: enheterna kontrolleras mot kommunens snitt, förs till skolorna
    (grundskolor_skolor.py) och slås ihop per mått (grundskolor_matt.py),
    och kommunens snitt läggs bredvid (grundskolor_snitt.py).
    """
    ar = [d["ar"] for d in arsfiler]
    for d in arsfiler:
        kontrollera_snitt(d)
    return {
        "kommun": arsfiler[-1]["kommun"],
        "serie": "Grundskolorna i årskurs 9",
        "niva": arsfiler[-1]["niva"],
        "maxMerit": MERIT_MAX,
        "ar": ar,
        "lasar": {d["ar"]: d.get("lasar") for d in arsfiler},
        "skolor": skolor(arsfiler, ar[-1]),
        "snitt": bygg_snitt(arsfiler),
        "kallor": [kallpost(d) for d in arsfiler],
    }


def main() -> None:
    filer = sorted((ROT / "data" / "grundskolor").glob("grundskolor_*.json"))
    if not filer:
        raise SystemExit("Inga filer i data/grundskolor/ – kör hamta_grundskolor.py först")
    ut = bygg([lasa_json(f) for f in filer])
    utfil = ROT / "docs" / "data-grundskolor.json"
    skriv_json(utfil, ut)
    print(f"Skrev {utfil.name}: {len(ut['skolor'])} skolor, {len(ut['ar'])} läsår "
          f"({ut['ar'][0]}–{ut['ar'][-1]})")
    for s in ut["skolor"]:
        luckor = [a for a in ut["ar"] if s["forstaAr"] <= a <= s["sistaAr"]
                  and str(a) not in s["varden"]]
        print(f"  {s['namn']}: {s['forstaAr']}–{s['sistaAr']}"
              + (f", utan rad {luckor}" if luckor else ""))


if __name__ == "__main__":
    main()
