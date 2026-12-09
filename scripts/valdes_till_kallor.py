"""Uppdragen efter valet ur valbesluten och ur närvarolistorna.

Hör till bygg_valdes_till.py, vars docstring säger vad varje källa visar.
"""

import re

from personer_grund import organisation

EXTERNA = re.compile(r"patientnämnd|gemensam nämnd|säkerhetsnämnden|samverkan|revision|överförmyndare i", re.I)
KSAU = ("KSAU", "Kommunstyrelsens arbetsutskott")
KS = ("KS", "Kommunstyrelsen")
KS_PREFIX = [("kommunstyrelsens arbetsutskott", KSAU), ("kommunstyrelse", KS)]
KS_ALIAS = {"ksau": KSAU}
KS_ROLLER = {"ledamot", "ersättare", "ordförande", "vice ordförande",
             "1:e vice ordförande", "2:e vice ordförande"}


def ks_grupp(nl: str):
    return KS_ALIAS.get(nl) or next((g for p, g in KS_PREFIX if nl.startswith(p)), None)


def organgrupp(namn: str):
    """('KS'|'KSAU'|'nämnd', visningsnamn) eller None för organ som inte ska med.

    Externa organ och utskott utom KSAU tas inte med, och inte heller
    organ som varken är kommunstyrelsen eller en nämnd.
    """
    n = (namn or "").strip()
    nl = n.lower()
    if EXTERNA.search(nl):
        return None
    ks = ks_grupp(nl)
    if ks or "utskott" in nl or "nämnd" not in nl:
        return ks
    return "nämnd", n[:1].upper() + n[1:]


def parti(kod: str) -> str:
    return "L" if kod == "FP" else kod


def beslutsroll_tas_med(grupp: str, roll: str) -> bool:
    """I nämnderna bara ordförandeposterna, i KS och KSAU ledamöter, ersättare och ordförande."""
    if grupp == "nämnd":
        return "ordförande" in roll
    return roll in KS_ROLLER


def beslutsrader(d: dict) -> list:
    """[{parti, namn, organ, grupp, roll, kalla}] ur ett valbeslut."""
    protokoll = f"{d['protokoll']['organ']} {d['protokoll']['datum']}"
    ut = []
    for b in d["beslut"]:
        g = organgrupp(organisation(b["rubrik"]) or "")
        if g is None:
            continue
        ut += [{"parti": parti(r["parti"]), "namn": r["namn"], "grupp": g[0],
                "organ": g[1], "roll": r["roll"],
                "kalla": {"typ": "beslut", "protokoll": protokoll, "paragraf": b["paragraf"]}}
               for r in b["poster"] if beslutsroll_tas_med(g[0], r["roll"])]
    return ut


def narvarons_roll(u: dict, grupp: str):
    """Ledamot: titeln om den står efter namnet, annars "ledamot". Tjänstgörande
    ersättare i KS och KSAU: "ersättare" (de ordinarie ersättarna syns aldrig i
    en närvarolista; bara de som tjänstgjorde vid något av mötena). I en nämnd
    bara den som har en titel."""
    if grupp == "nämnd" and not (u["roll"] == "ledamot" and u["titel"]):
        return None
    if u["roll"] == "ledamot":
        return u["titel"] or "ledamot"
    return "ersättare"


def moten(post: dict) -> list:
    return post.get("flera_moten") or [{"datum": post["datum"], "utlasning": post["utlasning"]}]


def samla_post(samlat: dict, post: dict, g: tuple) -> None:
    """Personerna i ett organs protokoll, med alla mötesdatum där de syns.

    Ordförandens underskrift (m["ordforande_underskrift"]) är lagrad i narvaro.json men används inte
    som uppdragsrad: den visar vem som ledde just det mötet, så vice ordförande dyker upp som ordförande.
    """
    for m in moten(post):
        for u in m["utlasning"]:
            roll = narvarons_roll(u, g[0])
            if roll is not None:
                k = (parti(u["parti"]), u["namn"], g[0], g[1], roll)
                samlat.setdefault(k, set()).add((post["slug"], m["datum"]))


def narvarorad(k: tuple, v: set, forsta: dict) -> dict:
    return {"parti": k[0], "namn": k[1], "grupp": k[2], "organ": k[3], "roll": k[4],
            "kalla": {"typ": "närvarolista", "moten": sorted(f"{sl} {dt}" for sl, dt in v),
                      "fran_forsta_motet": any(dt == forsta.get(sl) for sl, dt in v)}}


def narvarorader(d: dict, period: str) -> list:
    """Närvarolistornas personer i perioden, en rad per person, organ och roll."""
    samlat, forsta = {}, {}   # forsta: organets första möte med text i perioden
    for post in d["poster"]:
        g = organgrupp(post["organ"]) if post["period"] == period and post.get("datum") else None
        if g is not None:
            forsta[post["slug"]] = post["datum"]
            samla_post(samlat, post, g)
    return [narvarorad(k, v, forsta) for k, v in sorted(samlat.items())]
