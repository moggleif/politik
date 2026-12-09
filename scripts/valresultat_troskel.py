"""Valresultatens kommunsummor, tröskeln och restposten ÖVR.

Del av scripts/build_valresultat.py, som beskriver filerna som byggs.
"""

from val import OVRIGA

# Fälten som följer med per distrikt och år, utöver partirösterna.
SUMMOR = ["giltiga", "rostande", "rostberattigade"]

# Ett parti redovisas för sig om det någon gång nått hit, räknat på de
# giltiga rösterna i hela kommunen. Övriga läggs i ÖVR – samma restpost
# som källorna själva använder – så att summan av partierna fortfarande
# blir antalet giltiga röster.
#
# Nio partier klarar tröskeln i Kungsbacka: de åtta riksdagspartierna och
# Kungsbackaborna. De nitton som inte gör det fick tillsammans under en
# procent varje val. Utan tröskeln blir kryssrutorna på sidan en lista
# med tjugonio namn, varav tjugo har en handfull röster.
#
# **Tröskeln mäts på de tre valen tillsammans**, inte på ett i taget. Det
# spelar roll för sidans diagram över hur ett parti gått i de tre valen:
# där ska ett tomrum i kurvan betyda att partiet inte fanns på valsedeln,
# och ingenting annat. Kungsbackaborna visar varför. De ställde upp i
# regionvalet 2010–2022 (1,3–2,3 %) men nådde aldrig tre procent där, så
# med en tröskel per val hade de legat i ÖVR i regionvalet och saknats
# helt i riksdagsvalet – två tomrum som såg likadana ut men betydde helt
# olika saker. Med unionen får partiet en egen rad i vartenda val det
# fick röster i.
#
# Tröskeln mäts på kommunen och inte på enskilda valdistrikt. Ett enda
# parti under tröskeln har någon gång gått över den i ett distrikt: Din
# Förening fick 4,3 % i Fjärås Södra 2010. Alla partiernas röster ligger
# kvar oavkortat i data/<valets mapp>/<år>.json för den som vill räkna
# på dem.
TROSKEL_PROCENT = 3.0


def per_kod(kalla: dict) -> dict:
    return {d["kod"]: d for d in kalla["distrikt"]}


def lagg_till_distrikt(totalt: dict, d: dict, a: str) -> None:
    for p, n in d["roster"].items():
        totalt["roster"].setdefault(p, {}).setdefault(a, 0)
        totalt["roster"][p][a] += n
    for falt in SUMMOR:
        totalt[falt][a] = totalt[falt].get(a, 0) + d[falt]


def summera_kommunen(distrikt_per_ar: dict, ar: list) -> dict:
    """Kommunen som helhet: alla distrikt, uppsamlingsdistriktet inräknat."""
    totalt = {"roster": {}, **{f: {} for f in SUMMOR}}
    for a in ar:
        for d in distrikt_per_ar[a].values():
            lagg_till_distrikt(totalt, d, str(a))
    for per_ar in totalt["roster"].values():
        for a in ar:
            per_ar.setdefault(str(a), 0)
    return totalt


def over_troskeln(per_ar: dict, totalt: dict, ar: list) -> bool:
    return any(totalt["giltiga"][str(a)]
               and 100 * per_ar[str(a)] / totalt["giltiga"][str(a)] > TROSKEL_PROCENT
               for a in ar)


def stora_partier(totalt: dict, ar: list) -> set:
    """Partierna som någon gång nått TROSKEL_PROCENT i kommunen."""
    return {p for p, per_ar in totalt["roster"].items()
            if p != OVRIGA and over_troskeln(per_ar, totalt, ar)}


def partier_over_troskeln(distrikt_per_ar: dict, ar: list, stora) -> set:
    """Partierna som redovisas för sig. `stora` är normalt unionen över de
    tre valen (se stora_over_valen i build_valresultat.py); är den None
    räknas tröskeln på kommunens siffror i det här valet ensamt."""
    if stora is not None:
        return stora
    return stora_partier(summera_kommunen(distrikt_per_ar, ar), ar)


def vik_ihop(roster: dict, stora: set) -> dict:
    """Partier under tröskeln läggs i ÖVR. Summan är oförändrad."""
    ut, ovriga = {}, 0
    for p, n in roster.items():
        if p in stora:
            ut[p] = ut.get(p, 0) + n
        else:
            ovriga += n
    if ovriga or OVRIGA in roster:
        ut[OVRIGA] = ovriga
    return ut


def vik_till_ovriga(distrikt_per_ar: dict, stora: set) -> None:
    """De små partierna viks ihop till ÖVR i varje distrikt och år.

    Tröskeln avgörs på kommunens siffror, så de räknas först. Därefter viks
    de små partierna ihop överallt – både i distrikten och, eftersom
    kommunsumman räknas på distrikten, i den – så att de två alltid säger
    samma sak."""
    for distrikten in distrikt_per_ar.values():
        for d in distrikten.values():
            d["roster"] = vik_ihop(d["roster"], stora)


def stryk_parti(rad: dict, p: str, a: str) -> None:
    if p in rad["roster"]:
        rad["roster"][p][a] = None
    hk = rad.get("harkomst", {}).get(a)
    if hk and p in hk["roster"]:
        hk["roster"].pop(p)


def utan_valsedel(totalt: dict, rader: list, ar: list) -> None:
    """Ett år utan en enda röst i kommunen blir `null` för partiet.

    Ett parti som inte fick en enda röst i hela kommunen ett valår stod inte
    på den valsedeln – Valmyndigheten redovisar bara partier som fick
    röster. Sådana år får `null` och aldrig 0, av samma skäl som ett
    valdistrikt som inte fanns får det: skillnaden mellan "fanns inte" och
    "fick inga röster" är hela poängen. Kungsbackaborna ställde upp i
    regionvalet till och med 2022 men inte 2026, och en kurva som föll till
    noll det året hade sett ut som ett sammanbrott i stället för ett parti
    som inte var med.

    Noll röster i ett *distrikt* är däremot en riktig nolla, så länge
    partiet fick röster någon annanstans i kommunen.

    ÖVR undantas. Den är ingen rad på en valsedel utan restposten för allt
    som inte redovisas för sig, och ett år utan övriga röster är en riktig
    nolla: inga röster föll utanför. Att nolla bort den hade dessutom brutit
    det som gör restposten meningsfull, att partiernas röster summerar till
    antalet giltiga."""
    fall = [(p, str(a)) for p in totalt["roster"] if p != OVRIGA
            for a in ar if not totalt["roster"][p][str(a)]]
    for p, a in fall:
        totalt["roster"][p][a] = None
        for rad in rader:
            stryk_parti(rad, p, a)
