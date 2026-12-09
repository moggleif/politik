"""Enkätradernas värden samlade per serie och år, och skolornas uppgifter.

Hör till build_enkater.py, vars docstring säger vad en serie är.
"""

from collections import defaultdict
from typing import NamedTuple

from enkater_grupper import GRUPP_AV, KALLKOD, OVRIGT, UTESLUTNA

ENTITET_PER_NIVA = {"kommun": "kungsbacka", "riket": "riket", "region": "gr"}


class Nyckel(NamedTuple):
    """En serie och ett år: det värdena samlas under."""

    kalla: str
    grupp: str
    entitet: str
    omrade: str
    serie: str
    ar: int


def omgang(r):
    return (r["källa"], r["år"], r["respondentgrupp"], r["årskurs"], r["omgång"])


def kommunens_omgangar(rader):
    """Omgångarna där kommunen deltog.

    Rikets rad hör till samma omgång som kommunens. Två omgångar samma år
    (HT och VT 2015) skulle annars ge två riksvärden för ett år, och år
    då kommunen inte deltog skulle få en riksserie utan kommun bredvid.
    """
    return {omgang(r) for r in rader if r["nivå"] == "kommun"}


def tas_med(r, omgangar) -> bool:
    if r["nivå"] == "riket" and omgang(r) not in omgangar:
        return False
    return not ((r["källa"], int(r["år"]), r["årskurs"]) in UTESLUTNA
                and r["nivå"] in ("kommun", "region"))


def gruppen(r) -> str:
    grupp = GRUPP_AV.get((r["respondentgrupp"], r["årskurs"]))
    if grupp is None:
        raise SystemExit(f"okänd grupp: {r['respondentgrupp']} / {r['årskurs']}")
    return grupp


def entiteten(r, skolnamn) -> str:
    if r["nivå"] != "skola":
        return ENTITET_PER_NIVA[r["nivå"]]
    if r["skola_id"] not in skolnamn:
        raise SystemExit(f"skola {r['skola_id']} saknas i program.ENKATSKOLOR")
    return r["skola_id"]


def tal(s):
    return None if s == "" else float(s)


def post(r):
    """Radens (värde, antal svar, frågesats, skala, enhetskod, omgång)."""
    v = tal(r["index_0_10"])
    if v is not None and not 0 <= v <= 10:
        raise SystemExit(f"index utanför 0–10: {r}")
    n = None if r["antal_svar"] == "" else int(r["antal_svar"])
    return (v, n, r["frågesats"], r["skala_original"], r["skolenhetskod"], r["omgång"])


def ny_skola():
    return {"namn": defaultdict(set), "grupper": set(), "huvudman": set(), "enheter": {}}


def notera_skola(sd, r, grupp, ar):
    """Skolans namn vid tillfället, grupper, huvudman och enheternas år."""
    sd["namn"][r["skolnamn_vid_tillfället"]].add(ar)
    sd["grupper"].add(grupp)
    sd["huvudman"].add("Kommunal" if r["huvudman"] == "Kungsbacka kommun" else "Fristående")
    e = sd["enheter"].setdefault(r["skolenhetskod"], [ar, ar])
    e[0], e[1] = min(e[0], ar), max(e[1], ar)


class Insamling:
    """Värdena per Nyckel, skolornas uppgifter och källfilerna som användes."""

    def __init__(self, skolnamn):
        self.skolnamn = skolnamn
        self.poster = defaultdict(list)
        self.skoldata = defaultdict(ny_skola)
        self.anvanda_filer = set()

    def lagg_till(self, r):
        ar, grupp = int(r["år"]), gruppen(r)
        entitet = entiteten(r, self.skolnamn)
        omrade = r["frågeområde_harmoniserat"] or OVRIGT
        nyckel = Nyckel(KALLKOD[r["källa"]], grupp, entitet, omrade, r["serie"], ar)
        self.poster[nyckel].append(post(r))
        self.anvanda_filer.add(r["källfil"])
        if r["nivå"] == "skola":
            notera_skola(self.skoldata[entitet], r, grupp, ar)


def samla(rader, skolnamn) -> Insamling:
    insamling = Insamling(skolnamn)
    omgangar = kommunens_omgangar(rader)
    for r in rader:
        if tas_med(r, omgangar):
            insamling.lagg_till(r)
    return insamling
