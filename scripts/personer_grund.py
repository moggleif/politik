"""Personfilernas grund: perioderna, namnnyckeln och personregistret.

Del av scripts/bygg_personer.py, som beskriver hur personerna paras ihop.
"""

import re
import unicodedata
from dataclasses import dataclass, field

# Val -> (mandatperiod, protokoll med valbeslut ("organ/datum"), anledning).
# Fullmäktige (kf) väljer KS och nämnder; kommunstyrelsens första möte (ks)
# väljer arbetsutskottet (KSAU).
VAL = {
    2010: ("2011–2014", [], "Arkivet Kungsbacka kommun börjar 2013-08-13; kandidatlistor saknas hos data.val.se"),
    2014: ("2015–2018", ["kf/2014-12-09", "ks/2015-01-20"], None),
    2018: ("2019–2022", [], "Fullmäktiges decemberprotokoll 2018 ej funnet; kandidatlistor saknas hos data.val.se"),
    2022: ("2023–2026", ["kf/2022-12-06", "ks/2023-01-10"], None),
    2026: ("2027–2030", ["kf/2026-12-08"], None),
}



PARTI_PER_NAMN = {"Moderaterna": "M", "Moderata Samlingspartiet": "M", "Arbetarepartiet-Socialdemokraterna": "S",
                  "Centerpartiet": "C", "Liberalerna (tidigare Folkpartiet)": "L", "Folkpartiet liberalerna": "L",
                  "Kristdemokraterna": "KD", "Miljöpartiet de gröna": "MP", "Sverigedemokraterna": "SD",
                  "Vänsterpartiet": "V", "Kungsbackaborna": "KB"}



def filnamn(partinamn: str) -> str:
    s = unicodedata.normalize("NFKD", partinamn.casefold().split(" (")[0])
    s = "".join(c for c in s if not unicodedata.combining(c))
    return re.sub(r"[^a-z0-9]+", "-", s).strip("-")


def nyckel(namn: str) -> str:
    """Jämförelsenyckel: utan versaler, accenter och skillnader i bindestreck
    och mellanrum. Jämförs bara inom ett parti."""
    s = unicodedata.normalize("NFKD", namn)
    s = "".join(c for c in s if not unicodedata.combining(c))
    return re.sub(r"[\s\-–]+", " ", s).strip().casefold()


def organisation(rubrik: str):
    """'Val av ledamöter … till nämnden för Teknik 2023-01-01–2026-12-31'
    -> 'Nämnden för Teknik'; '"Kommunstyrelsen 2015-…' -> 'Kommunstyrelsen'.
    Ett "för" före perioden hör inte till namnet ("till nämnden Kultur &
    Fritid för 2027-01-01–…", 2026)."""
    m = re.match(r"^Val av .*? till (.+?)(?:\s+för)?(?:\s+\d{4}-\d\d-\d\d.*)?$", rubrik)
    if not m and not rubrik.startswith("Val av"):
        m = re.match(r"^(.+?)\s+\d{4}-\d\d-\d\d", rubrik)
    if not m:
        return None
    namn = m.group(1).strip()
    return namn[:1].upper() + namn[1:]


@dataclass(frozen=True)
class Parti:
    """Partiets namn i kandidatfilen, kortnamnet i protokollen och äldre
    förkortningar (Liberalerna hette Folkpartiet, FP, före 2018/2019)."""

    namn: str
    kort: str
    alias: tuple = ()

    @property
    def korts(self) -> set:
        return {self.kort, *self.alias}


@dataclass
class Kallor:
    """Indata, en per källa. kandidater: {år: kandidatfil}, valbeslut:
    {organ/datum: valbeslut}, troman: registret, narvaro: närvarolistorna,
    bekraftade: platser ur matchningen, valda: {år: {(parti, listplats)}}."""

    kandidater: dict
    valbeslut: dict
    troman: dict
    narvaro: dict | None = None
    bekraftade: list = field(default_factory=list)
    valda: dict | None = None


class Personer:
    """Personregistret för ett parti, med nyckeln som jämförelse."""

    def __init__(self, parti: Parti):
        self.parti = parti
        self.perso = {}
        self.tvetydiga = []
        self.ej_personer = []

    def finns(self, namn: str) -> dict:
        k = nyckel(namn)
        p = self.perso.setdefault(k, {"namn": namn, "namnvarianter": [],
                                      "kandidaturer": [], "uppdrag": []})
        if namn not in p["namnvarianter"]:
            p["namnvarianter"].append(namn)
        return p


def troman_index(troman: dict) -> dict:
    """nyckel -> {id, parti} för alla personer med uppdragsrader i registret."""
    ut = {}
    for o in troman["organisationer"]:
        for r in o["uppdrag"]:
            k = nyckel(f"{r['fornamn']} {r['efternamn']}")
            ut.setdefault(k, {"id": r["person_id"], "parti": set()})
            if r["parti"]:
                ut[k]["parti"].add(r["parti"])
    return ut
