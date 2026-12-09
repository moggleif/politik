"""Ett val i ett område i build_fortidsroster.py: dagserien, lokalerna och
de röstberättigade, ur ett års uttag av Valmyndighetens fil."""

from datetime import date, datetime
from typing import NamedTuple

from hamta_fortidsroster import VAL

# Län och rike har tusentals lokaler; sidan visar de största
LOKALER_VISADE = 30

VECKODAG = ["mån", "tis", "ons", "tor", "fre", "lör", "sön"]
RB_FALT = ("kvalifikationsdag", "kalla", "kallaUrl", "sidaUrl", "hamtad")


class Uttag(NamedTuple):
    """Ett års fil för ett område: datumkolumnerna, områdets rader, när
    filen hämtades och de röstberättigade det året (eller None)."""
    ar: int
    datum: list
    rader: list
    hamtad: str
    rb: dict | None


def har_intraffat(dag: date, idag: date, antal: int) -> bool:
    """Dagar före hämtningsdagen tas med, hämtningsdagen själv bara om
    den har röster."""
    return dag < idag or (dag == idag and antal != 0)


def dagserie(uttag: Uttag) -> list:
    """Dagarna i ordning, med bara de dagar som inträffat."""
    valdag = date.fromisoformat(VAL[uttag.ar]["valdag"])
    idag = datetime.fromisoformat(uttag.hamtad).date()
    ut, ack = [], 0
    for d in uttag.datum:
        dag = date.fromisoformat(d)
        antal = sum(r["perDag"].get(d, 0) for r in uttag.rader)
        if not har_intraffat(dag, idag, antal):
            break
        ack += antal
        ut.append({"datum": d, "veckodag": VECKODAG[dag.weekday()],
                   "kvar": (valdag - dag).days, "antal": antal, "ack": ack})
    return ut


def lokalpost(r: dict, med: list) -> dict:
    varden = [r["perDag"].get(d, 0) for d in med]
    return {
        "namn": r["LOKAL"],
        "kommun": r["KOMMUN"],
        "lokalId": r["LOKALID"],
        "total": sum(varden),
        "dagarMedRoster": sum(1 for v in varden if v > 0),
        "storstaDag": (max(varden) if varden else 0),
    }


def lokallista(rader: list, dagar: list, tak) -> tuple:
    """Lokalerna sorterade efter mottagna röster under de dagar som
    inträffat. Lokaler helt utan röster tas med, så att listan visar
    vilka som ännu inte öppnat (särskilda röstmottagningsställen som
    vård- och omsorgsboenden har ofta en enda dag). Med `tak` kapas
    listan till de största."""
    med = [d["datum"] for d in dagar]
    ut = sorted((lokalpost(r, med) for r in rader),
                key=lambda l: (-l["total"], l["namn"], l["lokalId"]))
    summa = sum(l["total"] for l in ut)
    for l in ut:
        l["andel"] = round(100.0 * l["total"] / summa, 1) if summa else None
    return ut[:tak] if tak is not None else ut, len(ut)


def rostberattigade(rb, kod: str):
    if not rb or kod not in rb.get("omraden", {}):
        return None
    ut = dict(rb["omraden"][kod])
    ut.update({k: rb.get(k) for k in RB_FALT})
    return ut


def bygg_val(omrade: dict, uttag: Uttag) -> dict:
    v = VAL[uttag.ar]
    dagar = dagserie(uttag)
    tak = None if omrade["typ"] == "kommun" else LOKALER_VISADE
    lokaler, antal_lokaler = lokallista(uttag.rader, dagar, tak)
    return {
        "ar": uttag.ar,
        "valdag": v["valdag"],
        "forstaDag": uttag.datum[0],
        "antalDagar": len(uttag.datum),
        "omrade": omrade["namn"],
        "typ": omrade["typ"],
        "kalla": v["kalla"],
        "kallaUrl": v["url"],
        "sidaUrl": v["sidaUrl"],
        "preliminarTom": v["preliminarTom"],
        "hamtad": uttag.hamtad,
        "klart": len(dagar) == len(uttag.datum),
        "dagar": dagar,
        "total": dagar[-1]["ack"] if dagar else 0,
        "rostberattigade": rostberattigade(uttag.rb, omrade["kod"]),
        "lokaler": lokaler,
        "antalLokaler": antal_lokaler,
        "lokalerKapad": len(lokaler) < antal_lokaler,
    }
