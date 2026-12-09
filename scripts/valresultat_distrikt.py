"""Valresultatens rader: ett distrikt i det senaste valet, år för år.

Del av scripts/build_valresultat.py, som beskriver filerna som byggs.
"""

from dataclasses import dataclass

from val import slug
from valresultat_troskel import SUMMOR


@dataclass
class Indelning:
    """Ett vals distrikt per år och källorna om hur de ritats om.

    distrikt_per_ar: {år: {kod: distriktet}}; jamforbarhet och harkomst
    som i data/valdistrikt/."""

    ar: list
    distrikt_per_ar: dict
    jamforbarhet: dict
    harkomst: dict

    @property
    def senaste(self) -> int:
        return self.ar[-1]

    @property
    def overgangar(self) -> list:
        return [f"{a}-{b}" for a, b in zip(self.ar, self.ar[1:])]


def distrikt_i_senaste_valet(ind: Indelning) -> list:
    """Raderna är valdistrikten i det senaste valet, i namnordning.

    Distrikt som lagts ned på vägen redovisas för sig (se nedlagda) i
    stället för att skräpa ned kryssrutorna; deras röster finns kvar i
    kommunens totalsiffror."""
    senaste = ind.distrikt_per_ar[ind.senaste]
    aktuella = [k for k, d in senaste.items() if not d["uppsamling"]]
    return sorted(aktuella, key=lambda k: senaste[k]["namn"])


def jamforbart(ind: Indelning, kod: str, overgang: str) -> bool:
    """Valmyndighetens bedömning för övergången, uppslagen på det senare
    årets kod. Saknas distriktet något av åren finns ingen övergång att
    bedöma."""
    tidigare, senare = overgang.split("-")
    if kod not in ind.distrikt_per_ar[int(tidigare)]:
        return False
    if kod not in ind.distrikt_per_ar[int(senare)]:
        return False
    post = (ind.jamforbarhet.get("overgangar", {}).get(overgang, {})).get(kod)
    return bool(post and post["jamforbart"])


def rostserier(d: dict, ar: list) -> dict:
    """Röster per parti och år; `null` de år distriktet inte fanns."""
    partier = sorted({p for v in d.values() if v for p in v["roster"]})
    return {p: {str(a): (d[a]["roster"].get(p, 0) if d[a] else None) for a in ar}
            for p in partier}


def distriktsrad(ind: Indelning, kod: str) -> dict:
    d = {a: ind.distrikt_per_ar[a].get(kod) for a in ind.ar}
    namn = d[ind.senaste]["namn"]
    rad = {
        "slug": slug(namn),
        "namn": namn,
        "kod": {str(a): kod for a in ind.ar if d[a]},
        "jamforbart": {o: jamforbart(ind, kod, o) for o in ind.overgangar},
        "roster": rostserier(d, ind.ar),
    }
    for falt in SUMMOR:
        rad[falt] = {str(a): (d[a][falt] if d[a] else None) for a in ind.ar}
    tidigare_namn = {str(a): d[a]["namn"] for a in ind.ar
                     if d[a] and d[a]["namn"] != namn}
    if tidigare_namn:
        rad["tidigareNamn"] = tidigare_namn
    return rad


def lagt_ned_efter(ind: Indelning, a: int, kod: str) -> bool:
    """Distriktet fanns år a men inte i något senare val."""
    return not any(kod in ind.distrikt_per_ar[b] for b in ind.ar if b > a)


def nedlagda(ind: Indelning, aktuella: list) -> list:
    ut = [{"kod": kod, "namn": d["namn"], "sistaVal": a}
          for a in ind.ar[:-1] for kod, d in ind.distrikt_per_ar[a].items()
          if not d["uppsamling"] and kod not in aktuella
          and lagt_ned_efter(ind, a, kod)]
    return sorted(ut, key=lambda d: d["namn"])
