"""Måtten för en grundskola ett år, ihopslagna ur skolenheterna.

Hör till build_grundskolor.py, vars docstring beskriver reglerna för
dolda värden och ~100.
"""

import math
from decimal import ROUND_HALF_UP, Decimal

# (fält i utdatan, fält i enhetsraden, vikt i enhetsraden)
MATT = [
    ("meritvarde", "meritvarde", "antal"),
    ("behorigYrkes", "behorigYrkes", "antalBehorighet"),
    ("behorigEstetiskt", "behorigEstetiskt", "antalBehorighet"),
    ("behorigEkoHumSam", "behorigEkoHumSam", "antalBehorighet"),
    ("behorigNaturTeknik", "behorigNaturTeknik", "antalBehorighet"),
]

CIRKA_100 = 99.0      # hur ~100 ritas – se modul-docstringen i build_grundskolor.py
DOLT = {"v": None, "mark": "dolt"}


def avrunda(v: float) -> float:
    """En decimal, halvor uppåt – som Skolverket och tabellerna skolorna
    själva möts av. Pythons round() avrundar halvor mot jämnt och ger
    217,3 för 217,35, vilket är ett annat tal än det som publiceras."""
    return float(Decimal(repr(round(v, 6))).quantize(Decimal("0.1"), ROUND_HALF_UP))


def enhetens_varde(e: dict, falt: str):
    """Enhetens värde, CIRKA_100 för ~100 och None för ett dolt värde."""
    v = e.get(falt)
    if v is None and e["markor"].get(falt) == "~100":
        return CIRKA_100
    return v


def vagt(varden: list, vikter: list):
    """Elevviktat snitt; None om någon vikt saknas eller inte är positiv."""
    if any(w is None or w <= 0 for w in vikter):
        return None
    return math.fsum(a * w for a, w in zip(varden, vikter)) / math.fsum(vikter)


def markering(cirka: int, antal: int):
    if not cirka:
        return None
    return "ca100" if cirka == antal else "ungefar"


def sla_ihop(enheter: list, falt: str, vikt: str) -> dict:
    """Ett mått för en skola och ett år ur dess enheter det året.

    Returnerar {"v": värde eller None, "mark": None | "dolt" | "ca100" |
    "ungefar"}. Se modul-docstringen i build_grundskolor.py för reglerna."""
    varden = [enhetens_varde(e, falt) for e in enheter]
    if None in varden:
        return dict(DOLT)
    v = varden[0] if len(enheter) == 1 else vagt(varden, [e.get(vikt) for e in enheter])
    if v is None:
        return dict(DOLT)
    cirka = sum(1 for e in enheter if e.get(falt) is None)
    return {"v": avrunda(v), "mark": markering(cirka, len(enheter))}


def matten(rader: list) -> dict:
    """Alla mått för en uppsättning enhetsrader."""
    return {ut: sla_ihop(rader, falt, vikt) for ut, falt, vikt in MATT}
