"""Kommunens snitt per huvudmannatyp och kontrollen mot enheterna.

Hör till build_grundskolor.py.
"""

import math

from grundskolor_matt import MATT, sla_ihop

MERIT_TOLERANS = 0.2  # avrundning: enheternas tal har en decimal vardera

# (huvudmannatyp i Skolverkets rapport, id, namn)
SNITT = [
    ("Samtliga", "kommun-alla", "Kungsbacka, alla skolor"),
    ("Kommunal", "kommun-kommunala", "Kungsbacka, kommunala skolor"),
    ("Enskild", "kommun-fristaende", "Kungsbacka, fristående skolor"),
]


def enheter_av_typ(arsfil: dict, typ: str) -> list:
    return [e for e in arsfil["enheter"] if typ == "Samtliga" or e["huvudman"] == typ]


def kontrollera_antal(arsfil: dict, namn: str, antal: list, snitt: dict) -> None:
    if None in antal or sum(antal) != snitt["antal"]:
        raise SystemExit(f"{arsfil['ar']} {namn}: enheternas elevantal "
                         f"({sum(a or 0 for a in antal)}) går inte ihop med "
                         f"kommunens ({snitt['antal']}) – saknas en enhet?")


def kontrollera_merit(arsfil: dict, namn: str, enheter: list, snitt: dict) -> None:
    vagt = math.fsum(e["antal"] * e["meritvarde"] for e in enheter) / sum(
        e["antal"] for e in enheter)
    if abs(vagt - snitt["meritvarde"]) > MERIT_TOLERANS:
        raise SystemExit(f"{arsfil['ar']} {namn}: elevviktat meritvärde över "
                         f"enheterna ({vagt:.2f}) avviker från kommunens "
                         f"({snitt['meritvarde']})")


def kontrollera_snitt(arsfil: dict) -> None:
    """Enheterna ska gå ihop med Skolverkets kommunrad, per huvudmannatyp.

    Finns ingen enhet av en typ finns inget att väga.
    """
    for typ, _, namn in SNITT:
        enheter = enheter_av_typ(arsfil, typ)
        snitt = arsfil["snitt"][typ]
        kontrollera_antal(arsfil, namn, [e["antal"] for e in enheter], snitt)
        if enheter:
            kontrollera_merit(arsfil, namn, enheter, snitt)


def bygg_snitt(arsfiler: list) -> list:
    ut = []
    for typ, id_, namn in SNITT:
        varden = {}
        for d in arsfiler:
            post = d["snitt"][typ]
            varden[str(d["ar"])] = {"antal": post["antal"], **{
                m: sla_ihop([post], falt, vikt) for m, falt, vikt in MATT}}
        ut.append({"id": id_, "namn": namn, "huvudman": typ, "varden": varden})
    return ut
