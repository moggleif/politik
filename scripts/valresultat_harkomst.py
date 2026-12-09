"""Härkomsten: en indikator bakåt för de val ett distrikt inte fanns.

Del av scripts/build_valresultat.py, vars docstring beskriver varför
härkomsten finns och att den aldrig blandas med distriktets egna röster.
"""


def ursprung(ind, kod: str, overgang: str) -> dict:
    """Vilka distrikt ett distrikt kommer ur i den tidigare indelningen,
    som {tidigare kod: andel av det tidigare distriktet, 0–1}.

    Valmyndighetens egen uppgift går först. Där den saknas – och den
    saknas för de distrikt som ritades om mellan 2018 och 2022 – används
    den uträknade härkomsten ur kartorna. Finns ingendera vet vi inte,
    och då ritas ingen indikator.

    Vikten är andelen av det *gamla* distriktet, för det är den som
    röstetal ska skalas med: Björkris fick 52,9 % av Tölö Landsbygds
    yta, och indikatorn för Björkris 2014 är 52,9 % av Tölö Landsbygds
    röster. Andelen blir därmed Tölö Landsbygds andel, vilket är
    poängen: partiets ställning i området.

    Saknas andelen i källan (2018 -> 2022 och 2022 -> 2026 anger bara
    koder) betyder posten att hela det gamla distriktet gick in i det
    nya, alltså 100 %."""
    post = (ind.jamforbarhet.get("overgangar", {}).get(overgang, {})).get(kod)
    if post and post.get("foregaende"):
        return {f["kod"]: (f["andel"] if f["andel"] is not None else 100.0) / 100.0
                for f in post["foregaende"]}
    if ind.harkomst.get("overgang") == overgang:
        post = ind.harkomst.get("distrikt", {}).get(kod)
        if post:
            return {f["kod"]: f["andelAvGammalt"] / 100.0 for f in post["fran"]}
    return {}


def foregaende_vikter(ind, vikter: dict, steg: tuple) -> dict:
    """Vikterna ett val längre bakåt. steg är (tidigare år, senare år).

    Bara distrikt som verkligen har siffror det tidigare året räknas; ett
    ursprung utan data för oss ingenstans."""
    tidigare, senare = steg
    nya = {}
    for k, vikt in vikter.items():
        for fore, andel in ursprung(ind, k, f"{tidigare}-{senare}").items():
            nya[fore] = nya.get(fore, 0.0) + vikt * andel
    return {k: v for k, v in nya.items() if k in ind.distrikt_per_ar[tidigare]}


def viktade_roster(distrikten: dict, vikter: dict) -> dict:
    roster = {}
    for k, vikt in vikter.items():
        for p, n in distrikten[k]["roster"].items():
            roster[p] = roster.get(p, 0.0) + vikt * n
    return roster


def indikator(distrikten: dict, vikter: dict):
    """Ett års indikator, eller None när den vilar på noll giltiga röster."""
    giltiga = sum(vikt * distrikten[k]["giltiga"] for k, vikt in vikter.items())
    if not giltiga:
        return None
    # Namnen som indikatorn vilar på, störst först, med hur stor del av
    # indikatorn var och en står för. Det är den andelen en läsare behöver
    # för att veta hur mycket ett namn betyder, inte hur stor del av det
    # gamla distriktet som togs i anspråk.
    delar = sorted(((k, distrikten[k]["namn"], vikt * distrikten[k]["giltiga"])
                    for k, vikt in vikter.items()),
                   key=lambda knv: -knv[2])
    return {
        "roster": {p: round(n) for p, n in viktade_roster(distrikten, vikter).items()},
        "giltiga": round(giltiga),
        # Koden följer med så att sidan kan se när ett markerat distrikt
        # också är ursprung för ett annat markerat distrikt; då ligger
        # samma röster i summan två gånger.
        "fran": [{"kod": k, "namn": namn, "andel": round(100 * n / giltiga, 1)}
                 for k, namn, n in delar],
    }


def harkomst_for(ind, kod: str) -> dict:
    """Indikator för de val distriktet inte fanns: siffrorna från de
    distrikt området låg i då, skalade med hur stor del av dem som blev
    det här distriktet.

    Kedjan följs ett val i taget bakåt från det första val distriktet
    finns, och vikterna multipliceras. Tappas spåret – ingen källa anger
    något ursprung – slutar kedjan där, och de valen får ingen
    indikator."""
    finns = [a for a in ind.ar if kod in ind.distrikt_per_ar[a]]
    vikter, ut = {kod: 1.0}, {}
    for i in range(ind.ar.index(finns[0]) if finns else 0, 0, -1):
        tidigare = ind.ar[i - 1]
        vikter = foregaende_vikter(ind, vikter, (tidigare, ind.ar[i]))
        post = indikator(ind.distrikt_per_ar[tidigare], vikter) if vikter else None
        if post is None:
            break
        ut[str(tidigare)] = post
    return ut


def lagg_pa_harkomst(ind, rader: list, koder: list) -> None:
    """Härkomsten i ett eget fält, sist på raden, och aldrig i `roster`."""
    for rad, kod in zip(rader, koder):
        harkomst = harkomst_for(ind, kod)
        if harkomst:
            rad["harkomst"] = harkomst
