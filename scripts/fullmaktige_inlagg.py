"""Ärendena och inläggen ur Screen9:s kapitelmarkeringar, räknade per parti.

Hör till build_fullmaktige.py, vars docstring beskriver kapitlens form.
"""

import re
from collections import Counter

from fullmaktige_datum import datum_ur_text

INLAGG = re.compile(r"^(?P<namn>.+?)\s*\((?P<parti>[^()]+)\)\s*(?:[-–]\s*(?P<typ>.+))?$")

UTAN_PARTI = "utan partibeteckning"
TYPER = {None: "anforanden", "replik": "repliker", "ordningsfråga": "ordningsfragor"}


def tolka_inlagg(titel: str) -> dict:
    """Ett kapitel på nivå 1 som namn, parti och slag av inlägg."""
    m = INLAGG.match(titel.strip())
    if not m:
        return {"namn": titel.strip(), "parti": UTAN_PARTI, "typ": "anforanden"}
    typ = (m.group("typ") or "").strip().lower() or None
    if typ not in TYPER:
        raise SystemExit(f"Okänt slag av inlägg: {titel!r}")
    return {"namn": m.group("namn"), "parti": m.group("parti").strip(), "typ": TYPER[typ]}


def arende(titel, k):
    return {"titel": titel, "start": round(k["start"]), "inlagg": 0}


def lagg_till_inlagg(ut: list[dict], k: dict) -> None:
    """Räknar inlägget till det senaste ärendet, eller till en post före det första."""
    if not ut:
        ut.append(arende(None, k))
    ut[-1]["inlagg"] += 1


def arenden(kapitel: list[dict]) -> list[dict]:
    """Ärendena (nivå 0) med sina inlägg (nivå 1) räknade.

    Inlägg före det första ärendet hör inte till något ärende. De samlas
    i en egen post med titeln None, som sidan visar som "före första
    ärendet" och som inte räknas som ett ärende – de tappas alltså inte
    bort, men blir inte heller en punkt på dagordningen."""
    ut = []
    for k in kapitel:
        if k["niva"] == 0:
            ut.append(arende(k["titel"], k))
        elif k["niva"] == 1:
            lagg_till_inlagg(ut, k)
        else:
            raise SystemExit(f"Okänd kapitelnivå {k['niva']}: {k['titel']!r}")
    return ut


def partiraknare(kapitel: list[dict]) -> dict[str, Counter]:
    per_parti: dict[str, Counter] = {}
    for k in kapitel:
        if k["niva"] != 1:
            continue
        i = tolka_inlagg(k["titel"])
        per_parti.setdefault(i["parti"], Counter())[i["typ"]] += 1
    return per_parti


def addera(mal: dict[str, Counter], raknare: dict[str, Counter]) -> None:
    for parti, c in raknare.items():
        mal.setdefault(parti, Counter()).update(c)


def inlagg_per_ar(sandningar: list[dict]) -> dict[int, dict[str, Counter]]:
    """Inläggen per parti för varje år, efter sändningens titeldatum.

    Ett år kommer med först när en sändning det året har ett inlägg.
    """
    per_ar: dict[int, dict[str, Counter]] = {}
    for s in sandningar:
        raknare = partiraknare(s["kapitel"])
        if raknare:
            addera(per_ar.setdefault(int(datum_ur_text(s["titel"])[:4]), {}), raknare)
    return per_ar


def partilista(raknare: dict[str, Counter]) -> list[dict]:
    rader = [{"parti": p, "anforanden": c["anforanden"], "repliker": c["repliker"],
              "ordningsfragor": c["ordningsfragor"], "totalt": sum(c.values())}
             for p, c in raknare.items()]
    return sorted(rader, key=lambda r: (-r["totalt"], r["parti"]))


def partier(sandningar: list[dict]) -> dict:
    """Inlägg per parti, per år och totalt."""
    per_ar = inlagg_per_ar(sandningar)
    totalt: dict[str, Counter] = {}
    for raknare in per_ar.values():
        addera(totalt, raknare)
    return {
        "ar": sorted(per_ar),
        "totalt": partilista(totalt),
        "perAr": {str(a): partilista(r) for a, r in sorted(per_ar.items())},
    }
