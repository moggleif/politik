"""Ämnesbetygen i årskurs 9 samlade till en serie per ämne.

Hör till build_amnesbetyg.py.
"""

HUVUDMAN = "Samtliga"

# Mått som bärs över per ämne och år
FALT = ["antal", "antalFlickor", "antalPojkar", "betygspoang", "andelAE",
        "betygspoangFlickor", "andelAEFlickor", "betygspoangPojkar", "andelAEPojkar"]


def per_amne(arsfiler: list) -> dict:
    """ämne -> år -> rapportens rad för huvudmannatypen Samtliga."""
    ut = {}
    for d in arsfiler:
        for rad in d["amnen"]:
            if rad["huvudman"] == HUVUDMAN:
                ut.setdefault(rad["amne"], {})[d["ar"]] = rad
    return ut


def arsvarde(rad: dict | None) -> dict | None:
    """Ett års mätvärden. Null när ämnet saknas det året.

    Könsskillnaden är bara meningsfull när båda talen redovisas, och
    `dolt` säger att Skolverket dubbelprickat raden (`..`).
    """
    if rad is None:
        return None
    post = {f: rad.get(f) for f in FALT}
    f, p = rad.get("betygspoangFlickor"), rad.get("betygspoangPojkar")
    post["konsskillnad"] = round(f - p, 1) if f is not None and p is not None else None
    post["dolt"] = rad.get("markor") == ".."
    return post


def forandring(varden: dict, med: list) -> float | None:
    if len(med) < 2:
        return None
    return round(varden[med[-1]]["betygspoang"] - varden[med[0]]["betygspoang"], 1)


def amnesserie(namn: str, rader: dict, ar: list) -> dict:
    """Ämnets serie över alla läsår, med första och sista året med poäng."""
    varden = {a: arsvarde(rader.get(a)) for a in ar}
    med = [a for a in ar if varden[a] and varden[a]["betygspoang"] is not None]
    forsta, sista = (med[0], med[-1]) if med else (None, None)
    return {
        "namn": namn,
        "varden": varden,
        "arMedPoang": len(med),
        "forstaAr": forsta,
        "sistaAr": sista,
        "forsta": varden[forsta]["betygspoang"] if med else None,
        "sista": varden[sista]["betygspoang"] if med else None,
        "forandring": forandring(varden, med),
        "redovisas": bool(med),
    }


def amnen(arsfiler: list) -> list:
    """En serie per ämne, i namnordning."""
    ar = [d["ar"] for d in arsfiler]
    rader = per_amne(arsfiler)
    return [amnesserie(namn, rader[namn], ar) for namn in sorted(rader)]
