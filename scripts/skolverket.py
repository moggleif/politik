"""Gemensamt för skripten som hämtar ur Skolverkets exporttjänst.

hamta_slutbetyg.py, hamta_amnesbetyg.py och hamta_kullkedjan.py läser
alla samma tjänst (den bakom "Sök statistik"), bara olika rapporter:

  https://siris.skolverket.se/siris/reports/export_api/runexport/
      ?pFormat=csv&pExportID=<rapport>&pAr=<år>&pKommun=1384&pFlikar=0

Här ligger det som är gemensamt: adresserna, kommunen, hämtningen av en
rapport (genom hamtning.py) och de parsningshjälpare som betyder samma sak i alla
rapporter. Det som skiljer per rapport – kolumnlayout och hur prickade
värden ska representeras i utdatan – bor kvar i respektive skript.
"""

import argparse
import csv
import io
from datetime import date

from hamtning import hamta_text

EXPORT_URL = ("https://siris.skolverket.se/siris/reports/export_api/runexport/"
              "?pFormat=csv&pExportID={export}&pAr={ar}&pKommun={kommun}&pFlikar=0")

# Mänsklig ingång till samma statistik, för källförteckningarna på hemsidan.
STATISTIK_URL = ("https://www.skolverket.se/skolutveckling/statistik/"
                 "sok-statistik-om-forskola-skola-och-vuxenutbildning")

KOMMUN = "1384"          # skolkommun Kungsbacka
KOMMUNNAMN = "Kungsbacka"


def export_url(export: int, ar: int, kommun: str = KOMMUN) -> str:
    """Tom `kommun` ger hela riket, en rad per kommun – det behövs för
    rapporter som bara går att jämföra mot de andra kommunerna."""
    return EXPORT_URL.format(export=export, ar=ar, kommun=kommun)


def hamta_csv(export: int, ar: int, kommun: str = KOMMUN) -> str:
    """CSV:en för ett år. Exporttjänsten bryter då och då kopplingen mitt
    i ett svar; det är övergående och ska inte stoppa hela hämtningen."""
    return hamta_text(export_url(export, ar, kommun))


def rader_i(text: str) -> list:
    return list(csv.reader(io.StringIO(text), delimiter=";"))


def rubrikrad(rader: list, forsta_kolumn: str) -> int:
    """Radnumret för kolumnrubrikerna, hittad på sin första kolumn.

    Rapporterna har en inledande textdel vars längd har ändrats genom
    åren, så raden får inte pekas ut med ett fast index."""
    for i, rad in enumerate(rader):
        if rad and rad[0].strip() == forsta_kolumn:
            return i
    raise SystemExit(f"Hittade ingen rubrikrad som börjar med {forsta_kolumn!r} "
                     "– layouten verkar ha ändrats.")


def lasar_ur(rader: list, etikett: str) -> str:
    for rad in rader[:8]:
        if rad and rad[0].startswith(etikett):
            return rad[0].split(":", 1)[1].strip()
    return ""


def tal(text: str, tilde_ar_100: bool = False):
    """Skolverkets prickning: '..' = färre än tio elever (uppgiften döljs),
    '.' = uppgiften saknas helt. Båda blir None.

    Med `tilde_ar_100` läses '~100' – Skolverkets sätt att skriva att 1–4
    elever saknade måttet – som 100,0; annars blir det None.

    hamta_slutbetyg.py har medvetet en egen variant: den returnerar
    (värde, prickkod) och alltid float, eftersom det är så dess utdatafiler
    ser ut sedan starten."""
    t = (text or "").strip()
    if t in ("", ".", ".."):
        return None
    if t == "~100":
        return 100.0 if tilde_ar_100 else None
    t = t.replace("\xa0", "").replace(" ", "").replace(",", ".")
    try:
        return float(t) if "." in t else int(t)
    except ValueError:
        return None


def kolumnen(namn: list, rubrik):
    """Kolumnen för rubriken, eller för den första av flera namn som finns
    (en rubrik som bytt namn genom åren). None om ingen finns."""
    alternativ = (rubrik,) if isinstance(rubrik, str) else rubrik
    return next((namn.index(r) for r in alternativ if r in namn), None)


def kolumner(namn: list, rubriker: dict, rapport) -> dict:
    """{fält: kolumn} för rubrikerna i rubrikraden `namn`. Stannar om en
    rubrik saknas, så att en ändrad layout aldrig läses i fel kolumn."""
    index = {falt: kolumnen(namn, rubrik) for falt, rubrik in rubriker.items()}
    saknas = [rubriker[f] for f, i in index.items() if i is None]
    if saknas:
        raise SystemExit(f"Rapport {rapport} saknar kolumnen {saknas[0]!r} "
                         "– layouten verkar ha ändrats.")
    return index


def ar_kommunens(rad: list, langd: int) -> bool:
    return len(rad) >= langd and rad[0] == KOMMUNNAMN and rad[1] == KOMMUN


def kommunens_rader(rader: list, langd: int) -> list:
    """Kommunens rader bland `rader`, med minst `langd` celler."""
    return [rad for rad in rader if ar_kommunens(rad, langd)]


def arsval(beskrivning: str, forsta: int):
    """Åren att hämta ur kommandoraden: --ar för ett år, annars från
    `forsta` till och med --tom (i år)."""
    p = argparse.ArgumentParser(description=beskrivning)
    p.add_argument("--ar", type=int, help="hämta bara det här året")
    p.add_argument("--tom", type=int, default=date.today().year,
                   help="sista år att försöka med")
    args = p.parse_args()
    return [args.ar] if args.ar else range(forsta, args.tom + 1)
