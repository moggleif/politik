"""Enkätvärdena per serie: skolans enheter sammanslagna och serien i segment.

Hör till build_enkater.py, vars docstring säger när en serie bryts.
"""

from collections import defaultdict
from decimal import ROUND_HALF_UP, Decimal

KOMMUNNIVA = ("kungsbacka", "riket", "gr")


def slut_ihop(enheter):
    """Skolans värde och antal svar ur enheternas, [(värde|None, antal)].
    Enheter utan svar (antal 0) räknas inte med. Dolt värde i någon
    enhet ger dolt värde för skolan."""
    med = [(v, n) for v, n in enheter if n != 0]
    if not med:
        return None, 0
    n_tot = sum(n for _, n in med)
    if any(v is None for v, _ in med):
        return None, n_tot
    # Decimal i stället för flyttal: värdena är decimaltal ur CSV:en och
    # medelvärdet ska avrundas till två decimaler på samma sätt på varje
    # dator och Python-version (ett flyttalsmedel som hamnar på 7,725 gav
    # 7,72 på en maskin och 7,73 på en annan).
    summa = sum(Decimal(repr(v)) * n for v, n in med)
    return float((summa / n_tot).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)), n_tot


def brott_orsak(p, fore):
    """Byter serien skala eller frågeuppsättning här, eller är något dolt?"""
    if p["v"] is None or fore["v"] is None:
        return "dolt"
    if p["skala"] != fore["skala"]:
        return "skala"
    if p["sats"] != fore["sats"]:
        return "fragor"
    if p["ar"] - fore["ar"] > 2:
        return "glapp"
    return None


def dela_i_segment(punkter):
    """punkter: [{ar, v, n, sats, skala}] sorterade på år. Returnerar
    ([[ar, v, n, segment]], [[ar, orsak]]). Se modulens docstring."""
    ut, brott = [], []
    seg, fore = 0, None
    for p in punkter:
        orsak = brott_orsak(p, fore) if fore is not None else None
        if orsak:
            seg += 1
            if orsak != "dolt":
                brott.append([p["ar"], orsak])
        ut.append([p["ar"], p["v"], p["n"], seg])
        fore = p
    return ut, brott


def granska_poster(nyckel, poster):
    """En frågesats och en skala, inga dubbla rader, en rad för kommunnivåerna."""
    sat = {p[2] for p in poster}
    skalor = {p[3] for p in poster}
    if len(sat) != 1 or len(skalor) != 1:
        raise SystemExit(f"{nyckel.entitet} {nyckel.ar} {nyckel.serie}: "
                         f"blandade frågesatser {sat}")
    if len({(p[4], p[5]) for p in poster}) != len(poster):
        raise SystemExit(f"{nyckel.entitet} {nyckel.ar} {nyckel.serie}: dubbla rader")
    if nyckel.entitet in KOMMUNNIVA and len(poster) != 1:
        raise SystemExit(f"{nyckel.kalla} {nyckel.entitet} {nyckel.ar} "
                         f"{nyckel.serie}: {len(poster)} rader")


def varde_och_antal(nyckel, poster):
    """Kommun, riket och region har en rad; en skola slås ihop ur sina enheter."""
    if [p[4] for p in poster] == [""]:
        return poster[0][0], poster[0][1]
    if any(p[1] is None for p in poster):
        raise SystemExit(f"{nyckel.entitet} {nyckel.ar} {nyckel.serie}: antal svar saknas")
    return slut_ihop([(p[0], p[1]) for p in poster])


def arspunkt(nyckel, poster):
    granska_poster(nyckel, poster)
    v, n = varde_och_antal(nyckel, poster)
    return {"ar": nyckel.ar, "v": v, "n": n,
            "sats": poster[0][2], "skala": poster[0][3]}


def per_serie(poster):
    """Nyckel utan år -> år -> punkt."""
    ut = defaultdict(dict)
    for nyckel, lista in poster.items():
        ut[nyckel[:5]][nyckel.ar] = arspunkt(nyckel, lista)
    return ut


def serier(poster):
    """entitet -> grupp -> [serie], i nyckelordning."""
    ut = defaultdict(lambda: defaultdict(list))
    for (kalla, grupp, entitet, omrade, serie), perar in sorted(per_serie(poster).items()):
        punkter, brott = dela_i_segment([perar[a] for a in sorted(perar)])
        post = {"kalla": kalla, "omrade": omrade, "serie": serie, "punkter": punkter}
        if brott:
            post["brott"] = brott
        ut[entitet][grupp].append(post)
    return {e: dict(g) for e, g in sorted(ut.items())}
