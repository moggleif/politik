"""Valresultatfilens form: valets namn, partilistan och källorna.

Del av scripts/build_valresultat.py, som beskriver filerna som byggs.
"""

from hamta_valresultat import VALEN
from val import KOMMUN, OVRIGA, partinamn


def partilista(totalt: dict, senaste: int) -> list:
    """Partierna efter hur stora de var i det senaste valet, så att sidans
    teckenförklaring och tabell börjar med de största. ÖVR sist: det är
    ingen egen politisk riktning utan en restpost."""
    partier = sorted(totalt["roster"],
                     key=lambda p: (p == OVRIGA,
                                    -(totalt["roster"][p].get(str(senaste)) or 0),
                                    p))
    return [{"kod": p, "namn": partinamn(p)} for p in partier]


def valets_namn(valnyckel: str) -> dict:
    """Valets namn i fyra längder, för sidans fyra slags text: nyckeln i
    adressraden, etiketten i väljaren, rubrikens "Val till …" och den
    löpande textens "i kommunvalet 2026"."""
    val = VALEN[valnyckel]
    return {
        "kommun": "Kungsbacka",
        "kommunkod": KOMMUN,
        "valNyckel": valnyckel,
        "valEtikett": val["etikett"],
        "val": val["namn"],
        "valKort": val["kort"],
        "valenKort": val["valen"],
    }


def kallfalt(kallor: dict, ar: list, delat) -> dict:
    harkomst = delat.harkomst or {}
    return {
        "kalla": {str(a): {"kalla": kallor[a]["kalla"],
                           "kallaUrl": kallor[a]["kallaUrl"],
                           "sidaUrl": kallor[a]["sidaUrl"],
                           "hamtad": kallor[a]["hamtad"]} for a in ar},
        "kallaJamforbarhet": delat.jamforbarhet.get("kalla", {}),
        "kallaHarkomst": ({"kalla": harkomst["kalla"]["kalla"],
                           "kallaUrl": harkomst["kalla"].get("sidaUrl"),
                           "metod": harkomst["metod"]}
                          if harkomst.get("kalla") else None),
        "senastUppdaterad": max(kallor[a]["hamtad"] for a in ar),
    }


def utdata(indata, ind, delar: dict) -> dict:
    kallor = indata.kallor
    return {
        **valets_namn(indata.valnyckel),
        "ar": ind.ar,
        "overgangar": ind.overgangar,
        "rakningstillfalle": {str(a): kallor[a]["rakningstillfalle"]
                              for a in ind.ar if kallor[a].get("rakningstillfalle")},
        **delar,
        **kallfalt(kallor, ind.ar, indata),
    }
