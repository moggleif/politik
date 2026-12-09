"""Områdena i build_fortidsroster.py: riket, länen och kommunerna ur
Valmyndighetens filer, med adressen ?omrade=<slug> till sidans väljare."""

from collections import Counter

# Adressnyckeln bildas på ett enda ställe, delat med valresultatskripten.
from val import slug

RIKET = "00"


def lokalrader(rader: list) -> list:
    """Bara riktiga lokaler: SUMMA-raden för riket saknar LOKALID."""
    return [r for r in rader if r["LOKALID"]]


def namn_ur_filerna(csvs: dict) -> tuple:
    """Kommunerna ({kod: (namn, länskod)}), länens fulla namn där en fil
    skriver dem och länens namn så som den senaste filen skriver dem."""
    kommuner, lan, lan_kort = {}, {}, {}
    for ar in sorted(csvs):
        for r in lokalrader(csvs[ar][1]):
            kommuner[r["LÄNSKOD"] + r["KOMMUNKOD"]] = (r["KOMMUN"], r["LÄNSKOD"])
            if r["LÄN"].endswith(" län"):
                lan[r["LÄNSKOD"]] = r["LÄN"]
            lan_kort[r["LÄNSKOD"]] = r["LÄN"]
    return kommuner, lan, lan_kort


def omradesregister(csvs: dict) -> dict:
    """{kod: {kod, namn, typ, lan, slug}} ur alla årens filer. Kommunnamnen
    tas ur det senaste år kommunen förekommer. Länen får det fullständiga
    namnet ("Hallands län") ur den senaste fil som skriver så – 2026 års
    fil skriver bara "Halland", vilket krockar med kommuner som
    Stockholm, Uppsala och Kalmar."""
    kommuner, lan, lan_kort = namn_ur_filerna(csvs)
    ut = {RIKET: {"kod": RIKET, "namn": "Hela riket", "typ": "riket", "lan": None}}
    for kod, namn in lan_kort.items():
        ut[kod] = {"kod": kod, "namn": lan.get(kod, namn + " län"), "typ": "lan", "lan": None}
    for kod, (namn, lanskod) in kommuner.items():
        ut[kod] = {"kod": kod, "namn": namn, "typ": "kommun", "lan": lanskod}
    satt_slugs(ut)
    return ut


def dubbletter(register: dict) -> set:
    antal = Counter(o["slug"] for o in register.values())
    return {s for s, n in antal.items() if n > 1}


def satt_slugs(register: dict) -> None:
    """Adressen ?omrade=<slug>. Håbo och Habo blir båda "habo"; en
    kommun vars slug krockar får länets namn efter sig."""
    for o in register.values():
        o["slug"] = slug(o["namn"])
    krockar = dubbletter(register)
    for o in register.values():
        if o["slug"] in krockar and o["typ"] == "kommun":
            o["slug"] = slug(o["namn"] + " " + register[o["lan"]]["namn"])
    kvar = dubbletter(register)
    if kvar:
        raise SystemExit(f"Två områden får samma adress: {sorted(kvar)}")


def rader_for(omrade: dict, rader: list) -> list:
    if omrade["typ"] == "riket":
        return lokalrader(rader)
    if omrade["typ"] == "lan":
        return [r for r in lokalrader(rader) if r["LÄNSKOD"] == omrade["kod"]]
    return [r for r in lokalrader(rader)
            if r["LÄNSKOD"] + r["KOMMUNKOD"] == omrade["kod"]]
