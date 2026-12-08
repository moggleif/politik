"""Läser en valförteckning – listan över vilka som väljs till styrelse, nämnder
och utskott – ur sidornas text, rad för rad.

Region Hallands valförteckningar är skrivna som block, ett per organ:

    Driftnämnden närsjukvård
    Antal ledamöter: 9 + 5
    Mandatperiod: 2023-01-01 – 2026-12-31
    Ordförande M Axel Storckenfeldt
    1:e vice ordförande C Peter Lundin
    Ledamöter S Irene Gustavsson
    SD Mats Gustafsson
    Ersättare C Angeline Eriksson
    …

En rad med parti och namn utan rollord hör till rollen ovanför. Ett block
kan fortsätta på nästa sida; sidhuvud ("6 (22)") och sidfot ("Page 23 of
53", "Sida 8 av 15") hoppas över, liksom förklaringar inom parentes.
Organnamnet är raden före "Antal", eller två rader när den andra börjar
med liten bokstav ("… gemensam" / "med länets kommuner").

Här finns bara tolkningen av texten. Vilka organ som tas med, och hur
många ledamöter och ersättare som ska finnas, avgör den som anropar.
"""

import re

PARTIER = "M|S|C|L|KD|V|SD|MP"
ROLLER = {
    "ordförande": "ordförande", "ordförade": "ordförande",   # "Ordförade" är källans stavfel
    "vice ordförande": "vice ordförande", "1:e vice ordförande": "1:e vice ordförande",
    "2:e vice ordförande": "2:e vice ordförande", "ledamöter": "ledamot", "ledamot": "ledamot",
    "ersättare": "ersättare",
}
RAD = re.compile(r"^(?:(?P<roll>" + "|".join(sorted(ROLLER, key=len, reverse=True)) + r"):?\s+)?"
                 r"(?P<parti>" + PARTIER + r")\s+(?P<namn>[A-ZÅÄÖÉ][^\d:]+)$", re.I)
ANTAL = re.compile(r"^Antal (?:ledamöter|revisorer):?\s*(\d+)\s*(?:\+\s*(\d+))?")
SIDRAD = re.compile(r"^(\d+ \(\d+\)|Page \d+ of \d+|Sida \d+ av \d+)$")


def tolka_rad(rad: str):
    """{roll, parti, namn} för en rad med parti och namn (roll None utan rollord), annars None.
    Det som står efter ett kommatecken ("Sawsan Salih, Halmstad") är inte en del av namnet
    och sparas som `tillagg`."""
    m = RAD.match(rad.strip())
    if not m:
        return None
    roll = ROLLER[m["roll"].lower()] if m["roll"] else None
    namn, _, tillagg = m["namn"].partition(",")
    post = {"roll": roll, "parti": m["parti"].upper(), "namn": namn.strip()}
    return {**post, "tillagg": tillagg.strip()} if tillagg else post


def rena_rader(text: str) -> list:
    """Sidornas rader utan sidhuvud, sidfot och förklaringar inom parentes."""
    ut, i_parentes = [], False
    for rad in (r.strip() for r in text.splitlines()):
        if rad.startswith("("):
            i_parentes = True
        if not rad or SIDRAD.match(rad) or i_parentes:
            i_parentes = i_parentes and ")" not in rad
            continue
        ut.append(rad)
    return ut


def organnamn(foregaende: list) -> str:
    if len(foregaende) > 1 and foregaende[-1][:1].islower():
        return foregaende[-2] + " " + foregaende[-1]
    return foregaende[-1] if foregaende else ""


def lagg_till(block: dict, post: dict) -> None:
    roll = post["roll"] or (block["poster"][-1]["roll"] if block["poster"] else None)
    if roll is None:
        block["ej_tolkade"].append(post["namn"])
        return
    block["poster"].append({**post, "roll": roll})


def block_ur(rader: list) -> list:
    """[{organ, antal: [ledamöter, ersättare], poster: [{roll, parti, namn}], ej_tolkade}] i dokumentets ordning."""
    block, ovriga = [], []
    for rad in rader:
        antal, post = ANTAL.match(rad), tolka_rad(rad)
        if antal:
            block.append({"organ": organnamn(ovriga), "antal": [int(antal[1]), int(antal[2] or 0)],
                          "poster": [], "ej_tolkade": []})
        elif post and block:
            lagg_till(block[-1], post)
            ovriga = []
        elif not rad.startswith("Mandatperiod"):
            ovriga.append(rad)
    return block


def raknade(block: dict) -> list:
    """[ledamöter, ersättare] som de står i blocket; ordförande och vice räknas som ledamöter."""
    ers = sum(1 for p in block["poster"] if p["roll"] == "ersättare")
    return [len(block["poster"]) - ers, ers]
