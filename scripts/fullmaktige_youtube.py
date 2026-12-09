"""Läser YouTube-spellistan och videosidorna åt hamta_fullmaktige.py:
videornas titel och längd ur spellistan, och visningar och
sändningsdatum ur varje videos sida. Allt står i sidans `ytInitialData`.
"""

import json
import re

LANGD = re.compile(r"(?:\d+:)?\d{1,2}:\d{2}")
VISNINGAR = re.compile(r"[\d\s  ]+ visningar?")


def ytdata(sida: str, namn: str) -> dict:
    m = re.search(r"var ytInitialData = (\{.*?\});</script>", sida, re.S)
    if not m:
        raise SystemExit(f"YouTube: hittade ingen sidata i {namn}")
    return json.loads(m.group(1))


def noder(o, nyckel):
    if isinstance(o, dict):
        if nyckel in o:
            yield o[nyckel]
        for v in o.values():
            yield from noder(v, nyckel)
    elif isinstance(o, list):
        for v in o:
            yield from noder(v, nyckel)


def texter(o) -> list[str]:
    return [t for k in ("text", "content", "simpleText")
            for t in noder(o, k) if isinstance(t, str)]


def videopost(post: dict) -> dict:
    vid = post.get("contentId")
    alla = texter(post)
    langder = [t for t in alla if LANGD.fullmatch(t)]
    titlar = [t for t in alla if "ullmäktige" in t]
    if not vid or len(langder) != 1 or not titlar:
        raise SystemExit(f"Spellistan: kunde inte läsa längd och titel för {vid}")
    return {"id": vid, "titel": titlar[0], "langd": langder[0]}


def las_spellistan(sida: str) -> tuple[list[dict], int]:
    """Videorna i spellistan och det antal spellistan själv anger."""
    videor = [videopost(p) for p in noder(ytdata(sida, "spellistan"), "lockupViewModel")]
    antal = re.search(r'"(\d+) videor"', sida) or re.search(r"(\d+) videor", sida)
    if not videor or not antal:
        raise SystemExit("Spellistan: inga videor, eller inget antal angivet")
    return videor, int(antal.group(1))


def las_video(vid: str, sida: str) -> dict:
    """Exakta visningar och sändningsdatum ur videons sida."""
    data = ytdata(sida, vid)
    vy = next(noder(data, "videoViewCountRenderer"), None)
    visn = texter(vy.get("viewCount", {})) if vy else []
    datum = texter(next(noder(data, "dateText"), {}))
    if len(visn) != 1 or not VISNINGAR.fullmatch(visn[0]):
        raise SystemExit(f"YouTube {vid}: kunde inte läsa antalet visningar ({visn})")
    if len(datum) != 1:
        raise SystemExit(f"YouTube {vid}: kunde inte läsa sändningsdatumet")
    return {"visningar": int(re.sub(r"\D", "", visn[0])), "datumtext": datum[0]}
