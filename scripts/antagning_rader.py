"""Raderna i GR:s antagningsrapporter, tolkade ur rutnätets celler.

Rena funktioner av cellernas text, delade av extrahera_antagning.py:s två
layouter. Att läsa cellerna ur PDF:en görs i extrahera_antagning.py.
"""

import re

from pdftabell import FET, ren

# Kungsbackas två kommunala gymnasieskolor. GR:s rapport täcker hela
# regionen; allt annat sorteras bort här.
SKOLOR = ("Aranäsgymnasiet", "Elof Lindälvs gymnasium")

# Fotnoterna i rapporten. Står en av dem i stället för ett tal betyder det
# att utbildningen inte hade någon antagningsgräns det året – viktigast är
# 1), som betyder att alla behöriga sökande kom in.
KODER = {
    "1": "Alla behöriga sökande antagna",
    "2": "Enbart test",
    "3": "Ingen antagen på poäng",
    "4": "Ingen preliminärantagning görs",
    "5": "Placering sker manuellt",
    "6": "Meddelas på annat sätt",
}


def tal(text):
    """Första talet i en cell. Sidfoten kan ha runnit in efter talet."""
    m = re.match(r"^(\d+[.,]\d+)", text.strip().replace(FET, ""))
    return float(m.group(1).replace(",", ".")) if m else None


def kod(text):
    m = re.match(r"^(\d)\)", text.strip().replace(FET, ""))
    return m.group(1) if m else None


def dela_namn(text):
    """Raden är "Skola,Utbildning" eller "Utbildning,Skola" – båda förekommer."""
    for skola in SKOLOR:
        if text.startswith(skola + ","):
            return skola, text[len(skola) + 1:].strip()
        if text.endswith("," + skola):
            return skola, text[: -(len(skola) + 1)].strip()
    return None, None


def har_skola(cell: str) -> bool:
    return any(s in ren(cell) for s in SKOLOR)


def grupperad_namn(rad):
    """(kolumn, skola, utbildning) för raden, eller None om den inte är en
    hel rad för en av skolorna."""
    kolumn = next((i for i, c in enumerate(rad) if har_skola(c)), None)
    if kolumn is None:
        return None
    # Sidfotens fotnotsförklaring kan ha runnit in i namnet.
    namncell = re.split(r"\s\d\)[A-ZÅÄÖa-zåäö]", ren(rad[kolumn]))[0].strip()
    skola, utbildning = dela_namn(namncell)
    # Långa utbildningsnamn kan brytas mot nästa radlinje. Bara den
    # rad som bär programkoden ("… BF", "… NA") är hela raden;
    # fortsättningen är en dubblett av samma tal.
    if not skola or not re.search(r"\b[A-ZÅÄÖ]{2}\b", utbildning):
        return None
    return kolumn, skola, utbildning


def grupperad_rad(rad):
    """(skola, utbildning, slutpoäng, slutmedel) ur en rad i den grupperade
    layouten (2017–2024), eller None."""
    namn = grupperad_namn(rad)
    if namn is None:
        return None
    kolumn, skola, utbildning = namn
    resten = rad[kolumn + 1:]
    if len(resten) < 4:
        return None
    # prel-poäng, prel-medel, slut-poäng, slut-medel
    return skola, utbildning, resten[2], resten[3]


def platt_rad(rad, kolumnpar):
    """(skola, utbildning, poäng, medel) ur en rad i den platta layouten
    (2025–), med kolumnparet för poäng och medel bland talen, eller None."""
    if len(rad) < 5 or not har_skola(rad[1]):
        return None
    varden = rad[4:]
    if len(varden) <= max(kolumnpar):
        return None
    skola = next(s for s in SKOLOR if s in ren(rad[1]))
    utbildning = ren(rad[2]) + (" - " + ren(rad[3]) if rad[3] else "")
    i_poang, i_medel = kolumnpar
    return skola, utbildning, varden[i_poang], varden[i_medel]
