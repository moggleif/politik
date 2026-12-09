"""Det matchningen av kandidaturer delar: valen, partiernas förkortningar,
mandatperioderna, normaliseringen av namn och ord och uppslaget med
tolerans för stavning. Inga filer läses här. Se scripts/bygg_matchning.py."""

import difflib
import re
import unicodedata

VAL = [2010, 2014, 2018, 2022, 2026]
PARTI_AB = {
    "Moderaterna": "M", "Moderata Samlingspartiet": "M",
    "Arbetarepartiet-Socialdemokraterna": "S", "Centerpartiet": "C",
    "Liberalerna (tidigare Folkpartiet)": "L", "Folkpartiet liberalerna": "L",
    "Kristdemokraterna": "KD", "Miljöpartiet de gröna": "MP",
    "Sverigedemokraterna": "SD", "Vänsterpartiet": "V", "Kungsbackaborna": "KB",
}
ALLMANNA = {"kungsbacka", "pensionar", "pensionär", "student", "egen foretagare", "egenforetagare"}
PERIOD_AV_VAL = {2010: "2011–2014", 2014: "2015–2018", 2018: "2019–2022", 2022: "2023–2026", 2026: "2027–2030"}
PERIOD_AV_PROTOKOLL_AR = {2014: "2015–2018", 2015: "2015–2018", 2022: "2023–2026", 2023: "2023–2026"}


def norm(s: str) -> str:
    s = unicodedata.normalize("NFKD", s or "")
    s = "".join(c for c in s if not unicodedata.combining(c))
    return re.sub(r"[^a-z0-9 ]+", " ", s.casefold()).strip()


def nyckel(namn: str) -> str:
    return re.sub(r"\s+", " ", norm(namn.replace("-", " ")))


def alder_ur(k: dict):
    if k.get("alder") is not None:
        return k["alder"]
    m = re.search(r"(\d{2})\s*år", k.get("uppgift") or "") or re.match(r"\s*(\d{2})\b", k.get("uppgift") or "")
    return int(m.group(1)) if m else None


def ord_ur(k: dict) -> set:
    """Ort- och yrkesord ur uppgiftsraden, utan åldern."""
    ut = set()
    for t in re.split(r"[,;/]| och ", k.get("uppgift") or ""):
        t = norm(t)
        if not t or re.fullmatch(r"\d+( ar)?", t):
            continue
        ut.add(re.sub(r"^(f d|fd|tidigare)\s+", "", t))
    return ut


def partiet(ab: str) -> str:
    """Folkpartiets gamla förkortning i protokollen är Liberalerna."""
    return "L" if ab == "FP" else ab


class FuzzyNamn:
    """Slår upp namn mot en lista med tolerans för stavningsskillnader
    ("Thorbjörnson"/"Thorbjörnsson"). `in` och `[]` följer nyckel-jämförelsen."""

    def __init__(self, namn):
        self.namn = {nyckel(n): n for n in namn}

    def hitta(self, n):
        k = nyckel(n)
        if k in self.namn:
            return self.namn[k]
        liknande = [v for kk, v in self.namn.items() if difflib.SequenceMatcher(None, k, kk).ratio() >= 0.93]
        return liknande[0] if len(liknande) == 1 else None

    def __contains__(self, n):
        return self.hitta(n) is not None

    def __getitem__(self, n):
        return self.hitta(n)
