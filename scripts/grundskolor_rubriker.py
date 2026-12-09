"""Kolumnrubrikerna i rapporterna som hamta_grundskolor.py läser.

Rubrikerna måste stå där de förväntas, i den ordningen. Hellre ett
tydligt stopp än att läsa fel kolumn under tystnad.
"""

import skolverket

# Rubriken för andelen som klarat alla ämnen har bytt ordalydelse mellan år
# och rapporter (kunskapskrav → kriterier) men är samma mått; alla former
# godtas.
ALLA_AMNEN = ("Andel (%) elever som uppfyllt betygskriterierna i alla ämnen",
              "Andel som uppnått kunskapskraven i alla ämnen",
              "Andel (%) som uppnått kunskapskraven i alla ämnen")
RUBRIK_BETYG = [
    "Skola", "Skol-enhetskod", "Skolkommun", "Kommun-kod", "Typ av huvudman",
    "Huvudman", "Huvudman orgnr", "Antal elever",
    ALLA_AMNEN,
    "Andel (%) elever behöriga till yrkesprog.",
    "Genomsnittligt meritvärde (17 ämnen)",
]
RUBRIK_BEHORIGHET = [
    "Skola", "Skol-enhetskod", "Skolkommun", "Kommun-kod", "Typ av huvudman",
    "Huvudman", "Huvudman orgnr", "Kön", "Antal elever",
    "Andel (%) elever behöriga till yrkesprog.",
    "Andel (%) elever behöriga till estetiskt program",
    "Andel (%) elever behöriga till Ekonomi-, humanistiska och "
    "samhällsvetenskaps- program",
    "Andel (%) elever behöriga till Naturvetenskapligt och tekniskt program",
]

# Kommunrapporterna: samma mått, men en rad per huvudmannatyp i stället för
# per skolenhet, och rubrikerna är skrivna något annorlunda.
RUBRIK_KOMMUN_BETYG = [
    "Kommun", "Kommun-kod", "Län", "Läns-kod", "Typ av huvudman", "Antal elever",
    ALLA_AMNEN, "Andel (%) elever behöriga till yrkesprog.",
    "Genomsnittligt meritvärde (17 ämnen)",
]
RUBRIK_KOMMUN_BEHORIGHET = [
    "Kommun", "Kommun-kod", "Län", "Läns-kod", "Typ av huvudman", "Kön",
    "Antal elever",
    ("Andel (%) elever behöriga till yrkesprog.",
     "Andel elever (%) behöriga till yrkesprog."),
    ("Andel (%) elever behöriga till estetiskt program",
     "Andel elever (%) behöriga till estetiskt program"),
    ("Andel (%) elever behöriga till Ekonomi-, humanistiska och "
     "samhällsvetenskaps- program",
     "Andel elever (%) behöriga till Ekonomi-, humanistiska och "
     "samhällsvetenskaps- program"),
    ("Andel (%) elever behöriga till Naturvetenskapligt och tekniskt program",
     "Andel elever (%) behöriga till Naturvetenskapligt och tekniskt program"),
]
HUVUDMAN = ["Samtliga", "Kommunal", "Enskild"]

# Ordningen i rapporterna, efter de sju identifierande kolumnerna.
FALT_BETYG = ["antal", "alleAmnen", "behorigYrkes", "meritvarde"]
FALT_BEHORIGHET = ["antalBehorighet", "behorigYrkes5", "behorigEstetiskt",
                   "behorigEkoHumSam", "behorigNaturTeknik"]

def norm(cell: str) -> str:
    """Rubriken kan ha radbrytningar i sig; jämför utan blanksteg."""
    return " ".join(cell.split())


def stammer(fanns: str, vantat) -> bool:
    alternativ = vantat if isinstance(vantat, tuple) else (vantat,)
    return norm(fanns) in [norm(a) for a in alternativ]


def kontrollera_rubrik(rader: list, forvantad: list, rapport: int,
                       forsta: str = "Skola") -> int:
    """Rubrikradens nummer; stannar om rubrikerna inte är de förväntade."""
    i = skolverket.rubrikrad(rader, forsta)
    har = [c.strip() for c in rader[i]]
    if len(har) < len(forvantad) or not all(
            stammer(f, v) for f, v in zip(har, forvantad)):
        raise SystemExit(f"Rapport {rapport}: kolumnrubrikerna är inte de "
                         f"förväntade – layouten verkar ha ändrats.\n"
                         f"  fanns:     {har}\n  förväntat: {forvantad}")
    return i
