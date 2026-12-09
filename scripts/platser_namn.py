"""Utbudsbeslutens utbildningsnamn tolkade till dagens programnamn.

Hör till build_platser.py, vars docstring säger varför serien följer
programmet och inte skolan.
"""

import re
import unicodedata

from program import (
    HOGSKOLEFORBEREDANDE,
    YRKESPROGRAM,
    programnamn,
    typ_av,
)

# Utbildningar som inte är nationella program. De läses in och redovisas,
# men ligger utanför programserierna: den anpassade gymnasieskolan är en
# egen skolform, lärlingsprogrammet är en utbildningsform snarare än ett
# program, och individuellt alternativ är ett introduktionsprogram utan
# eget platstak i samma mening.
UTANFOR = {
    "anpassade gymnasieskolan": "Anpassade gymnasieskolan",
    "larlingsprogrammet": "Lärlingsprogrammet",
    "individuellt alternativ": "Individuellt alternativ",
}

# Skrivningar som inte fångas av nyckeln nedan. Bindestreck och mellanrum
# normaliseras bort automatiskt, så tabellen behöver bara de verkliga
# skillnaderna: en felstavning, ett efterhängt programkortnamn, och den
# rad där naturvetenskapsprogrammet skrivs ihop med sin estetiska variant.
PROGRAM_ALIAS = {
    "hotel och turismprogrammet": "Hotell- och turismprogrammet",
    "forsaljning och serviceprogrammet": "Försäljnings- och serviceprogrammet",
    "international baccalaureate ib": "International Baccalaureate",
    "naturvetenskapsprogrammet inriktning estet": "Naturvetenskapsprogrammet",
}


def nyckla(text: str) -> str:
    """Jämförelsenyckel: gemener utan accenter, bindestreck eller dubbla mellanrum.

    Samma rutin som build_meritvarden.py använder. Den gör att "Barn och
    fritidsprogrammet" och "Barn- och fritidsprogrammet" blir samma sak
    utan att någon tabell behöver räkna upp varianterna.
    """
    t = unicodedata.normalize("NFKD", text.lower())
    t = "".join(c for c in t if not unicodedata.combining(c))
    t = re.sub(r"[^a-z0-9 ]+", " ", t)
    return " ".join(t.split())


# Nyckel -> dagens programnamn, byggt ur den delade listan i program.py.
KANDA = {nyckla(namn): namn
         for namn in HOGSKOLEFORBEREDANDE | YRKESPROGRAM}


def dagens_namn(namn: str) -> str:
    """Dagens programnamn för en skrivning, via nyckeln och namnbytena."""
    return KANDA.get(nyckla(namn)) or programnamn(namn)


def dela_utbildning(text: str):
    """Delar "Estetiska programmet-Musik" i program och inriktning.

    Ger (program, inriktning, okant). Programnamnet är det som gäller i
    dag; namnbyten går genom PROGRAM_BYTT_NAMN i program.py, precis som
    på de andra gymnasiesidorna.
    """
    text = " ".join(text.split())
    namn, inriktning = text, ""
    m = re.match(r"^(.*?programmet)\s*-\s*(.+)$", text)
    if m:
        namn, inriktning = m.group(1), m.group(2).strip()
    nyckel = nyckla(namn)
    if nyckel in UTANFOR:
        return UTANFOR[nyckel], "", False
    namn = PROGRAM_ALIAS.get(nyckel) or dagens_namn(namn)
    return namn, inriktning, typ_av(namn) == "okant"
