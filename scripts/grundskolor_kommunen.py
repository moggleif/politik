"""Kungsbacka som helhet i hamta_grundskolor.py: raderna för Samtliga,
Kommunal och Enskild ur rapport 138 och 53 (kön: Samtliga), avstämda mot
varandra."""

from grundskolor_enheter import TOLERANS, varden
from grundskolor_rubriker import (HUVUDMAN, RUBRIK_KOMMUN_BEHORIGHET, RUBRIK_KOMMUN_BETYG,
                                  kontrollera_rubrik)
from skolverket import KOMMUN, KOMMUNNAMN

# (fält, kolumn) i rapport 138 och 53
BETYGETS = (("antal", 5), ("alleAmnen", 6), ("behorigYrkes", 7), ("meritvarde", 8))
BEHORIGHETENS = (("antalBehorighet", 6), ("behorigYrkes5", 7), ("behorigEstetiskt", 8),
                 ("behorigEkoHumSam", 9), ("behorigNaturTeknik", 10))


def passar(r: list, huvudman: str, kon) -> bool:
    return (len(r) > 6 and r[0] == KOMMUNNAMN and r[1] == KOMMUN
            and r[4].strip() == huvudman and (kon is None or r[5].strip() == kon))


def rad_for(rader: list, huvudman: str, kon=None) -> list:
    """Raderna för huvudmannatypen (och könet)."""
    return [r for r in rader if passar(r, huvudman, kon)]


def en_rad(traffar: list, ar: int, vad: str) -> list:
    if len(traffar) != 1:
        raise SystemExit(f"{ar}: väntade en rad för {vad}, hittade {len(traffar)}")
    return traffar[0]


def yrkes_skiljer(post: dict) -> bool:
    a, b = post["behorigYrkes"], post["behorigYrkes5"]
    return (a is None) != (b is None) or (a is not None and abs(a - b) > TOLERANS)


def kontrollera(post: dict, ms: dict, vem: str) -> None:
    """Samma tal i båda rapporterna, annars har någon kolumn flyttat sig."""
    if yrkes_skiljer(post):
        raise SystemExit(f"{vem}: yrkesbehörigheten skiljer mellan rapport 138 och 53")
    if post["antal"] != post["antalBehorighet"]:
        raise SystemExit(f"{vem}: elevantalet skiljer mellan rapport 138 och 53")
    if ms.get("behorigYrkes") != ms.get("behorigYrkes5"):
        raise SystemExit(f"{vem}: prickningen skiljer mellan rapport 138 och 53")


def huvudmannens(rapporter: tuple, huvudman: str, ar: int) -> dict:
    """Posten för huvudmannatypen ur rapporterna (138, 53)."""
    rader_b, rader_h = rapporter
    b = en_rad(rad_for(rader_b, huvudman), ar, huvudman)
    k = en_rad(rad_for(rader_h, huvudman, "Samtliga"), ar, huvudman + "/Samtliga")
    post, ms = varden([(f, b[i]) for f, i in BETYGETS] + [(f, k[i]) for f, i in BEHORIGHETENS])
    kontrollera(post, ms, f"{ar} {huvudman}")
    del post["behorigYrkes5"]
    ms.pop("behorigYrkes5", None)
    return {**post, "markor": ms}


def kommunens_snitt(rapporter: tuple, ar: int) -> dict:
    """{huvudmannatyp: post} ur rapporterna (138, 53)."""
    rader_b, rader_h = rapporter
    kontrollera_rubrik(rader_b, RUBRIK_KOMMUN_BETYG, 138, "Kommun")
    kontrollera_rubrik(rader_h, RUBRIK_KOMMUN_BEHORIGHET, 53, "Kommun")
    return {h: huvudmannens(rapporter, h, ar) for h in HUVUDMAN}
