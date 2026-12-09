"""Kolumnerna i rapporterna som hamta_kullkedjan.py läser, hittade på
rubrikerna och aldrig på position. En rubrik som saknas stoppar."""

from skolverket import kolumner

# Rapport 109 redovisar flera elevurval bredvid varandra, och vilka de är
# har ändrats: t.o.m. 2013/14 "Totalt exklusive nyinvandrade elever" och
# "Nyinvandrade elever", därefter "Samtliga elever" och "Samtl. elever,
# exklusive nyinvandrade och med okänd bakgr.", och fr.o.m. 2023/24 bara
# den sistnämnda. Det enda urval som finns *alla* år är det som utesluter
# nyinvandrade, så det är det serien följer – kolumnerna letas upp via
# grupprubriken, aldrig på position.
AK9_URVAL_ORD = ("nyinvandrade",)
AK9_URVAL_EXKL = ("exkl", "utan")

AK9_FALT = {
    "antal": ("Antal elever",),
    "andelAllaAmnen": ("Andel (%) elever som uppfyllt betygskriterierna i alla ämnen",
                       "Andel (%) uppnått kunskapskraven i alla ämnen"),
    "andelBehorigYrkes": ("Andel (%) elever behöriga till yrkesprog.",),
    "meritvarde": ("Genomsnittligt meritvärde (17 ämnen)",
                   "Genomsnittligt meritvärde (16 ämnen)"),
}

GENOM_FALT = [
    ("examen", "Andel (%) som slutfört med examen"),
    ("studiebevis", "Andel (%) som slutfört med studiebevis om 2500 poäng"),
    ("sammaProgram", "Andel (%) som startat och slutfört utbildningen inom samma program"),
]
GENOM_AR = [("3", "Inom 3 år"), ("4", "Inom 4 år"), ("5", "Inom 5 år")]
# (grupprubrik, rubrik) -> fält, t.ex. examen3
GENOM_RUBRIKER = {(gruppnamn, arnamn): falt + suffix
                  for falt, gruppnamn in GENOM_FALT for suffix, arnamn in GENOM_AR}
PROGRAMKOLUMNER = {"program": "Program", "antal": "Totalt antal",
                   "huvudman": "Typ av huvudman"}

AVGANG_FALT = {
    "antal": "Totalt antal",
    "andelExamen": "Andel (%) med examen",
    "andelStudiebevis": "Andel (%) med studiebevis",
    "andelGrundlBehorighet": "Andel (%) med grundl. behörighet",
    "betygspoang": "GBP för elever med examen eller studiebevis",
    "betygspoangExamen": "GBP för elever med examen",
}

PENDEL_FALT = {
    "folkbokforda": "Folkbokförda elever",
    "skolorKom": "Antal skolor, kom",
    "skolorEnsk": "Antal skolor, ensk",
    "studerandeKom": "Studerande, kom",
    "studerandeEnsk": "Studerande, ensk",
    "folkbokfordaStuderandeKom": "Folkbokf. stud., kom",
    "folkbokfordaStuderandeEnsk": "Folkbokf. stud., ensk",
    "inpendlingKom": "Inpendling, kom",
    "inpendlingEnsk": "Inpendling, ensk",
    "utpendlingKom": "Utpendling, kom",
    "utpendlingEnsk": "Utpendling, ensk",
}


def cell(rad: list, i: int) -> str:
    return (rad[i] if i < len(rad) else "").strip()


def ar_utan_nyinvandrade(grupp: str) -> bool:
    low = grupp.lower()
    return any(o in low for o in AK9_URVAL_ORD) and any(e in low for e in AK9_URVAL_EXKL)


def ak9_urval(grupper: list) -> str:
    traffar = {g for g in ((g or "").strip() for g in grupper) if ar_utan_nyinvandrade(g)}
    if len(traffar) != 1:
        raise SystemExit(
            "Kunde inte peka ut urvalet 'exklusive nyinvandrade' i rapport 109 "
            f"– hittade {sorted(traffar)}. Layouten verkar ha ändrats.")
    return traffar.pop()


def ak9_falt(rubrik: str):
    return next((falt for falt, alias in AK9_FALT.items() if rubrik in alias), None)


def ak9_kolumner(rader: list, rubrik_i: int) -> tuple:
    """Kolumnindex för det urval som utesluter nyinvandrade elever.

    Returnerar (kolumner, urvalets namn, antal ämnen i meritvärdet)."""
    grupper = rader[rubrik_i - 1] if rubrik_i else []
    namn = rader[rubrik_i]
    urval = ak9_urval(grupper)
    kol = {}
    for i, g in enumerate(grupper):
        falt = ak9_falt(cell(namn, i)) if (g or "").strip() == urval else None
        if falt is not None:
            kol.setdefault(falt, i)
    saknas = [f for f in AK9_FALT if f not in kol]
    if saknas:
        raise SystemExit(f"Rapport 109 saknar kolumnerna {saknas} i urvalet "
                         f"{urval!r} – layouten verkar ha ändrats.")
    amnen = 17 if "17" in namn[kol["meritvarde"]] else 16
    return kol, urval, amnen


def genom_kolumner(rader: list, rubrik_i: int) -> dict:
    """Kolumnindex per (mått, antal år). Rubriken är tvådelad: en rad med
    måttets namn och en med 'Inom 3/4/5 år', så paret måste läsas ihop."""
    grupper, namn = rader[rubrik_i - 1], rader[rubrik_i]
    kol = {}
    for i, g in enumerate(grupper):
        falt = GENOM_RUBRIKER.get(((g or "").strip(), cell(namn, i)))
        if falt is not None:
            kol[falt] = i
    saknas = [f for f in GENOM_RUBRIKER.values() if f not in kol]
    if saknas:
        raise SystemExit(f"Rapport 91 saknar kolumnen {saknas[0]} "
                         "– layouten verkar ha ändrats.")
    return kol | kolumner(namn, PROGRAMKOLUMNER, 91)


def avgang_kolumner(namn: list) -> dict:
    return kolumner(namn, AVGANG_FALT | {"program": "Program",
                                         "huvudman": "Typ av huvudman"}, 89)
