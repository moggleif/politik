"""Ett partis rader efter ett val: kandidaterna, de valda och deras uppdrag.

Hör till build_efter_valet.py.
"""

from dataclasses import dataclass, field

from efter_valet_kandidat import PARTIER, ort_ur, sakerhetsord
from efter_valet_uppdrag import uppdrag_for, uppdrag_rad


@dataclass
class Valet:
    """Det som behövs för att skriva ett vals rader."""

    ar: int
    personer: dict
    valda: list
    ersattare: dict = field(default_factory=dict)       # (parti, plats) -> ordning
    uppdrag: dict = field(default_factory=dict)         # (parti, plats) -> person
    utan_plats: dict = field(default_factory=dict)      # parti -> [person]
    styrande: list = field(default_factory=list)

    def namn(self, kort, plats):
        namn, sak = self.personer.get((kort, self.ar, plats), (None, None))
        return namn, sakerhetsord(sak)

    def vald(self, kort, plats) -> bool:
        return any(r["parti"] == kort and r["listplats"] == plats for r in self.valda)

    def mandat(self, kort) -> int:
        return sum(1 for r in self.valda if r["parti"] == kort)


def kandidatrad(valet: Valet, kort: str, k: dict) -> dict:
    """En plats på listan. Från 2022 står namnen på Valmyndighetens lista."""
    plats = k["plats"]
    namn, sak = valet.namn(kort, plats)
    if valet.ar >= 2022:
        namn, sak = k["namn"], None
    return {"plats": plats, "namn": namn, "namnSakerhet": sak,
            "alder": k.get("alder"), "kon": k.get("kon"), "uppgift": k.get("uppgift"),
            "ort": ort_ur(k), "vald": valet.vald(kort, plats),
            "kfErsattare": valet.ersattare.get((kort, plats)),
            **uppdrag_for(valet.uppdrag, (kort, plats))}


def saknad_rad(valet: Valet, kort: str, v: dict) -> dict:
    """En vald plats som saknas på den hämtade listan, med ålder och kön ur mandatfilen."""
    namn, sak = valet.namn(kort, v["listplats"])
    return {"plats": v["listplats"], "namn": namn, "namnSakerhet": sak,
            "alder": v["alder"], "kon": v["kon"], "uppgift": None, "ort": None, "vald": True,
            "kfErsattare": None, "platsSaknasPaLista": True,
            **uppdrag_for(valet.uppdrag, (kort, v["listplats"]))}


def partirader(valet: Valet, kort: str, kandidater: list) -> list:
    """Listans platser i ordning, med valda platser som listan saknar.

    SD 2010 plats 3: Valmyndighetens XML-fil har bara två SD-platser.
    """
    rader = [kandidatrad(valet, kort, k) for k in kandidater]
    har = {r["plats"] for r in rader}
    rader += [saknad_rad(valet, kort, v) for v in valet.valda
              if v["parti"] == kort and v["listplats"] not in har]
    return sorted(rader, key=lambda r: r["plats"])


def partipost(valet: Valet, kort: str, kandidater: list) -> dict:
    post = {"kod": kort, "namn": PARTIER[kort], "mandat": valet.mandat(kort),
            "styrande": kort in valet.styrande, "rader": partirader(valet, kort, kandidater)}
    if kort in valet.utan_plats:
        post["utanPlats"] = [{"namn": q["namn"], **uppdrag_rad(q["uppdrag"])}
                             for q in valet.utan_plats[kort]]
    return post
