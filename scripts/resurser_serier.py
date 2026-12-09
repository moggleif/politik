"""Resurssidans nyckeltal, en serie per område.

Hör till build_resurser.py.
"""


def serie(varden: dict, decimaler: int) -> dict:
    """En serie för ett område: värdena plus var den börjar, slutar och
    når sina ytterlägen."""
    ar = sorted(int(a) for a in varden)
    if not ar:
        return None
    v = {a: round(varden[str(a)], decimaler) for a in ar}
    return {
        "varden": v,
        "forstaAr": ar[0],
        "sistaAr": ar[-1],
        "forsta": v[ar[0]],
        "sista": v[ar[-1]],
        "hogsta": max(v.values()),
        "hogstaAr": max(v, key=lambda a: v[a]),
        "lagsta": min(v.values()),
        "lagstaAr": min(v, key=lambda a: v[a]),
    }


def bygg_post(post: dict) -> dict:
    """Ett nyckeltal med sina områdesserier.

    Antal decimaler följer måttet: procent och miljoner kronor redovisas
    med en decimal, kronor per elev som hela kronor."""
    decimaler = 0 if post.get("enhet") == "kronor per elev" else 1
    rad = {
        "nyckel": post["nyckel"],
        "etikett": post["etikett"],
        "enhet": post.get("enhet"),
        "kolada": post["kolada"],
        "koladaTitel": post.get("koladaTitel"),
        "definition": post.get("definition"),
        "omraden": {},
    }
    if "tecken" in post:
        rad["tecken"] = post["tecken"]
    serier = {kod: serie(varden, decimaler) for kod, varden in post["omraden"].items()}
    rad["omraden"] = {kod: s for kod, s in serier.items() if s is not None}
    return rad


def alla_ar(serier: list, befolkning: dict) -> list:
    return sorted({a for s in serier for o in s["omraden"].values() for a in o["varden"]}
                  | set(befolkning))
