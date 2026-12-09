"""Läsaren för lång form: en rad per distrikt och parti (2022).

Del av scripts/hamta_valresultat.py.
"""

from val import kolumn, tal
from xlsx_lasare import las_blad
from valhamtning_form import lagg_till, nytt_distrikt, tolka_parti

RUBRIKER = {"kod": "Valdistriktskod", "namn": "Valdistriktnamn",
            "kommun": "Kommun", "parti": "Parti", "roster": "Röster",
            "rb": "Röstberättigade"}

# Summeringsraderna står bland partierna och läses till distriktets fält.
SUMMERING = {"Summa giltiga röster": "giltiga", "Valdeltagande": "rostande"}


def cell(rad: list, k: dict, namn: str) -> str:
    return (rad[k[namn]] or "").strip()


def las_raden(per_kod: dict, rad: list, k: dict, okanda: dict) -> None:
    kod, namn = cell(rad, k, "kod"), cell(rad, k, "namn")
    d = per_kod.setdefault(kod, nytt_distrikt(kod, namn))
    d["uppsamling"] = namn == "Uppsamlingsdistrikt"
    d["rostberattigade"] = tal(rad[k["rb"]])
    post, antal = cell(rad, k, "parti"), tal(rad[k["roster"]])
    if post in SUMMERING:
        d[SUMMERING[post]] = antal
    else:
        lagg_till(d, tolka_parti(post, antal, okanda), antal)


def tolka_lang(rader: list) -> tuple:
    """Kungsbackas rader ur bladet: (distrikten, otolkade partier)."""
    k = {namn: kolumn(rader[0], rubrik) for namn, rubrik in RUBRIKER.items()}
    per_kod, okanda = {}, {}
    for rad in rader[1:]:
        if cell(rad, k, "kommun") == "Kungsbacka":
            las_raden(per_kod, rad, k, okanda)
    return list(per_kod.values()), okanda


def las_lang(raa: bytes, kalla: dict):
    rader = las_blad(raa, kalla["blad"])
    return (*tolka_lang(rader), len(rader) - 1)
