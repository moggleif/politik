"""Formen bilaga-2024 i extrahera_utbud.py: bilagan med två läsår,
elevutfall och de två IM-kolumnerna.

Tabellhuvudet sträcker sig över fyra rutnätsrader och skolans namn
står i en av dem. Sidan delas i block: rubrikrader känns igen på sina
ord, resten är data. Varje datablock hör till rubriken närmast före.
Här står rubrikerna rakt ovanför sina tal, så kolumnerna tas ur dem.
"""

import re
import sys
from itertools import groupby

from pdftabell import ren
from utbud_celler import heltal, namnet, skolan, utbudsrad

RUBRIKER = [
    ("organisation", "innevarande"),      # "Organisation läsår 24/25"
    ("oktober", "elever"),                # "ÅK 1 elever oktober 2024"
    ("planerad", "planerad"),             # "Planerad organisation låsår 25/26"
    ("programinriktat", "imv"),
    ("yrkesintroduktion", "imy"),
]

# Ord som bara förekommer i tabellhuvudet. Rubrikraderna går inte att
# känna igen på att de saknar tal – raden med skolans namn bär också
# årtalet 2024 – så de känns igen på vad som står i dem.
RUBRIKORD = ("rganisation", "elever", "oktober", "sökbart", "planerad",
             "programinriktat", "yrkesintroduktion", "läsår", "låsår")


def ar_rubrikcell(text: str) -> bool:
    return bool(skolan(text)) or text == "IM" or any(
        ord_ in text.lower() for ord_ in RUBRIKORD)


def ar_rubrikrad(rad):
    return any(ar_rubrikcell(ren(cell).strip()) for cell in rad)


def rubrikceller(block):
    """Skolan och blockets rubriktext per kolumn."""
    rubrik = ["" for _ in range(max(len(rad) for rad in block))]
    skola = None
    for rad in block:
        for k, text in enumerate(ren(cell).strip() for cell in rad):
            if skolan(text):
                skola = skolan(text)
            elif text:
                rubrik[k] = (rubrik[k] + " " + text).strip()
    return skola, rubrik


def ar_tabellhuvud(block, rubrik) -> bool:
    """Tjänsteskrivelsens löptext hamnar också i rutnätet, och den nämner
    både organisationen och den 23 oktober. Tabellhuvudet känns igen på
    att det står över flera rader och har elevkolumnens egen rubrik."""
    text = " ".join(rubrik).lower()
    return len(block) >= 3 and "rganisation" in text and "åk 1 elever" in text


def kolumnroller(rubrik) -> dict:
    plats = {}
    for k, cell in enumerate(rubrik):
        for nyckelord, roll in RUBRIKER:
            if nyckelord in cell.lower() and roll not in plats:
                plats[roll] = k
    return plats


def las_lasaren(rubrik, plats, lasar) -> None:
    """Läsåren läses först när blocket visat sig vara ett tabellhuvud, och
    bara ur de två kolumner som bär dem. Annars smyger "Utbudsplanering
    25/26" ur den löpande texten in som innevarande läsår."""
    for roll in ("innevarande", "planerad"):
        m = re.search(r"(\d\d)/(\d\d)", rubrik[plats[roll]])
        if m:
            lasar.setdefault(roll, f"20{m.group(1)}/20{m.group(2)}")


def tolka_rubrik(block, lasar):
    """Läser skola, kolumnroller och läsår ur ett rubrikblock.

    Ger (skola, kolumnroller) – eller (None, None) om blocket inte är ett
    tabellhuvud. Läsåren skrivs in i lasar, som delas mellan sidorna:
    Elofsidans rubrik säger samma sak som Aranässidans. Bara celler som
    också nämner organisationen räknas, så att årtal i den löpande texten
    inte smyger in.
    """
    skola, rubrik = rubrikceller(block)
    if not ar_tabellhuvud(block, rubrik):
        return None, None
    plats = kolumnroller(rubrik)
    saknas = {r for _, r in RUBRIKER[:3]} - set(plats)
    if saknas:
        print(f"# VARNING: hittade inte kolumnerna {sorted(saknas)}", file=sys.stderr)
        return None, None
    las_lasaren(rubrik, plats, lasar)
    return skola, plats


class Bilagesida:
    """En sidas läsning: skolan och kolumnerna ur senaste tabellhuvud, och
    ett namn som brutits över två rader ("Naturvetenskapsprogrammet + /
    inriktning estet") och bärs vidare till talraden."""

    def __init__(self, lasar: dict):
        self.lasar = lasar
        self.skola, self.plats, self.fortsattning = None, None, ""

    def rubrik(self, block) -> None:
        skola, plats = tolka_rubrik(block, self.lasar)
        if plats:
            self.skola, self.plats, self.fortsattning = skola, plats, ""

    def tal(self, rad, roll):
        return heltal(rad[self.plats[roll]]) if roll in self.plats else None

    def rad(self, rad):
        if self.plats is None:
            return None
        namn = (self.fortsattning + " " + namnet(rad, min(self.plats.values()))).strip()
        if self.tal(rad, "innevarande") is None:
            self.fortsattning = namn
            return None
        self.fortsattning = ""
        return {"skola": self.skola, "utbildning": namn,
                **{roll: self.tal(rad, roll) for roll in ("innevarande", "planerad", "elever")},
                "varavPrograminriktatVal": self.tal(rad, "imv"),
                "varavYrkesintroduktion": self.tal(rad, "imy")}


def sidans_rader(rader, lasar) -> list:
    sida, ut = Bilagesida(lasar), []
    for ar_rubrik, grupp in groupby(rader, key=ar_rubrikrad):
        if ar_rubrik:
            sida.rubrik(list(grupp))
        else:
            ut += [r for r in map(sida.rad, grupp) if r]
    return ut


def bilaga_2024(sidor) -> tuple:
    """(rader, läsår) ur sidornas rutnät, en lista med rader per sida."""
    lasar = {}
    rader = [rad for rader in sidor for rad in sidans_rader(rader, lasar)]
    return rader, lasar


def vald_kolumn(rader, kolumn):
    """Gör bilagans två läsår till en rad var, med samma fält som de andra formerna.

    Elevtalet är årskurs 1 i oktober och hör till det innevarande läsåret.
    IM-kolumnerna står till höger om den planerade organisationen och
    läses som en del av den; att de saknar eget läsår i rubriken står i
    data/KALLOR.md.
    """
    if kolumn == "planerad":
        return [utbudsrad(r["skola"], r["utbildning"], r["planerad"],
                          varavPrograminriktatVal=r["varavPrograminriktatVal"],
                          varavYrkesintroduktion=r["varavYrkesintroduktion"])
                for r in rader]
    return [utbudsrad(r["skola"], r["utbildning"], r["innevarande"], elever=r["elever"])
            for r in rader]
