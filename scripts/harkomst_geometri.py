"""Geometrin åt hamta_harkomst.py: omslutande rektangel, yta, punkt i
polygon och rastreringen som räknar var det nya distriktets punkter låg
i den gamla indelningen.
"""

# Ungefär så många rutor läggs över distriktets omslutande rektangel.
# Talet är en avvägning: 40 000 rutor ger tiondelar som inte flyttar sig
# när det körs om, och en körtid på drygt en minut för hela kommunen.
RUTOR = 40000

# Rutor mindre än så är meningslösa – kartornas egna gränser är inte
# ritade med den noggrannheten.
MINSTA_RUTA_M = 5.0

def omslutande(ringar: list) -> tuple:
    xs = [p[0] for r in ringar for p in r]
    ys = [p[1] for r in ringar for p in r]
    return min(xs), min(ys), max(xs), max(ys)


def yta(ringar: list) -> float:
    """Nettoytan: hål räknas bort, eftersom de ritas åt andra hållet."""
    summa = 0.0
    for ring in ringar:
        for i in range(len(ring)):
            x1, y1 = ring[i]
            x2, y2 = ring[(i + 1) % len(ring)]
            summa += x1 * y2 - x2 * y1
    return abs(summa) / 2


def inuti(x: float, y: float, ringar: list) -> bool:
    """Jämnt-udda över *alla* ringar, så att en punkt i ett hål hamnar
    utanför: den korsar då både ytterkanten och hålets kant."""
    inne = False
    for ring in ringar:
        j = len(ring) - 1
        for i in range(len(ring)):
            xi, yi = ring[i]
            xj, yj = ring[j]
            if (yi > y) != (yj > y) and x < (xj - xi) * (y - yi) / (yj - yi) + xi:
                inne = not inne
            j = i
    return inne


def overlappar(b: tuple, ram: tuple) -> bool:
    x0, y0, x1, y1 = ram
    return not (b[2] < x0 or b[0] > x1 or b[3] < y0 or b[1] > y1)


def punkter(ram: tuple, steg: float):
    """Rutornas mittpunkter i rektangeln, rad för rad."""
    x0, y0, x1, y1 = ram
    y = y0 + steg / 2
    while y < y1:
        x = x0 + steg / 2
        while x < x1:
            yield x, y
            x += steg
        y += steg


def gammal_kod(x: float, y: float, kandidater: list) -> str | None:
    """Koden för det första gamla distrikt punkten ligger i."""
    return next((g["kod"] for g in kandidater
                 if g["bbox"][0] <= x <= g["bbox"][2] and g["bbox"][1] <= y <= g["bbox"][3]
                 and inuti(x, y, g["ringar"])), None)


def rastrera(nytt: dict, gamla: list) -> tuple:
    """Lägger ett rutnät över det nya distriktet och räknar var punkterna
    låg förut. Ger (antal punkter i distriktet, {gammal kod: antal},
    rutans sida i meter)."""
    x0, y0, x1, y1 = nytt["bbox"]
    steg = max(((x1 - x0) * (y1 - y0) / RUTOR) ** 0.5, MINSTA_RUTA_M)
    kandidater = [g for g in gamla if overlappar(g["bbox"], nytt["bbox"])]
    traff, inne = {}, 0
    for x, y in punkter(nytt["bbox"], steg):
        if inuti(x, y, nytt["ringar"]):
            inne += 1
            kod = gammal_kod(x, y, kandidater)
            if kod is not None:
                traff[kod] = traff.get(kod, 0) + 1
    return inne, traff, steg
