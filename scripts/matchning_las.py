"""Läsningen av de filer matchningen bygger på: kandidaterna, de avgjorda
platserna och kopplingarna, protokollens namn, de valda och fullmäktiges
närvarologg. Se scripts/bygg_matchning.py."""

import json
from pathlib import Path

from matchning_grund import PARTI_AB, PERIOD_AV_PROTOKOLL_AR, VAL, alder_ur, nyckel, ord_ur, partiet

ROT = Path(__file__).resolve().parent.parent
DATA = ROT / "data"


def las(fil: Path):
    return json.loads(fil.read_text(encoding="utf-8"))


def kandidat(ar: int, ab: str, k: dict) -> dict:
    return {"val": ar, "parti": ab, "plats": k["plats"], "namn": k.get("namn"),
            "alder": alder_ur(k), "kon": k.get("kon"), "ord": ord_ur(k),
            "uppgift": k.get("uppgift")}


def las_kandidater() -> dict:
    """{val: {parti: [kandidat…]}} med ålder, kön, ord och (2022/2026) namn."""
    ut = {}
    for ar in VAL:
        fil = DATA / "kandidater" / f"{ar}.json"
        if not fil.exists():
            continue
        ut[ar] = {PARTI_AB[p["namn"]]: [kandidat(ar, PARTI_AB[p["namn"]], k) for k in p["listor"][0]["kandidater"]]
                  for p in las(fil)["partier"] if PARTI_AB.get(p["namn"])}
    return ut


def lasa_bestamda(kand: dict) -> list:
    """Lägger `bestamt` (namn) på de platser som uppdragsgivaren avgjort i
    data/kopplingar_platser.json. Returnerar listan med besluten."""
    fil = DATA / "kopplingar_platser.json"
    if not fil.exists():
        return []
    beslut = las(fil)["platser"]
    for b in beslut:
        k = next(k for k in kand[b["val"]][b["parti"]] if k["plats"] == b["plats"])
        k["bestamt"] = b["namn"]
    return beslut


def _valbeslut():
    for f in sorted((DATA / "uppdrag").glob("*_val_*.json")):
        d = las(f)
        period = PERIOD_AV_PROTOKOLL_AR.get(int(d["protokoll"]["datum"][:4]))
        kalla = f"valbeslut {d['protokoll']['organ']} {d['protokoll']['datum']}"
        for b in d["beslut"]:
            for r in b["poster"]:
                yield partiet(r["parti"]), period, r["namn"], kalla


def _loggar():
    for f in sorted((DATA / "uppdrag").glob("kf_logg_*.json")):
        d = las(f)
        for r in d["ledamoter"]:
            yield r["parti"], d["mandatperiod"], r["namn"], f"fullmäktiges närvarologg {d['datum']}"


def _narvaro():
    narv = DATA / "uppdrag" / "narvaro.json"
    if not narv.exists():
        return
    for post in las(narv)["poster"]:
        for u in post.get("utlasning", []):
            yield partiet(u["parti"]), post["period"], u["namn"], f"närvaro {post['organ']} {post['datum']}"


def protokollnamn() -> dict:
    """{(parti, mandatperiod): {nyckel(namn): {källor}}} ur valbeslut,
    närvarolistor och fullmäktiges närvarologg."""
    ut = {}
    for kalla in (_valbeslut, _loggar, _narvaro):
        for parti, period, namn, text in kalla():
            if parti and namn and period:
                ut.setdefault((parti, period), {}).setdefault(nyckel(namn), set()).add(text)
    return ut


def samma_person():
    """({(parti, namn): kanonisk nyckel}, kanon-funktion) ur data/kopplingar.json:
    personer som uppdragsgivaren avgjort är samma i flera partier delar ålder."""
    samma = {}
    kopp_fil = DATA / "kopplingar.json"
    kopplingar = las(kopp_fil)["kopplingar"] if kopp_fil.exists() else []
    for kp in (k for k in kopplingar if k["avgorande"] == "samma"):
        forst = (kp["poster"][0]["parti"], nyckel(kp["poster"][0]["namn"]))
        for po in kp["poster"]:
            samma[(po["parti"], nyckel(po["namn"]))] = forst

    def kanon(parti, namn):
        return samma.get((parti, nyckel(namn)), (parti, nyckel(namn)))
    return samma, kanon


def las_valda(ar: int) -> list:
    return las(DATA / "valda" / f"{ar}.json")["ledamoter"]


def las_logg(period: str):
    """Fullmäktiges första närvarologg i arkivet för perioden, eller None."""
    for f in sorted((DATA / "uppdrag").glob("kf_logg_*.json")):
        lg = las(f)
        if lg["mandatperiod"] == period:
            return lg
    return None


def las_bekraftade() -> list:
    fil = DATA / "matchning" / "bekraftade.json"
    return las(fil)["platser"] if fil.exists() else []
