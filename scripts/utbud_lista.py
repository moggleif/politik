"""Formen lista-2026 i extrahera_utbud.py: punktlista i löptext, en rad
per program, med platsantalet i klartext."""

import re

from utbud_celler import skolan, utbudsrad

# Till exempel "• El- och energiprogrammet: 60 platser. Utökning med 12 platser."
LISTRAD = re.compile(r"^[•\-\s]*(.+?):\s*(\d+)\s*platser", re.M)
LISTRUBRIK = re.compile(r"Utbudsplanering\s+inför\s+läsåret\s+\S+\s+vid\s+(.+?):", re.I)
# Nationell idrottsutbildning redovisas i samma lista men är inte ett
# program – platserna där ligger inom programmen och skulle dubbelräknas.
NIU = re.compile(r"Utbudsplanering.*NIU", re.I)


def ny_skola(stycke: str, skola):
    """Skolan efter stycket: NIU-rubriken avslutar en skola, en skolrubrik
    börjar en ny, och annan text ändrar inget."""
    if NIU.search(stycke):
        return None
    rubrik = LISTRUBRIK.search(stycke)
    return (skolan(rubrik.group(1)) or skola) if rubrik else skola


def listrad(stycke: str, skola):
    m = LISTRAD.match(stycke)
    if skola is None or not m:
        return None
    namn = m.group(1).strip().lstrip("0123456789. ")
    return utbudsrad(skola, namn, int(m.group(2)))


def lista_2026(text: str) -> list:
    rader_ut, skola = [], None
    for stycke in text.split("\n"):
        if NIU.search(stycke) or LISTRUBRIK.search(stycke):
            skola = ny_skola(stycke, skola)
            continue
        rad = listrad(stycke, skola)
        if rad:
            rader_ut.append(rad)
    return rader_ut
