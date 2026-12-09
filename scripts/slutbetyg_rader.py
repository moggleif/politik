"""Rapportens rader sorterade till program, programgrupper och bortsorterat.

Hör till build_slutbetyg.py, vars docstring säger varför de fristående
skolornas rader läses in men sorteras bort.
"""

from dataclasses import dataclass, field

from program import programnamn, typ_av
from slutbetyg_serie import vag_ihop
from slutbetyg_skolor import MEDTAGNA, skolnamn

# Rapportens sammanräknade rader. De är inte program utan summeringar av
# enhetens program, och används till avsnittet om programgrupperna.
SUMMARADER = {
    "Nationella program": "alla",
    "Högskoleförberedande program": "hogskoleforberedande",
    "Yrkesprogram": "yrkesprogram",
}


@dataclass
class Avvikelser:
    """Det bygget varnar för eller räknar bort, i stället för att tiga om."""

    okanda_skolor: set = field(default_factory=set)
    okanda_program: set = field(default_factory=set)
    bortsorterade: int = 0


def programmet(rad, avvikelser):
    """Radens program under dagens namn; ett okänt namn noteras."""
    program = programnamn(rad["program"])
    if typ_av(program) == "okant":
        avvikelser.okanda_program.add(program)
    return program


def sortera_argang(rader, avvikelser):
    """En årgångs rader samlade per (program, skola) och per programgrupp.

    Ett program kan ligga på flera skolenheter samma år, så raderna samlas
    innan de vägs ihop. Rapporten gäller skolkommun och tar med varje
    skolenhet i Kungsbacka. Summeringsraderna hör till sin skolenhet och
    faller därför bort på samma villkor som programraderna.
    """
    per_program, per_grupp = {}, {}
    for rad in rader:
        skola = skolnamn(rad["skolenhet"], avvikelser.okanda_skolor)
        if skola not in MEDTAGNA:
            avvikelser.bortsorterade += 1
        elif rad["program"] in SUMMARADER:
            per_grupp.setdefault(SUMMARADER[rad["program"]], []).append(rad)
        else:
            per_program.setdefault((programmet(rad, avvikelser), skola), []).append(rad)
    return per_program, per_grupp


def vag_in(serier, ar, rader_per_nyckel):
    for nyckel, rader in rader_per_nyckel.items():
        serier.setdefault(nyckel, {})[ar] = vag_ihop(rader)


def sortera(argangar):
    """Alla årgångar: (program, skola) och grupp -> ihopvägda värden per år.

    Ger (per_skola, grupper, avvikelser). Sidan visar programmen, inte
    skolorna, så grupperna summeras över samtliga skolor.
    """
    per_skola, grupper, avvikelser = {}, {}, Avvikelser()
    for argang in argangar:
        ar = str(argang["ar"])
        per_program, per_grupp = sortera_argang(argang["rader"], avvikelser)
        vag_in(per_skola, ar, per_program)
        vag_in(grupper, ar, per_grupp)
    return per_skola, grupper, avvikelser
