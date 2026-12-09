"""Nian, starten och examen som tidsserier, och kullkedjan mellan dem.

Hör till build_nian_gymnasiet.py, vars docstring beskriver kedjan.
"""

from nian_rader import (
    EXAMEN_FALT,
    INTRODUKTION,
    NATIONELLA,
    NIAN_FALT,
    START_FALT,
    plocka,
    samtliga,
    totalraden,
)
from program import FORSKJUTNING


def serie_nian(nian: dict) -> list:
    return [{"ar": ar, "lasar": nian[ar]["lasar"], "meritamnen": nian[ar]["meritamnen"],
             **plocka(samtliga(nian[ar]), NIAN_FALT)} for ar in sorted(nian)]


def valfri(rad, falt):
    return plocka(rad, falt) if rad else None


def startpost(ar: int, d: dict) -> dict:
    return {"ar": ar, "lasar": d["startLasar"],
            **plocka(samtliga(d, NATIONELLA), START_FALT),
            "totalt": valfri(totalraden(d), START_FALT),
            "introduktion": valfri(samtliga(d, INTRODUKTION), START_FALT)}


def serie_start(start: dict) -> list:
    return [startpost(ar, start[ar]) for ar in sorted(start)]


def serie_examen(examen: dict) -> list:
    return [{"ar": ar, "lasar": examen[ar]["lasar"],
             **plocka(samtliga(examen[ar], NATIONELLA), EXAMEN_FALT)}
            for ar in sorted(examen)]


def matpunkt(per_ar: dict, ar: int, sista) -> dict:
    """Kedjans punkt ett år, eller varför den saknas: framtid eller rapport_saknas."""
    if ar in per_ar:
        return dict(per_ar[ar], status="ok")
    framtid = sista is not None and ar > sista
    return {"status": "framtid" if framtid else "rapport_saknas"}


def senaste(serie: list):
    return max((p["ar"] for p in serie), default=None)


def kullar(nian: list, start: list, examen: list) -> list:
    """Kullkedjan: nian år X, starten år X, examen år X+3."""
    per_start = {p["ar"]: p for p in start}
    per_examen = {p["ar"]: p for p in examen}
    return [{
        "ar": n["ar"],
        "lasarNian": n["lasar"],
        "examensar": n["ar"] + FORSKJUTNING,
        "nian": dict(n, status="ok"),
        "start": matpunkt(per_start, n["ar"], senaste(start)),
        "examen": matpunkt(per_examen, n["ar"] + FORSKJUTNING, senaste(examen)),
    } for n in sorted(nian, key=lambda p: p["ar"])]


def kompletta(kedja: list) -> int:
    return sum(1 for k in kedja
               if k["start"].get("status") == "ok" and k["examen"].get("status") == "ok")


def brottsar(serie: list):
    """Första året meritvärdet räknas över 17 ämnen i stället för 16.

    Serien får inte ritas som en obruten linje över det året: 2014 års
    228,1 och 2015 års 242,7 mäter olika saker."""
    forra = None
    for p in serie:
        if forra is not None and p["meritamnen"] != forra:
            return p["ar"]
        forra = p["meritamnen"]
    return None
