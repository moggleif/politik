"""Personfilernas källor, en funktion per källa som lägger sina uppgifter
på personregistret, i den ordning build_personer.bygg anropar dem.

Del av scripts/build_personer.py, som beskriver vad varje källa säger.
"""

import re

from personer_grund import PARTI_PER_NAMN, VAL, nyckel, organisation, troman_index

KANDIDATLISTA = "Valmyndighetens kandidatlista"


def lagg_lista(P, ar: int, lista: dict) -> None:
    """En kandidatlista. Ett namn två gånger på samma lista är tvetydigt."""
    sedda = {}
    for k in lista["kandidater"]:
        if k["namn"] is None:
            continue   # namnet gallrat av Valmyndigheten (2014, 2018): plats finns, namn inte
        P.finns(k["namn"])["kandidaturer"].append({
            "val": ar, "listnamn": lista["listnamn"], "listnummer": lista["listnummer"],
            "plats": k["plats"], "samtycke": k["samtycke"], "uppgift": k["uppgift"]})
        n = nyckel(k["namn"])
        if n in sedda:
            P.tvetydiga.append({"namn": k["namn"],
                                "var": f"kandidatlista {ar} (plats {sedda[n]} och {k['plats']})"})
        sedda[n] = k["plats"]


def lagg_kandidaturer(P, kandidater: dict) -> None:
    for ar, fil in sorted(kandidater.items()):
        parti = next((p for p in fil["partier"] if p["namn"] == P.parti.namn), None)
        for lista in (parti["listor"] if parti else []):
            lagg_lista(P, ar, lista)


def partiets_lista(kandidater: dict, val: int, korts: set):
    return next((q for q in kandidater.get(val, {}).get("partier", [])
                 if PARTI_PER_NAMN.get(q["namn"]) in korts), None)


def bekraftad_kandidatur(b: dict, lista: dict) -> dict:
    """En plats ur matchningen. Finns platsen inte på den hämtade listan
    (SD 2010 plats 3: XML-filen har bara två platser) märks det."""
    k = next((k for l in lista["listor"] for k in l["kandidater"] if k["plats"] == b["plats"]), None)
    extra = {"plats_saknas_pa_hamtad_lista": True} if k is None else {}
    k = k or {}
    return {**extra,
            "val": b["val"], "listnamn": lista["listor"][0]["listnamn"],
            "listnummer": lista["listor"][0]["listnummer"],
            "plats": b["plats"], "samtycke": None, "uppgift": k.get("uppgift"),
            "alder": k.get("alder"), "kon": k.get("kon"),
            "kalla": b.get("status") or "matchning, bekräftad av uppdragsgivaren",
            "sakerhet": b["sakerhet"]}


def lagg_bekraftade(P, bekraftade: list, kandidater: dict) -> None:
    """Platser på 2010–2018 års listor där Valmyndigheten gallrat namnet:
    namnet kommer från matchningen (scripts/bygg_matchning.py), bekräftad
    av uppdragsgivaren."""
    korts = P.parti.korts
    for b in (b for b in bekraftade if b["parti"] in korts):
        lista = partiets_lista(kandidater, b["val"], korts)
        if lista is not None:
            P.finns(b["namn"])["kandidaturer"].append(bekraftad_kandidatur(b, lista))


def uppdraget(r: dict, b: dict, var: tuple) -> dict:
    datum, ar, period = var
    return {"mandatperiod": period, "val": ar, "protokoll": datum,
            "paragraf": b["paragraf"], "rubrik": b["rubrik"],
            "organisation": organisation(b["rubrik"]),
            "roll": r["roll"], "ordning": r["ordning"]}


def lagg_beslut(P, b: dict, var: tuple) -> None:
    """Ett valbeslut. "Vakant" är en tom plats, ingen person, och samma
    namn två gånger i samma roll är tvetydigt."""
    sedda = set()
    for r in (r for r in b["poster"] if r["parti"] in P.parti.korts):
        if re.search(r"(?i)\bvakant\b", r["namn"]):
            P.ej_personer.append({"protokoll": var[0], "paragraf": b["paragraf"], "rad": r["namn"]})
            continue
        P.finns(r["namn"])["uppdrag"].append(uppdraget(r, b, var))
        k = (nyckel(r["namn"]), r["roll"])
        if k in sedda and organisation(b["rubrik"]):
            P.tvetydiga.append({"namn": r["namn"], "var": f"{var[0]} § {b['paragraf']} ({r['roll']})"})
        sedda.add(k)


def lagg_valbeslut(P, valbeslut: dict) -> None:
    for datum, fil in sorted(valbeslut.items()):
        ar = next(a for a, (_, d, _) in VAL.items() if datum in d)
        for b in fil["beslut"]:
            lagg_beslut(P, b, (datum, ar, VAL[ar][0]))


def narvarons_val(post: dict, valbeslut: dict):
    """Valåret för en närvarolista som behövs, annars None: perioden har
    valbeslut, eller listan saknar datum."""
    ar = next((a for a, (per, _, _) in VAL.items() if per == post["period"]), None)
    if ar is None or not post.get("datum"):
        return None
    if VAL[ar][1] and all(d in valbeslut for d in VAL[ar][1]):
        return None
    return ar


def lagg_narvaro(P, narvaro, valbeslut: dict) -> None:
    """Perioder utan valbeslut: närvarolistan på organets första protokoll
    med text är ersättningskälla. Märks `kalla: "närvarolista"` så att den
    aldrig förväxlas med ett fastställt val; övriga uppdrag får
    `kalla: "valbeslut"`."""
    for post in (narvaro or {}).get("poster", []):
        ar = narvarons_val(post, valbeslut)
        utlasning = post["utlasning"] if ar is not None else []
        for u in (u for u in utlasning if u["parti"] in P.parti.korts):
            P.finns(u["namn"])["uppdrag"].append({
                "mandatperiod": post["period"], "val": ar, "protokoll": post["datum"],
                "kalla": "närvarolista", "organisation": post["organ"],
                "roll": u["titel"] or u["roll"],
                "rubrik": None, "paragraf": None, "ordning": None})
    for u in (u for p in P.perso.values() for u in p["uppdrag"]):
        u.setdefault("kalla", "valbeslut")


def markera_mandat(P, valda) -> None:
    """Vilka kandidaturer blev mandat? (data/valda/<år>.json: plats på
    partiets lista)"""
    for c in (c for p in P.perso.values() for c in p["kandidaturer"]):
        c.setdefault("kalla", KANDIDATLISTA)
        v = (valda or {}).get(c["val"])
        if v is not None:
            c["vald"] = any((k, c["plats"]) in v for k in (P.parti.kort, *P.parti.alias))


def tromanposten(t, korts: set) -> dict:
    if t and korts & t["parti"]:
        return {"funnen": True, "id": t["id"], "parti": sorted(t["parti"])}
    if t:
        # Samma namn finns i registret men i ett annat parti: troligen en
        # annan person, så den räknas inte som bekräftelse.
        return {"funnen": False, "annan_med_samma_namn": {
            "id": t["id"], "parti": sorted(t["parti"])}}
    return {"funnen": False}


def bekrafta_troman(P, troman: dict) -> None:
    tidx = troman_index(troman)
    for k, p in P.perso.items():
        p["troman"] = tromanposten(tidx.get(k), P.parti.korts)
