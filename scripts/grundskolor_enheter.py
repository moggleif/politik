"""Skolenheterna i hamta_grundskolor.py: rapport 139 (betygen) och 5
(behörigheten) läses per enhet och stäms av mot varandra."""

from typing import NamedTuple

from grundskolor_rubriker import (FALT_BEHORIGHET, FALT_BETYG, RUBRIK_BEHORIGHET,
                                  RUBRIK_BETYG, kontrollera_rubrik)
from skolverket import KOMMUN, KOMMUNNAMN, tal

TOLERANS = 0.05   # avrundningsskillnad mellan rapport 139 och 5
BEHORIGHETENS = ("antalBehorighet", "behorigEstetiskt", "behorigEkoHumSam",
                 "behorigNaturTeknik")


class Rapport(NamedTuple):
    """En enhetsrapport: rubrikerna, fälten i ordning från kolumnen
    `forsta`, och om bara raderna för kön Samtliga ska läsas."""
    id: int
    rubrik: list
    falt: list
    forsta: int
    bara_samtliga: bool = False


BETYG = Rapport(139, RUBRIK_BETYG, FALT_BETYG, len(RUBRIK_BETYG) - len(FALT_BETYG))
BEHORIGHET = Rapport(5, RUBRIK_BEHORIGHET, FALT_BEHORIGHET, 8, bara_samtliga=True)


def markor(text: str):
    """Tecknet som stod i stället för ett tal, annars None."""
    t = (text or "").strip()
    return t if t and tal(t) is None else None


def varden(texter) -> tuple:
    """({fält: tal}, {fält: markör}) för par av (fält, cellens text)."""
    texter = list(texter)
    return ({f: tal(t) for f, t in texter},
            {f: markor(t) for f, t in texter if markor(t)})


def ar_med(rad: list, rapport: Rapport) -> bool:
    return (len(rad) >= len(rapport.rubrik) and rad[2] == KOMMUNNAMN and rad[3] == KOMMUN
            and (not rapport.bara_samtliga or rad[7].strip() == "Samtliga"))


def enhetspost(rad: list, rapport: Rapport) -> dict:
    post, ms = varden(zip(rapport.falt, rad[rapport.forsta:]))
    return {"kod": rad[1].strip(), "namn": rad[0].strip(), "huvudman": rad[4].strip(),
            "huvudmanNamn": rad[5].strip(), **post, "markor": ms}


def lasa_rapport(rader: list, rapport: Rapport) -> dict:
    """Enheterna ur en rapport, en post per skolenhetskod.

    Exporten kan upprepa rader; första förekomsten vinner, och en
    avvikande upprepning avbryter i stället för att väljas bort."""
    i = kontrollera_rubrik(rader, rapport.rubrik, rapport.id)
    ut = {}
    for post in (enhetspost(rad, rapport) for rad in rader[i + 1:] if ar_med(rad, rapport)):
        if ut.setdefault(post["kod"], post) != post:
            raise SystemExit(f"Rapport {rapport.id}: enhet {post['kod']} upprepas "
                             "med olika innehåll")
    return ut


def kontrollera_enheterna(betyg: dict, behorighet: dict, ar: int) -> None:
    if set(betyg) != set(behorighet):
        raise SystemExit(
            f"{ar}: rapporterna redovisar olika enheter: "
            f"bara 139 {sorted(set(betyg) - set(behorighet))}, "
            f"bara 5 {sorted(set(behorighet) - set(betyg))}")


def kontrollera_yrkes(b: dict, h: dict, ar: int) -> None:
    """Samma andel behöriga till yrkesprogram, och samma prickning, i båda."""
    if b["behorigYrkes"] is not None and h["behorigYrkes5"] is not None \
            and abs(b["behorigYrkes"] - h["behorigYrkes5"]) > TOLERANS:
        raise SystemExit(
            f"{ar} {b['namn']}: andelen behöriga till yrkesprogram "
            f"skiljer mellan rapport 139 ({b['behorigYrkes']}) och 5 "
            f"({h['behorigYrkes5']})")
    if b["markor"].get("behorigYrkes") != h["markor"].get("behorigYrkes5"):
        raise SystemExit(f"{ar} {b['namn']}: prickningen av "
                         "yrkesbehörigheten skiljer mellan rapporterna")


def sammanslagen(b: dict, h: dict) -> dict:
    falt = ("kod", "namn", "huvudman", "huvudmanNamn", "antal", "meritvarde",
            "alleAmnen", "behorigYrkes")
    ms = dict(b["markor"]) | {f: h["markor"][f] for f in BEHORIGHETENS if f in h["markor"]}
    return {**{f: b[f] for f in falt}, **{f: h[f] for f in BEHORIGHETENS}, "markor": ms}


def enheterna(betyg: dict, behorighet: dict, ar: int) -> list:
    """Enheterna ur båda rapporterna, sorterade på namn och kod."""
    kontrollera_enheterna(betyg, behorighet, ar)
    ut = []
    for kod in sorted(betyg, key=lambda k: (betyg[k]["namn"], k)):
        kontrollera_yrkes(betyg[kod], behorighet[kod], ar)
        ut.append(sammanslagen(betyg[kod], behorighet[kod]))
    return ut
