"""Skolverkets nybörjartal delade i programserier och summeringsrader.

Hör till build_platser.py, vars docstring säger varför talen läggs
bredvid platserna och varför bara de nationella programmen får dem.
"""

from platser_namn import dagens_namn

# Huvudmannatypen som svarar mot utbudsbesluten. Rapporten redovisar
# också Enskild och Samtliga; de fristående skolorna i kommunen sätter
# sina egna platser och hör inte till nämndens beslut. Samtliga sparas
# ändå på sammanfattningsnivå, som bakgrund till kommunens egna tal.
ELEVHUVUDMAN = "Kommunal"
ALLA_HUVUDMAN = "Samtliga"

# Rapportens summeringsrader. De är inte program och ska aldrig hamna i
# programserierna – men de är svaret på hur många som började totalt,
# och används till sammanfattningen.
#
# Introduktionsprogrammen saknas medvetet. Där är "skolår 1" inte en
# årskurs: individuellt alternativ och språkintroduktion redovisar i
# praktiken hela elevgruppen som skolår 1 varje år (2025: 136 av 136
# respektive 17 av 18). Talet skulle alltså inte betyda "började" utan
# "går på", och de två går inte att lägga i samma serie.
SUMMARADER = {
    "Nationella program": "nationella",
    "Högskoleförberedande program": "hogskoleforberedande",
    "Yrkesprogram": "yrkesprogram",
}

SUMMAFALT = {ELEVHUVUDMAN: "", ALLA_HUVUDMAN: "AllaHuvudman"}


def las_summarad(rad, arets_summor):
    """Lägger en summeringsrad i årets summor, under sitt fält per huvudman."""
    tillagg = SUMMAFALT.get(rad["huvudman"])
    if tillagg is not None:
        arets_summor[SUMMARADER[rad["program"]] + tillagg] = rad["arskurs1"]


def las_programrad(rad, ar, per_program):
    """Lägger en kommunal programrad till programmets serie det året.

    Summera, skriv inte över. Under reformåren står det gamla och det nya
    namnet som var sin rad samma läsår – 2022 och 2023 har både Handels-
    och administrationsprogrammet och Försäljnings- och serviceprogrammet.
    Båda hör till samma serie, och den som råkar stå sist i filen får inte
    radera den andra.
    """
    if rad["huvudman"] != ELEVHUVUDMAN:
        return
    ar_till_tal = per_program.setdefault(dagens_namn(rad["program"]), {})
    ar_till_tal[ar] = ar_till_tal.get(ar, 0) + rad["arskurs1"]


def elevtal(elevargangar):
    """Delar upp elevtalen i programserier och summeringsrader.

    Ger (per_program, summor, ar_lista). Programnamnen normaliseras med
    samma nycklingsrutin som handlingarnas namn, så att en serie hittar
    rätt oavsett hur källan skriver bindestrecken. Bara huvudmannatypen
    Kommunal blir programserier – det är de skolor utbudsbeslutet gäller.
    """
    per_program, summor = {}, {}
    for argang in elevargangar:
        ar = str(argang["ar"])
        for rad in argang["rader"]:
            if rad["program"] in SUMMARADER:
                las_summarad(rad, summor.setdefault(ar, {}))
            else:
                las_programrad(rad, ar, per_program)
    return per_program, summor, [a["ar"] for a in elevargangar]
