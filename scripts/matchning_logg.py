"""Loggens ordning i matchningen: fullmäktiges närvarologg listar
ledamöterna parti för parti, och ordningen inom partiet ger namn åt
platser som annars blir utan. Regeln används bara om den stämmer för de
namn som redan är kända. Se scripts/bygg_matchning.py."""

from dataclasses import dataclass

from matchning_grund import FuzzyNamn
from matchning_las import samma_person

LOGGORDNING_KONTROLL = {}


@dataclass
class Loggfall:
    """Det loggplatsregeln behöver om ett år: de valda, loggen, villkoret
    att åldern stämmer, de kända åldrarna och platsernas ordning."""
    ar: int
    valda: list
    logg: list
    villkor: object
    alder_senare: dict
    nyckelfn: object = None


def partiordning(logg: list) -> list:
    """Partiernas ordning = ordningen de först nämns med parti i loggen."""
    ordning = []
    for r in logg:
        if r["parti"] != "-" and r["parti"] not in ordning:
            ordning.append(r["parti"])
    return ordning


def valda_i_ordning(fall: Loggfall, parti: str) -> list:
    return sorted((r for r in fall.valda if r["parti"] == parti), key=fall.nyckelfn)


def blockvisa_par(fall: Loggfall, antal: dict):
    """Loggen sorterad parti för parti: blockens storlekar är antalet valda
    per parti, och ledamöter utan parti ("-", 2013) ingår i blocket där de
    står. {parti: [(vald, namn)]}, eller None om något namn med uttryckligt
    parti ligger i fel block."""
    ordning = partiordning(fall.logg)
    if set(ordning) != set(antal) or sum(antal.values()) != len(fall.logg):
        return None
    par, i = {}, 0
    for parti in ordning:
        block = fall.logg[i:i + antal[parti]]
        i += antal[parti]
        if any(r["parti"] not in ("-", parti) for r in block):
            return None   # loggen är inte sorterad parti för parti
        par[parti] = list(zip(valda_i_ordning(fall, parti), [r["namn"] for r in block]))
    return par


def par_per_parti(fall: Loggfall, antal: dict):
    """Loggens namn parade med partiets valda i ordning: blockvis om det
    går, annars per parti. None om antalen inte stämmer."""
    par = blockvisa_par(fall, antal)
    if par is not None:
        return par
    par = {}
    for parti in sorted(antal):
        ln = [r["namn"] for r in fall.logg if r["parti"] == parti]
        if len(ln) != antal[parti]:
            return None
        par[parti] = list(zip(valda_i_ordning(fall, parti), ln))
    return par


def kontrollera(par: dict, namn: dict, kand) -> tuple:
    """(kända, stämmer): hur många av de kända namnen loggens ordning ger
    rätt. kand(post) säger vilka poster som räknas som kända."""
    kanda = stammer = 0
    for parti, lista in par.items():
        for r, n in lista:
            post = namn[(parti, r["listplats"])]
            if kand(post):
                kanda += 1
                stammer += FuzzyNamn([n]).hitta(post["namn_forslag"]) is not None
    return kanda, stammer


def satt_loggplats(post: dict, n: str, r: dict, fall: Loggfall) -> None:
    """Loggen visar vem som *satt* på platsen vid mötet, inte vem som
    valdes: har en ersättare tagit över stämmer namnets ålder i andra val
    inte med platsen, och namnet blir `ersättare på platsen`."""
    kand_alder = fall.alder_senare.get(samma_person()[1](post["parti"], n), [])
    if not fall.villkor(n, r):
        post.update({"namn_forslag": None, "sakerhet": None, "grund": "ersättare på platsen (ålder stämmer inte)",
                     "innehavare_logg": n})
    else:
        post.update({"namn_forslag": n, "sakerhet": "stark" if kand_alder else "möjlig",
                     "grund": "loggplats (senare logg)" + (" + ålder" if kand_alder else "")})
    post.pop("mojliga_namn", None)


def tillampa_loggplats(fall: Loggfall, ut: list) -> list:
    """Senare logg (inte första mötet): inom partiet ligger ledamöterna i
    listplatsordning, så den n:te i loggen sitter på partiets n:te valda
    listplats. Regeln används bara om den stämmer för minst 90 % av de
    kända namnen."""
    namn = {(r["parti"], r["listplats"]): r for r in ut}
    antal = {p: sum(1 for r in fall.valda if r["parti"] == p) for p in {r["parti"] for r in fall.valda}}
    par = par_per_parti(fall, antal)
    if par is None:
        return ut
    kanda, stammer = kontrollera(par, namn, lambda post: post["namn_forslag"])
    LOGGORDNING_KONTROLL[fall.ar] = {"kanda": kanda, "stammer": stammer, "regel": "senare logg, blockvis per parti"}
    if kanda == 0 or stammer / kanda < 0.9:
        return ut
    for parti, lista in par.items():
        for r, n in (p for p in lista if not namn[(parti, p[0]["listplats"])]["namn_forslag"]):
            satt_loggplats(namn[(parti, r["listplats"])], n, r, fall)
    return ut


KANDA_GRUNDER = ("spår + närvarologg", "bestämd av uppdragsgivaren")


def tillampa_loggordning(ar: int, ut: list, valda: list, logg: list) -> list:
    """Fullmäktiges första logg listar ledamöterna parti för parti: inom partiet
    valkrets för valkrets (västra före östra) och i Valmyndighetens mandatordning.
    Regeln används bara om den stämmer för *alla* platser vars namn redan är känt
    (verifierat 2014: 38 av 38) och om antalet i loggen är lika med antalet valda."""
    namn = {(r["parti"], r["listplats"]): r for r in ut}
    fall = Loggfall(ar, valda, logg, None, {}, lambda r: (r["valkrets"], r["mandat"]))
    antal = {p: sum(1 for r in valda if r["parti"] == p) for p in {r["parti"] for r in valda}}
    par = {}
    for parti in sorted(antal):
        ln = [r["namn"] for r in logg if r["parti"] == parti]
        if len(ln) != antal[parti]:
            return ut
        par[parti] = list(zip(valda_i_ordning(fall, parti), ln))
    kanda, stammer = kontrollera(par, namn, lambda post: post["namn_forslag"] and post["grund"] in KANDA_GRUNDER)
    LOGGORDNING_KONTROLL[ar] = {"kanda": kanda, "stammer": stammer}
    if kanda == 0 or stammer != kanda:
        return ut
    for parti, lista in par.items():
        for r, n in lista:
            post = namn[(parti, r["listplats"])]
            if not post["namn_forslag"]:
                post.update({"namn_forslag": n, "sakerhet": "stark", "grund": "loggordning (valkrets, mandat)"})
                post.pop("mojliga_namn", None)
    return ut
