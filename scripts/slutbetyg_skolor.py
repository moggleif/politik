"""Skolverkets skolenheter förda till skolorna på slutbetygssidan.

Hör till build_slutbetyg.py, vars docstring säger varför enheterna vägs
ihop till skola och varför namnbyten slås ihop.
"""

import re

from program import SKOLOR as PROGRAM_SKOLOR

# Skolans namn utan enhetsnummer, som det ska stå på sidan. Nyckeln är det
# rapporten skriver; värdet det namn skolan går under i dag. Står en skola
# inte här varnar bygget – ett okänt namn är oftast en skola som bytt namn
# och som annars skulle bli två linjer i stället för en. Skolorna som inte
# ska med står kvar i listan just därför: en bortsorterad skola ska gå att
# skilja från en okänd.
SKOLNAMN = {
    "Aranäsgymnasiet": "Aranäsgymnasiet",
    "Elof Lindälvs gymn": "Elof Lindälvs gymnasium",
    "Elof Lindälvs Gymnasium": "Elof Lindälvs gymnasium",
    "Beda Hallbergs gymnasium": "Beda Hallbergs gymnasium",
    "Drottning Blankas Gymn. Kungsbacka": "Drottning Blankas gymnasieskola",
    "Drottning Blankas Gymnasieskola Kungsbacka": "Drottning Blankas gymnasieskola",
    "LBS Ljud & Bildskolan Kungsbacka": "LBS Kreativa Gymnasiet",
    "LBS Kreativa Gymnasiet Kungsbacka": "LBS Kreativa Gymnasiet",
    "Praktiska Kungsbacka": "Praktiska Gymnasiet",
    "Praktiska Gymnasiet Kungsbacka": "Praktiska Gymnasiet",
    "Sveriges Ridgymnasium Kungsbacka": "Sveriges Ridgymnasium",
}

# Skolorna sidan visar (ur den delade listan i program.py), med den korta
# form som används när ett programnamn behöver skiljas på skola i ett
# diagram. Rader från övriga skolenheter i rapporten sorteras bort.
SKOLOR = [(s["namn"], s["kort"]) for s in PROGRAM_SKOLOR]
SKOLORDNING = [namn for namn, _ in SKOLOR]
KORTNAMN = dict(SKOLOR)
MEDTAGNA = set(SKOLORDNING)


def skolnamn(skolenhet: str, okanda: set) -> str:
    namn = re.sub(r"\s+Enhet\s+\d+$", "", skolenhet.strip())
    if namn not in SKOLNAMN:
        okanda.add(namn)
    return SKOLNAMN.get(namn, namn)


def nyckel_skola(skola: str) -> int:
    return SKOLORDNING.index(skola) if skola in SKOLORDNING else len(SKOLORDNING)


def skollista(utbildningar):
    """Skolorna som har minst en utbildning, i den fasta skolordningen."""
    return [{"id": re.sub(r"[^a-z]+", "-", namn.lower()),
             "namn": namn, "kort": kort}
            for namn, kort in SKOLOR
            if any(namn in u["skolar"] for u in utbildningar)]
