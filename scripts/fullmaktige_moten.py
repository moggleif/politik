"""Fullmäktiges möten per datum ur de tre källorna, med avvikelserna mellan dem.

Hör till build_fullmaktige.py, vars docstring säger vilka avvikelser som
redovisas i stället för att rättas.
"""

from fullmaktige_datum import datum_ur_lank, datum_ur_text, sekunder
from fullmaktige_inlagg import arenden


class Moten:
    """Mötena per datum och anmärkningarna som källorna ger upphov till."""

    def __init__(self):
        self.per_datum: dict[str, dict] = {}
        self.anmarkningar: list[dict] = []

    def mote(self, d: str) -> dict:
        return self.per_datum.setdefault(d, {"datum": d, "ar": int(d[:4]),
                                             "screen9": None, "youtube": None,
                                             "kommunlank": None})

    def lista(self) -> list[dict]:
        """Mötena i datumordning, med längden ur den inspelning som gäller."""
        lista = sorted(self.per_datum.values(), key=lambda m: m["datum"])
        for m in lista:
            inspelning = m["screen9"] or m["youtube"]
            m["sekunder"] = inspelning["sekunder"] if inspelning else None
            m["plattform"] = ("Screen9" if m["screen9"] else "YouTube") if inspelning else None
        return lista


def screen9_post(s: dict) -> dict:
    a = arenden(s["kapitel"])
    return {
        "url": s["url"],
        "titel": s["titel"],
        "sekunder": round(s["sekunder"]),
        "arenden": a if a else None,
        "antalArenden": sum(1 for x in a if x["titel"] is not None) if a else None,
        "antalInlagg": sum(x["inlagg"] for x in a) if a else None,
    }


def las_screen9(moten: Moten, screen9: dict) -> dict[str, str]:
    """Screen9, till titelns datum. Ger datumet per sändningsadress."""
    per_url = {}
    for s in screen9["sandningar"]:
        d = datum_ur_text(s["titel"])
        if d is None:
            raise SystemExit(f"Screen9: inget datum i titeln {s['titel']!r}")
        m = moten.mote(d)
        if m["screen9"] is not None:
            raise SystemExit(f"Två Screen9-sändningar med datumet {d}")
        m["screen9"] = screen9_post(s)
        per_url[s["url"]] = d
    return per_url


def las_kommunlankar(moten: Moten, kommunsidan: dict, per_url: dict[str, str]) -> None:
    """Kommunens länkar, till länktextens datum."""
    for lank in kommunsidan["lankar"]:
        d = datum_ur_lank(lank["rubrik"], lank["text"])
        mal = per_url.get(lank["url"])
        if mal is None:
            raise SystemExit(f"Kommunsidan länkar till {lank['url']}, som inte hämtats")
        moten.mote(d)["kommunlank"] = {"text": lank["text"], "url": lank["url"],
                                       "lederTill": mal}
        if mal != d:
            moten.anmarkningar.append({"datum": d, "slag": "kommunlank", "lederTill": mal})


def youtube_post(v: dict, sand: str) -> dict:
    return {
        "url": f"https://www.youtube.com/watch?v={v['id']}",
        "titel": " ".join(v["titel"].split()),
        "sekunder": sekunder(v["langd"]),
        "visningar": v["visningar"],
        "live": v["datumtext"].startswith("Streamades live"),
        "sandningsdatum": sand,
    }


def youtube_datum(v: dict) -> tuple[str, str]:
    """Titelns datum och sändningsdatumet för en video."""
    d = datum_ur_text(v["titel"])
    if d is None:
        raise SystemExit(f"YouTube: inget datum i titeln {v['titel']!r}")
    sand = datum_ur_text(v["datumtext"])
    if sand is None:
        raise SystemExit(f"YouTube {v['id']}: inget datum i {v['datumtext']!r}")
    return d, sand


def las_youtube(moten: Moten, youtube: dict) -> None:
    """YouTube, till titelns datum."""
    for v in youtube["videor"]:
        d, sand = youtube_datum(v)
        m = moten.mote(d)
        if m["youtube"] is not None:
            raise SystemExit(f"Två YouTube-videor med datumet {d}")
        m["youtube"] = youtube_post(v, sand)
        if sand != d:
            moten.anmarkningar.append({"datum": d, "slag": "sandningsdatum",
                                       "sandningsdatum": sand})
