"""Meritvärdenas statistik per utbildning och sammanfattningen per år.

Delar av scripts/build_meritvarden.py; varför serierna ser ut som de gör
står där och i meritvarden_program.py.

Alla medelvärden här är ovägda: varje utbildning räknas lika mycket oavsett
hur många elever som antogs, eftersom rapporten inte redovisar antalet. Det
står också i sidans text.
"""

import math

from program import MERIT_MAX, SKOLOR

KORT = {s["namn"]: s["kort"] for s in SKOLOR}


def medel(varden):
    return round(math.fsum(varden) / len(varden), 2) if varden else None


def satt_statistik(serie: dict) -> dict:
    """Första och sista mätåret, och förändringen däremellan."""
    medelar = {a: v["medel"] for a, v in serie["varden"].items()
               if v["medel"] is not None}
    serie["antalArMedMedel"] = len(medelar)
    if medelar:
        forsta, sista = min(medelar), max(medelar)
        serie["forstaAr"], serie["sistaAr"] = int(forsta), int(sista)
        serie["forsta"], serie["sista"] = medelar[forsta], medelar[sista]
        # Förändringen är bara meningsfull mellan två skilda år
        serie["forandring"] = (round(medelar[sista] - medelar[forsta], 2)
                               if forsta != sista else None)
    else:
        serie["forstaAr"] = serie["sistaAr"] = None
        serie["forandring"] = None
    return serie


def forandring(serier: dict) -> list:
    """Utbildningslistan: varje serie med namn, skola och förändring."""
    utbildningar = []
    for serie in serier.values():
        serie["namn"] = serie["program"] + (
            " – " + serie["inriktning"] if serie["inriktning"] else "")
        serie["skolaKort"] = KORT[serie["skola"]]
        utbildningar.append(satt_statistik(serie))
    utbildningar.sort(key=lambda s: (s["skola"], s["program"], s["inriktning"]))
    return utbildningar


def nationella(utbildningar: list) -> list:
    return [u for u in utbildningar if u["typ"] != "introduktion"]


def markorer(poster: list) -> tuple:
    """Hur många som hade alla behöriga antagna och hur många en gräns.

    Hur rapporten säger att alla behöriga sökande kom in har bytt form. Till
    och med 2024 stod fotnoten 1) i stället för en antagningspoäng; från 2025
    skrivs poängen alltid ut, och de utbildningar som inte hade några lediga
    platser kvar markeras i stället med fet stil. De två markörerna är
    varandras spegelbild – utom i gränsfallet där antalet behöriga sökande
    exakt fyllde platserna, som räknas åt olika håll. Vilken markör året
    vilar på följer med i utdatan.
    """
    fetstil = any(p["utanPlatser"] is not None for p in poster)
    if fetstil:
        med_grans = sum(1 for p in poster if p["utanPlatser"])
        alla_antagna = sum(1 for p in poster
                           if p["utanPlatser"] is False and p["poang"] is not None)
    else:
        med_grans = sum(1 for p in poster if p["poang"] is not None)
        alla_antagna = sum(1 for p in poster if p["kod"] == "1")
    return fetstil, alla_antagna, med_grans


def arets_sammanfattning(ar: int, poster: list):
    varden = [p["medel"] for p in poster if p["medel"] is not None]
    if not varden:
        return None
    fetstil, alla_antagna, med_grans = markorer(poster)
    return {
        "ar": ar,
        "antal": len(varden),
        "medel": medel(varden),
        "lagsta": min(varden),
        "hogsta": max(varden),
        "antalUtbildningar": len(poster),
        "allaAntagna": alla_antagna,
        "medGrans": med_grans,
        "ovrigt": len(poster) - alla_antagna - med_grans,
        "markor": "fetstil" if fetstil else "fotnot",
    }


def sammanfattning_per_ar(utbildningar: list, ar_lista: list) -> list:
    """Sammanfattning per år för kommunens båda skolor tillsammans."""
    ut = []
    for ar in ar_lista:
        poster = [u["varden"][str(ar)] for u in nationella(utbildningar)
                  if str(ar) in u["varden"]]
        rad = arets_sammanfattning(ar, poster)
        if rad:
            ut.append(rad)
    return ut


def typens_serie(typ: str, utbildningar: list, ar_lista: list) -> dict:
    rad = {"typ": typ, "varden": {}}
    for ar in ar_lista:
        varden = [u["varden"][str(ar)]["medel"] for u in nationella(utbildningar)
                  if u["typ"] == typ and str(ar) in u["varden"]
                  and u["varden"][str(ar)]["medel"] is not None]
        if varden:
            rad["varden"][str(ar)] = {"medel": medel(varden), "antal": len(varden)}
    return rad


def per_typ(utbildningar: list, ar_lista: list) -> list:
    """Yrkesprogram mot högskoleförberedande, per år, båda skolorna ihop."""
    rader = (typens_serie(typ, utbildningar, ar_lista)
             for typ in ("hogskoleforberedande", "yrkesprogram"))
    return [rad for rad in rader if rad["varden"]]


def kallor(argangar: list) -> list:
    falt = ("ar", "rapportTitel", "kalla", "kallaUrl", "arkivUrl", "lokalPdf", "hamtad")
    return [{f: a[f] for f in falt} for a in sorted(argangar, key=lambda a: a["ar"])]


def utdata(delar: dict, argangar: list) -> dict:
    """Filens form; delar har ar, program, utbildningar, sammanfattning, perTyp."""
    return {
        "kommun": "Kungsbacka",
        "serie": "Meritvärden vid antagningen till gymnasiet",
        "ar": delar["ar"],
        "meritMax": MERIT_MAX,
        "skolor": SKOLOR,
        "program": delar["program"],
        "utbildningar": delar["utbildningar"],
        "sammanfattning": delar["sammanfattning"],
        "perTyp": delar["perTyp"],
        "kallor": kallor(argangar),
    }
