"""Var i ett Skolenkätsblad rubriker, räknekolumner och frågeområden ligger.

Del av scripts/extrahera_enkater.py. Layouten har ändrats flera gånger och
läses därför ur rubrikraderna, inte på fasta kolumnnummer.
"""

import re
from dataclasses import dataclass

from enkat_gemensam import normalisera

OMRADESNAMN = re.compile(r"^\d+\.\s")


@dataclass(frozen=True)
class Layout:
    """n: första räknekolumnen (skolans namn står i kolumnen före),
    c_svar och c_frek: antal svar och svarsfrekvens, idxrad: raden där
    "Index" står, databorjan: första dataraden, omraden: [(kolumn, namn,
    frågor)]."""

    n: int
    c_svar: int
    c_frek: int
    idxrad: int
    databorjan: int
    omraden: list


def raknekolumner(namn: list):
    """(n, c_svar, c_frek) ur rubrikraden, eller None utan antalskolumn.

    Kolumnerna för antal och svarsfrekvens heter olika i olika filer:
    elevfilerna har "Antal i gruppen", "Antal (svar)" och "Svarsfrekvens",
    de äldre vårdnadshavarfilerna bara "Antal" (svar). Svarskolumnen är
    "Antal svar", annars "Antal" (efter "Antal i gruppen" om den finns,
    annars den första)."""
    kol = [(j, v) for j, v in enumerate(namn)
           if v in ("antal i gruppen", "antal", "antal svar")]
    if not kol:
        return None
    svar = [j for j, v in kol if v != "antal i gruppen"]
    frek = [j for j, v in enumerate(namn) if v.endswith("svarsfrekvens")]
    return kol[0][0], svar[0] if svar else None, frek[-1] if frek else None


def antalraden(rubrik: list) -> tuple:
    """(rubrikradens nummer, (n, c_svar, c_frek)): raden med Huvudman
    eller Orgnummer som också har en antalskolumn."""
    antal_rad, kol = None, None
    for i, r in enumerate(rubrik):
        namn = [normalisera(c).lower() for c in r]
        if "huvudman" in namn or "orgnummer" in namn:
            antal_rad, kol = i, raknekolumner(namn)
            if kol:
                break
    if antal_rad is None:
        raise ValueError("hittar inte rubrikraden (Huvudman/Orgnummer)")
    return antal_rad, kol or (None, None, None)


def indexraden(rubrik: list, n):
    if n is None:
        return None
    return next((i for i, r in enumerate(rubrik)
                 if any(normalisera(c).lower().startswith("index") for c in r[n + 1:])),
                None)


def omradets_namn(ovan: list, c: int):
    return next((normalisera(rad[c]) for rad in ovan
                 if c < len(rad) and OMRADESNAMN.match(normalisera(rad[c]))), None)


def omradets_fragor(ovan: list, c: int, slut: int) -> list:
    texter = (normalisera(rad[cc]) for rad in ovan for cc in range(c + 1, min(slut, len(rad))))
    return [v for v in texter if v and not OMRADESNAMN.match(v)]


def omradena(rubrik: list, idxrad: int, n: int) -> list:
    """Frågorna för ett frågeområde ligger i raden under områdesnamnet
    (2015–2017) eller i samma rad (2018–): leta i raderna över indexraden
    efter text i kolumnerna efter indexkolumnen."""
    idx = [c for c, v in enumerate(rubrik[idxrad])
           if c > n and normalisera(v).lower().startswith("index")]
    ovan = rubrik[:idxrad]
    ut = []
    for c, slut in zip(idx, idx[1:] + [len(rubrik[0])]):
        namn = omradets_namn(ovan, c)
        if namn is not None:
            ut.append((c, namn, omradets_fragor(ovan, c, slut)))
    return ut


def las_layout(rubrik: list) -> Layout:
    antal_rad, (n, c_svar, c_frek) = antalraden(rubrik)
    idxrad = indexraden(rubrik, n)
    if n is None or idxrad is None or c_svar is None:
        raise ValueError("hittar inte rubrikraderna (antal / index)")
    return Layout(n, c_svar, c_frek, idxrad, max(antal_rad, idxrad) + 1,
                  omradena(rubrik, idxrad, n))
