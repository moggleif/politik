"""Formen tabell-2025 i extrahera_utbud.py: en tabell per skola, med
kolumnerna antal platser och varav sökbara via programinriktat val.

Kolumnrubrikerna står inte alltid rakt ovanför sina tal – på
Aranässidan delar rutnätet upp "Antal platser" i två celler bredvid
talkolumnen. Kolumnerna tas därför ur talen själva: tabellen har
precis två talkolumner, och den vänstra är platserna.
"""

import sys

from pdftabell import ren
from utbud_celler import heltal, namnet, skolan, talkolumner, utbudsrad


def ar_platsrubrik(rad) -> bool:
    text = " ".join(ren(c) for c in rad)
    return (any("Antal platser" in ren(c) for c in rad)
            or ("Antal" in text and "platser" in text))


def startrad(rader):
    """Raden efter rubriken "Antal platser", eller None."""
    return next((i + 1 for i, r in enumerate(rader) if ar_platsrubrik(r)), None)


def sidans_skola(rad):
    return next((skolan(ren(c)) for c in rad if skolan(ren(c))), None)


def sidans_kolumner(rader, start: int, skola: str):
    """(platser, varav) eller None, med en varning, om de inte är två."""
    kolumner = talkolumner(rader, start)
    if len(kolumner) != 2:
        print(f"# VARNING: {skola}: {len(kolumner)} talkolumner, väntade 2",
              file=sys.stderr)
        return None
    return kolumner


def sidans_rader(rader) -> list:
    start = startrad(rader)
    skola = sidans_skola(rader[start - 1]) if start is not None else None
    if skola is None:
        return []
    kolumner = sidans_kolumner(rader, start, skola)
    if kolumner is None:
        return []
    i_platser, i_varav = kolumner
    return [utbudsrad(skola, namnet(rad, i_platser), heltal(rad[i_platser]),
                      varavPrograminriktatVal=heltal(rad[i_varav]))
            for rad in rader[start:] if heltal(rad[i_platser]) is not None]


def tabell_2025(sidor) -> list:
    """Raderna ur sidornas rutnät, en lista med rader per sida."""
    return [rad for rader in sidor for rad in sidans_rader(rader)]
