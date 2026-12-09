"""Steg 3 i matchningen: de 61 valda ett år, namngivna ur spåren och
kontrollerade mot fullmäktiges närvarologg för perioden. Se
scripts/bygg_matchning.py och valda_val nedan.

Regeln "hellre märka än gissa" går att läsa ur funktionerna: ett namn
föreslås bara när ett spår och loggen stämmer (fasta_platser), när
ålder och loggens namnlista utesluter alla andra platser (fordela), eller
när ett namn och en plats är unika för varandra (unikt_par). Annars får
platsen inget namn, bara de möjliga."""

from dataclasses import dataclass, field

from matchning_grund import PERIOD_AV_VAL, FuzzyNamn, nyckel
from matchning_las import las_bekraftade, las_logg, las_valda, samma_person
from matchning_logg import Loggfall, tillampa_loggordning, tillampa_loggplats


@dataclass
class Parti:
    """Ett partis valda ett år, och det som avgjorts om dem hittills."""
    parti: str
    exhaustiv: bool
    pos: list
    fasta: dict = field(default_factory=dict)
    rest_pos: list = field(default_factory=list)
    avvisade: dict = field(default_factory=dict)
    kvar: list = field(default_factory=list)
    kandidater: dict = field(default_factory=dict)
    tilldelat: dict = field(default_factory=dict)


def alder_senare(ar: int, kand: dict, kanon) -> dict:
    """Åldrar för namngivna personer ur andra val än det som löses:
    namnlistorna 2022/2026 och de platser som uppdragsgivaren bekräftat för
    övriga val. {kanon(parti, namn): [(år, ålder)]}."""
    ut = {}
    for sen in (2022, 2026):
        for k in (k for lista in kand.get(sen, {}).values() for k in lista):
            if k["alder"] is not None and k["namn"]:
                ut.setdefault(kanon(k["parti"], k["namn"]), []).append((sen, k["alder"]))
    for b in las_bekraftade():
        if b["val"] == ar or b["val"] not in kand:
            continue
        k = next((k for k in kand[b["val"]].get(b["parti"], []) if k["plats"] == b["plats"]), None)
        if k and k["alder"] is not None:
            ut.setdefault(kanon(b["parti"], b["namn"]), []).append((b["val"], k["alder"]))
    return ut


def aldersvillkor(ar: int, aldrar: dict, kanon):
    """Villkoret att namnets ålder i andra val stämmer med platsen, ±1 år.
    Förväntad ålder det här valåret = ålder det andra året + (detta år −
    andra året). Bara åldrar för samma namn i SAMMA parti räknas: samma
    namn i ett annat parti kan vara en annan person (se data/kopplingar.json)."""
    def villkor(namn, r):
        return all(abs((a + (ar - sen)) - r["alder"]) <= 1
                   for sen, a in aldrar.get(kanon(r["parti"], namn), []))
    return villkor


def namn_i_spar(spar_namn: list, ar: int) -> dict:
    """{(parti, plats): (namn, säkerhet)} för året, ur spår som inte avvisats."""
    return {(sp["parti"], pl["plats"]): (sp["namn"], pl["sakerhet"])
            for sp in spar_namn if not sp["avvisad_av_protokoll"]
            for pl in sp["platser"] if pl["val"] == ar}


def fasta_platser(lp: Parti, spar: dict, nycklar: FuzzyNamn) -> None:
    """Spårens namn: i loggen (eller, i en senare logg, inte avvisade) blir
    de fasta; ett spårnamn som saknas i en uttömmande logg avvisas."""
    for r in lp.pos:
        fn = spar.get((lp.parti, r["listplats"]))
        if fn and nyckel(fn[0]) in nycklar:
            lp.fasta[r["listplats"]] = (nycklar[nyckel(fn[0])], fn[1], "spår + närvarologg")
        elif fn and not lp.exhaustiv:
            lp.fasta[r["listplats"]] = (fn[0], fn[1], "spår, ej i loggen (kan ha lämnat)")
        else:
            if fn:
                lp.avvisade[r["listplats"]] = fn[0]   # finns inte bland de 61 valda: länken är fel
            lp.rest_pos.append(r)


def namn_med_en_plats(lp: Parti) -> bool:
    """Ett namn som bara kan sitta på en plats får den."""
    andrat = False
    for n, ps in list(lp.kandidater.items()):
        ps = [q for q in ps if q not in lp.tilldelat]
        lp.kandidater[n] = ps
        if len(ps) == 1 and n not in lp.tilldelat.values():
            lp.tilldelat[ps[0]] = n
            andrat = True
    return andrat


def mojliga_namn(lp: Parti, plats: int) -> list:
    return [n for n in lp.kvar if n not in lp.tilldelat.values() and plats in lp.kandidater[n]]


def plats_med_ett_namn(lp: Parti) -> bool:
    """En plats där bara ett namn kan sitta får det."""
    andrat = False
    for r in (r for r in lp.rest_pos if r["listplats"] not in lp.tilldelat):
        mojliga = mojliga_namn(lp, r["listplats"])
        if len(mojliga) == 1:
            lp.tilldelat[r["listplats"]] = mojliga[0]
            andrat = True
    return andrat


def fordela(lp: Parti) -> None:
    """I en uttömmande logg fördelas de namn som inte fått plats, tills
    inget mer går att avgöra."""
    andrat = lp.exhaustiv
    while andrat:
        forsta = namn_med_en_plats(lp)
        andra = plats_med_ett_namn(lp)
        andrat = forsta or andra


def unikt_par(lp: Parti, moj: list) -> bool:
    """I en senare logg: ett namn som bara passar en plats, på en plats
    där bara det namnet passar."""
    if lp.exhaustiv or len(moj) != 1:
        return False
    return sum(1 for q in lp.rest_pos if moj[0] in
               [n for n in lp.kvar if q["listplats"] in lp.kandidater[n]]) == 1


def forslaget(lp: Parti, pl: int) -> dict:
    moj = sorted(mojliga_namn(lp, pl))
    if pl in lp.fasta:
        return {"namn_forslag": lp.fasta[pl][0], "sakerhet": lp.fasta[pl][1], "grund": lp.fasta[pl][2]}
    if pl in lp.tilldelat:
        return {"namn_forslag": lp.tilldelat[pl], "sakerhet": "stark", "grund":
                "närvarologgens namn + ålder utesluter övriga platser"}
    if unikt_par(lp, moj):
        return {"namn_forslag": moj[0], "sakerhet": "möjlig", "grund": "unikt par namn–plats (ålder)"}
    return {"namn_forslag": None, "sakerhet": None, "grund": "flera möjliga namn", "mojliga_namn": moj}


def post_for(lp: Parti, r: dict) -> dict:
    pl = r["listplats"]
    post = {"parti": lp.parti, "listplats": pl, "alder": r["alder"], "kon": r["kon"], "mandat": r["mandat"],
            "personvald": r["personvald"]}
    post.update(forslaget(lp, pl))
    if pl in lp.avvisade:
        post["avvisat_forslag"] = lp.avvisade[pl]
    return post


def losa_parti(lp: Parti, logg: list, spar: dict, villkor) -> list:
    """Partiets valda med namnförslag. Ledamöter utan parti i loggen kan
    höra hit när partiets egna namn inte räcker."""
    namnlista = [r["namn"] for r in logg if r["parti"] == lp.parti]
    if len(namnlista) < len(lp.pos):
        namnlista += [r["namn"] for r in logg if r["parti"] == "-"]
    fasta_platser(lp, spar, FuzzyNamn(namnlista))
    placerade = {nyckel(v[0]) for v in lp.fasta.values()}
    lp.kvar = [n for n in namnlista if nyckel(n) not in placerade]
    lp.kandidater = {n: [r["listplats"] for r in lp.rest_pos if villkor(n, r)] for n in lp.kvar}
    fordela(lp)
    return [post_for(lp, r) for r in lp.pos]


def efter_loggens_ordning(fall: Loggfall, exhaustiv: bool, ut: list) -> list:
    """Loggens ordning ger namn åt platser som annars blir utan. Har
    Valmyndighetens fil mandatordning (2010) gäller (valkrets, mandat);
    annars listplats (2018)."""
    valda = fall.valda
    if exhaustiv and all(r.get("mandat") for r in valda):
        return tillampa_loggordning(fall.ar, ut, valda, fall.logg)
    if not exhaustiv and len({r.get("valkrets") for r in valda}) <= 2:
        fall.nyckelfn = ((lambda r: (r["valkrets"], r["mandat"])) if all(r.get("mandat") for r in valda)
                         else (lambda r: r["listplats"]))
        return tillampa_loggplats(fall, ut)
    return ut


def valda_val(ar: int, spar_namn: list, kand: dict) -> list:
    """De 61 valda ett år: namn ur spåren där de finns, kontrollerade mot
    fullmäktiges närvarologg för perioden (första loggen i arkivet).

    Är loggen från *första mötet efter valet* (2014) är den en uttömmande
    lista över de valda: ett spårnamn som inte finns där avvisas, och övriga
    namn fördelas på platserna med ålder som villkor. Är den senare (2010,
    2018) kan ledamöter ha ersatts, så ett spårnamn som saknas i loggen
    avvisas inte (märks bara `ej_i_loggen`), och fördelningen sker inte
    annat än när både namn och plats är unika för varandra (`möjlig`).

    Personer som uppdragsgivaren avgjort är samma i flera partier
    (data/kopplingar.json) delar ålder; övriga namn i flera partier
    behandlas som olika personer.
    """
    valda = las_valda(ar)
    lg = las_logg(PERIOD_AV_VAL[ar])
    if lg is None:
        return []
    kanon = samma_person()[1]
    aldrar = alder_senare(ar, kand, kanon)
    villkor = aldersvillkor(ar, aldrar, kanon)
    spar = namn_i_spar(spar_namn, ar)
    exhaustiv = lg["forsta_motet_efter_valet"]
    ut = []
    for parti in sorted({r["parti"] for r in valda}):
        lp = Parti(parti, exhaustiv, [r for r in valda if r["parti"] == parti])
        ut += losa_parti(lp, lg["ledamoter"], spar, villkor)
    fall = Loggfall(ar, valda, lg["ledamoter"], villkor, aldrar)
    return efter_loggens_ordning(fall, exhaustiv, ut)
