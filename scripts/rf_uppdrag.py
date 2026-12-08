"""Lägger Region Hallands valbeslut på platserna på valsedlarna (för
build_efter_regionvalet.py): regionstyrelsen och arbetsutskottet som
"ledamot" eller "ersättare", och ordförande och vice ordförande i varje
organ i beslutet. Ordförande och vice räknas som ledamöter i sitt organ.
"""

VICE = {"1:e vice ordförande": "1:e", "2:e vice ordförande": "2:e", "vice ordförande": ""}


def niva(nu, roll: str) -> str:
    return "ledamot" if nu == "ledamot" or roll != "ersättare" else "ersättare"


def satt_en(rad: dict, post: dict) -> None:
    organ, roll = post["kortnamn"], post["roll"]
    if post["slag"] in ("styrelse", "au"):
        rad[post["slag"]] = niva(rad[post["slag"]], roll)
    if roll == "ordförande":
        rad["ordforande"].append({"organ": organ})
    elif roll in VICE:
        rad["vice"].append({"organ": organ, "ordning": VICE[roll]})


def visas(organ: dict, post: dict) -> bool:
    """Sidan visar styrelsen och arbetsutskottet helt, övriga organ bara ordförande och vice."""
    return organ["slag"] in ("styrelse", "au") or post["roll"] not in ("ledamot", "ersättare")


def satt_uppdrag(uppdrag: dict, kod: str, alla: list, index: dict, koppla_alla) -> list:
    """Kopplar partiets poster i besluten till platserna; svarar med de okopplade."""
    poster = [{**p, "kortnamn": o["kortnamn"], "slag": o["slag"], "som": f"{o['kortnamn']}, {p['roll']}"}
              for b in uppdrag["beslut"] for o in b["valda_organ"] for p in o["poster"]
              if p["parti"] == kod and visas(o, p)]
    return koppla_alla(poster, alla, index, satt_en)
