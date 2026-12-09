"""Utbudsbeslutens rader samlade till en serie per program.

Hör till build_platser.py, vars docstring säger varför platserna
summeras över skolorna och paras med hur många som började.
"""

from platser_namn import dela_utbildning
from program import SKOLOR, typ_av

KORT = {s["namn"]: s["kort"] for s in SKOLOR}
SKOLORDNING = [s["namn"] for s in SKOLOR]


def skolnamn(skolor) -> str:
    """Skolornas kortnamn i den fasta skolordningen, ihopskrivna med +."""
    return " + ".join(KORT[s] for s in sorted(skolor, key=SKOLORDNING.index))


def ny_serie(namn):
    return {"namn": namn, "typ": typ_av(namn), "varden": {}, "inriktningar": {}}


def ny_post():
    return {"platser": 0, "varavIMV": None, "elever": None, "skolor": set()}


def lagg_till_rad(serie, ar, rad, inriktning):
    """Lägger en beslutsrad till seriens år: platser och skola summeras."""
    post = serie["varden"].setdefault(ar, ny_post())
    post["platser"] += rad["platser"]
    post["skolor"].add(rad["skola"])
    for falt, kalla in (("varavIMV", "varavPrograminriktatVal"),
                        ("elever", "elever")):
        if rad[kalla] is not None:
            post[falt] = (post[falt] or 0) + rad[kalla]
    if inriktning:
        per = serie["inriktningar"].setdefault(inriktning, {})
        per[ar] = per.get(ar, 0) + rad["platser"]


def samla_serier(argangar):
    """(program, år) -> platser summerade över skolor och inriktningar.

    Ger (serier, okanda): serierna i den ordning programmen först dök upp,
    och de skrivningar som inte gick att föra till ett känt program.
    """
    serier, okanda = {}, set()
    for argang in argangar:
        ar = str(argang["antagningsar"])
        for rad in argang["utbildningar"]:
            namn, inriktning, okant = dela_utbildning(rad["utbildning"])
            if okant:
                okanda.add(rad["utbildning"])
            serie = serier.setdefault(namn, ny_serie(namn))
            lagg_till_rad(serie, ar, rad, inriktning)
    return serier, okanda


def arsvarde(post, borjade):
    """Ett års värden för programmet, med nybörjarna bredvid platserna.

    `borjade` är hur många som gick första året på programmet det läsåret.
    Null när Skolverket inte publicerat läsåret än – aldrig noll, som vore
    påståendet att ingen började. `skillnad` är avståndet mellan beslutet
    och utfallet: hur många fler (+) eller färre (−) som gick första året
    än det fanns platser. Null när elevtalet saknas – aldrig noll, som vore
    påståendet att beslutet träffade precis.
    """
    return {
        "platser": post["platser"],
        "varavIMV": post["varavIMV"],
        "elever": post["elever"],
        "borjade": borjade,
        "skillnad": None if borjade is None else borjade - post["platser"],
        "skola": skolnamn(post["skolor"]),
        "antalSkolor": len(post["skolor"]),
    }


def programserie(serie, elever):
    """Seriens utdata. `elever` är programmets nybörjartal per år.

    Hemvisten är skolan – eller skolorna – som har programmet senast.
    `borjade` är hela nybörjarserien, även de år som ligger före första
    utbudsbeslutet; tom när programmet aldrig funnits på en kommunal skola
    i Skolverkets redovisning.
    """
    varden = serie["varden"]
    return satt_statistik({
        "namn": serie["namn"],
        "typ": serie["typ"],
        "hem": skolnamn(varden[max(varden, key=int)]["skolor"]),
        "skolor": [KORT[s] for s in sorted(
            {s for p in varden.values() for s in p["skolor"]},
            key=SKOLORDNING.index)],
        "varden": {ar: arsvarde(post, elever.get(ar))
                   for ar, post in sorted(varden.items())},
        "borjade": dict(sorted(elever.items())),
        "inriktningar": [
            {"namn": namn, "varden": dict(sorted(ar_v.items()))}
            for namn, ar_v in sorted(serie["inriktningar"].items())
        ],
    })


def satt_statistik(serie):
    ar = sorted(serie["varden"], key=int)
    serie["forstaAr"] = int(ar[0])
    serie["sistaAr"] = int(ar[-1])
    serie["forsta"] = serie["varden"][ar[0]]["platser"]
    serie["sista"] = serie["varden"][ar[-1]]["platser"]
    serie["forandring"] = serie["sista"] - serie["forsta"]
    serie["antalAr"] = len(ar)
    return serie


def programserier(argangar, elev_per_program):
    """Alla programserier, de kända programmen först och i namnordning."""
    serier, okanda = samla_serier(argangar)
    program = [programserie(s, elev_per_program.get(s["namn"], {}))
               for s in serier.values()]
    program.sort(key=lambda p: (p["typ"] == "okant", p["namn"]))
    return program, okanda
