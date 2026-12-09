"""Fullmäktiges möten summerade år för år.

Hör till build_fullmaktige.py.
"""


def medel(tal: list) -> int | None:
    return round(sum(tal) / len(tal)) if tal else None


def arssumma(a: int, pa: list[dict]) -> dict:
    """Ett års möten: inspelad tid, visningar och Screen9:s ärenden och inlägg."""
    med = [m for m in pa if m["sekunder"] is not None]
    yt = [m["youtube"]["visningar"] for m in pa if m["youtube"]]
    s9 = [m["screen9"] for m in pa if m["screen9"] and m["screen9"]["arenden"]]
    langst = max(med, key=lambda m: m["sekunder"]) if med else None
    return {
        "ar": a,
        "moten": len(pa),
        "inspelade": len(med),
        "sekunder": sum(m["sekunder"] for m in med) if med else None,
        "snittSekunder": medel([m["sekunder"] for m in med]),
        "langst": {"datum": langst["datum"], "sekunder": langst["sekunder"]} if langst else None,
        "youtubeVideor": len(yt),
        "visningar": sum(yt) if yt else None,
        "snittVisningar": medel(yt),
        "arenden": sum(x["antalArenden"] for x in s9) if s9 else None,
        "inlagg": sum(x["antalInlagg"] for x in s9) if s9 else None,
    }


def ar_for_ar(lista: list[dict]) -> list[dict]:
    return [arssumma(a, [m for m in lista if m["ar"] == a])
            for a in sorted({m["ar"] for m in lista})]
