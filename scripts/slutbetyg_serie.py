"""En slutbetygsserie: skolenheterna ihopvägda och åren lagda efter varandra.

Hör till build_slutbetyg.py, vars docstring säger varför en flytt blir en
serie och en parallell utbildning två.
"""

import math

from program import typ_av
from slutbetyg_skolor import KORTNAMN, nyckel_skola

# Talen som vägs ihop från skolenhet till skola. Alla är medelvärden eller
# andelar per elev, så vikten är antalet avgångselever i varje fall.
MATT = ("betygspoang", "betygspoangExamen", "andelExamen",
        "andelGrundlBehorighet")


def vag_ihop(rader: list) -> dict:
    """Väger ihop skolenheternas rader till en siffra per mått.

    Varje mått vägs för sig, med antalet elever i de rader som faktiskt
    redovisar måttet. En rad kan ha betygspoäng men dold examensandel, och
    då ska examensandelen inte tyst få en vikt den inte har.
    """
    ut = {"antal": sum(r["antal"] for r in rader if r["antal"] is not None) or None}
    for matt in MATT:
        med = [r for r in rader
               if r.get(matt) is not None and r["antal"] not in (None, 0)]
        vikt = sum(r["antal"] for r in med)
        ut[matt] = round(math.fsum(r[matt] * r["antal"] for r in med) / vikt, 2) if vikt else None
        # Hur stor del av eleverna måttet faktiskt bygger på. Är den mindre
        # än hela årskullen saknas en eller flera enheter i snittet.
        ut[matt + "Vikt"] = vikt or None
    ut["enheter"] = len(rader)
    ut["dolda"] = sum(1 for r in rader if r["antal"] is None)
    return ut


def har_nagot(varde: dict) -> bool:
    """Redovisar årgången något alls för utbildningen?"""
    return any(varde.get(m) is not None for m in MATT)


def samla_varden(skolor_har: dict) -> dict:
    """Skolornas år lagda efter varandra, med skolan i varje år.

    Den skola som faktiskt redovisar året vinner. Övriga skolors rader för
    samma år är tomma och skulle bara skugga det.
    """
    varden = {}
    for skola in sorted(skolor_har, key=nyckel_skola):
        for ar, v in skolor_har[skola].items():
            if ar in varden and not har_nagot(v):
                continue
            varden[ar] = dict(v, skola=skola)
    return varden


def skolhistorik(med_data: dict) -> list:
    """Vilka år varje skola redovisat programmet, i den ordning de började."""
    return [{"skola": skola, "forstaAr": ar[0], "sistaAr": ar[-1]}
            for skola, ar in sorted(med_data.items(),
                                    key=lambda kv: (kv[1][0], nyckel_skola(kv[0])))]


def nuvarande_skola(historik: list, skolor_har: dict) -> str:
    """Var programmet ligger nu: skolan i det senaste året som redovisats."""
    if historik:
        return max(historik, key=lambda h: h["sistaAr"])["skola"]
    return sorted(skolor_har, key=nyckel_skola)[0]


def poangfalt(varden: dict) -> dict:
    """Första och sista året med betygspoäng, och förändringen mellan dem.

    Förändringen är bara meningsfull mellan två skilda år.
    """
    poang = {a: v["betygspoang"] for a, v in varden.items()
             if v["betygspoang"] is not None}
    if not poang:
        return {"antalArMedPoang": 0, "forstaAr": None, "sistaAr": None,
                "forandring": None}
    forsta, sista = min(poang), max(poang)
    return {
        "antalArMedPoang": len(poang),
        "forstaAr": int(forsta), "sistaAr": int(sista),
        "forsta": poang[forsta], "sista": poang[sista],
        "forstaSkola": varden[forsta]["skola"],
        "sistaSkola": varden[sista]["skola"],
        "forandring": (round(poang[sista] - poang[forsta], 2)
                       if forsta != sista else None),
    }


def gor_serie(program: str, skolor_har: dict, med_data: dict, delad: bool) -> dict:
    """En serie ur en eller flera skolors årgångar av samma program.

    Är serien odelad har programmet legat på en skola i taget, och åren
    läggs efter varandra till en enda linje: flyttar programmet tar det
    de gamla åren med sig. Året hämtas från den skola som redovisar det.
    Namnet bär skolan bara när den behövs för att skilja två utbildningar
    åt. Ett program som flyttat är fortfarande ett program.
    """
    varden = samla_varden(skolor_har)
    historik = skolhistorik(med_data)
    nuvarande = nuvarande_skola(historik, skolor_har)
    return {
        "program": program,
        "skola": nuvarande,
        "skolar": sorted(skolor_har, key=nyckel_skola),
        "skolhistorik": historik,
        "delad": delad,
        "namn": f"{program} – {KORTNAMN.get(nuvarande, nuvarande)}" if delad else program,
        "typ": typ_av(program),
        "varden": varden,
        **poangfalt(varden),
    }
