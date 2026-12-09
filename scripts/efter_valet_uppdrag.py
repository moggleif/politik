"""De valdas uppdrag efter valet: kommunstyrelsen, ordförandeposterna och
vice ordförandeposterna.

Hör till build_efter_valet.py, vars docstring beskriver källorna.
"""

KS, KSAU = "Kommunstyrelsen", "Kommunstyrelsens arbetsutskott"
ORDNING = {"1:e vice ordförande": "1:e", "2:e vice ordförande": "2:e", "vice ordförande": ""}
INGA_UPPDRAG = {"ks": None, "ksau": None, "ordforande": [], "vice": []}


def kortnamn_organ(organ: str) -> str:
    """'Nämnden för Teknik' -> 'Teknik'; övriga namn som de står."""
    for prefix in ("Nämnden för ", "nämnden för "):
        if organ.startswith(prefix):
            return organ[len(prefix):]
    return organ


def niva(uppdrag: list, organ: str):
    """Ledamot om något uppdrag i organet inte är som ersättare; None utan uppdrag."""
    roller = [u["roll"] for u in uppdrag if u["organ"] == organ]
    if not roller:
        return None
    return "ledamot" if any(r != "ersättare" for r in roller) else "ersättare"


def senare(u: dict) -> bool:
    return u["kalla"].get("fran_forsta_motet") is False


def ordforande(uppdrag: list) -> list:
    return [{"organ": kortnamn_organ(u["organ"]), "senare": senare(u)}
            for u in uppdrag if u["roll"] == "ordförande"]


def vice(uppdrag: list) -> list:
    return [{"organ": kortnamn_organ(u["organ"]), "ordning": ORDNING[u["roll"]],
             "senare": senare(u)}
            for u in uppdrag if u["roll"] in ORDNING]


def uppdrag_rad(uppdrag: list) -> dict:
    """Personens uppdrag som en rad: nivån i KS och KSAU och posterna.

    Samma organ två gånger (ordförande tidigt och senare) ger en rad per organ.
    """
    return {"ks": niva(uppdrag, KS), "ksau": niva(uppdrag, KSAU),
            "ordforande": unika(ordforande(uppdrag)), "vice": unika(vice(uppdrag))}


def sla_ihop(g: dict, r: dict) -> None:
    if not g.get("ordning") and r.get("ordning"):
        g["ordning"] = r["ordning"]
    g["senare"] = g["senare"] and r["senare"]   # syntes vid första mötet i någon av raderna


def unika(rader: list) -> list:
    """En rad per organ. Står samma organ både med ordning ("1:e") och utan – närvarolistor
    skriver titeln olika vid olika möten – slås raderna ihop: ordningen behålls, och `senare`
    är sant bara om ingen av raderna kommer från organets första möte."""
    per = {}
    for r in rader:
        if r["organ"] in per:
            sla_ihop(per[r["organ"]], r)
        else:
            per[r["organ"]] = dict(r)
    return list(per.values())


def uppdrag_for(uppdrag_per_plats: dict, nyckel) -> dict:
    """Platsens uppdrag, eller inga när platsen saknas i uppdragsfilen."""
    p = uppdrag_per_plats.get(nyckel)
    return uppdrag_rad(p["uppdrag"]) if p else dict(INGA_UPPDRAG, ordforande=[], vice=[])
