"""Raderna i Skolverkets rapporter om nian, starten och examen.

Hör till build_nian_gymnasiet.py.
"""

HUVUDMAN = "Samtliga"

NATIONELLA = "Nationella program"
TOTALT_PREFIX = "Gymnasieskolan totalt"
INTRODUKTION = "Introduktionsprogram"
# Rapporternas sammanräknade rader. De är inte program utan summeringar,
# och ska inte hamna i programlistan.
SUMMARADER = {NATIONELLA, "Yrkesprogram", "Högskoleförberedande program",
              INTRODUKTION}

NIAN_FALT = ("antal", "meritvarde", "andelBehorigYrkes", "andelAllaAmnen")
START_FALT = ("antal", "examen3", "examen4", "examen5",
              "sammaProgram3", "sammaProgram4", "sammaProgram5")
EXAMEN_FALT = ("antal", "andelExamen", "andelStudiebevis",
               "andelGrundlBehorighet", "betygspoang", "betygspoangExamen")


def samtliga(d: dict, program: str | None = None):
    """Raden för huvudmannatypen Samtliga, eventuellt för ett program."""
    for r in d["rader"]:
        if r["huvudman"] == HUVUDMAN and (program is None or r.get("program") == program):
            return r
    return None


def totalraden(d: dict):
    """Raden 'Gymnasieskolan totalt (nationella program samt
    introduktionsprogram)' – hela årskullen, inte bara de nationella."""
    for r in d["rader"]:
        if r["huvudman"] == HUVUDMAN and r.get("program", "").startswith(TOTALT_PREFIX):
            return r
    return None


def plocka(rad: dict, falt: tuple) -> dict:
    return {f: (rad or {}).get(f) for f in falt}
