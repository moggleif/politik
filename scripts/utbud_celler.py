"""Cellerna i utbudsbeslutens tabeller: skolorna, talen och namnen.

Delas av de tre formerna i extrahera_utbud.py. Allt här är rena
funktioner av cellernas text; att läsa cellerna ur PDF:en görs i
extrahera_utbud.py.
"""

import re

from pdftabell import ren

# Kungsbackas två kommunala gymnasieskolor. Handlingarna skriver dem på
# flera sätt – "ELOF LINDÄLV GYMNASIUM", "Elof Lindälvs gymnasieskola",
# "Elof Lindälvs gymnasium" – så de känns igen på ett kännetecknande ord.
SKOLORD = {"aranäs": "Aranäsgymnasiet", "elof": "Elof Lindälvs gymnasium"}


def skolan(text: str):
    """Skolans namn om cellen är en skolrubrik, annars None."""
    liten = text.lower()
    if "program" in liten:          # "Estetiska programmet" är ingen rubrik
        return None
    return next((namn for ord_, namn in SKOLORD.items() if ord_ in liten), None)


def heltal(text: str):
    """Cellens tal, om den är ett tal. Tomma celler och skräptecken ger None."""
    text = ren(text).strip()
    return int(text) if re.fullmatch(r"\d+", text) else None


def talkolumner(rader, fran):
    """Kolumnerna som innehåller tal, från vänster till höger."""
    return sorted({i for rad in rader[fran:] for i, cell in enumerate(rad)
                   if heltal(cell) is not None})


def namnet(rad, forsta_talkolumn):
    """Radens programnamn: allt som står till vänster om talen."""
    return " ".join(ren(c).strip() for c in rad[:forsta_talkolumn] if c.strip()).strip()


def utbudsrad(skola: str, utbildning: str, platser, **ovriga) -> dict:
    """En rad i utkastet, med samma fält i alla tre formerna. De fält en
    form inte har står som None."""
    return {"skola": skola, "utbildning": utbildning, "platser": platser,
            "varavPrograminriktatVal": None, "varavYrkesintroduktion": None,
            "elever": None, **ovriga}
