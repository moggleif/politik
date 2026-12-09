"""Kohortframskrivningen: vad som redan är fött och redan bor här.

Del av scripts/build_data.py, vars docstring beskriver framskrivningen och
dess antaganden. Den är ett av sidornas två uttalade undantag från att
inte säga något om framtiden, och står därför för sig.
"""

from prognosmatt import avvikelser_mot, fel_vid_horisont, medelabs, medelpct


def per_alder(scb: dict) -> dict:
    """SCB:s folkmängd per år och enskild ålder, som heltalsnycklar."""
    return {int(ar): {int(a): v for a, v in rad.items()}
            for ar, rad in scb.get("perAlder", {}).items()}


def framskriv(bas: dict, k: int, aldrar: tuple):
    """Antalet i åldersspannet om k år, räknat ur ett års åldersklasser.

    Den som är a år i dag är a + k år om k år, så gruppen 16–19 år om k år
    består av dagens 16−k … 19−k-åringar. Saknas någon av de åldrarna i
    underlaget går året inte att skriva fram alls – ett halvt svar vore
    värre än inget, eftersom det skulle se ut som en tvär nedgång.

    Bara k ≥ 1 räknas: k = 0 är basåret självt, alltså inte en
    framskrivning utan utfallet."""
    if k < 1:
        return None
    lag, hog = aldrar
    behovs = [a - k for a in range(lag, hog + 1)]
    if any(a < 0 or a not in bas for a in behovs):
        return None
    return sum(bas[a] for a in behovs)


def kohortfel(pa: dict, utfall: dict, aldrar: tuple) -> list:
    """Hur mycket framskrivningen historiskt missat, per horisont.

    Varje år med kända åldersklasser skrivs fram mot varje senare år som
    har ett facit. Skillnaden är i praktiken nettoinflyttningen i de
    åldrarna, plus dödlighet – det är just det framskrivningen medvetet
    utelämnar."""
    per_avstand = {}
    for basar, rad in pa.items():
        for malar in sorted(utfall):
            k = malar - basar
            varde = framskriv(rad, k, aldrar)
            if varde is None:
                continue
            per_avstand.setdefault(k, []).append(
                100.0 * (varde - utfall[malar]) / utfall[malar])
    return [
        {
            "avstand": k,
            "antal": len(v),
            "medelAbsPct": medelabs(v),
            "medelPct": medelpct(v),
        }
        for k, v in sorted(per_avstand.items())
    ]


def jamforelsepar(p: dict, pa: dict, utfall: dict, aldrar: tuple):
    """(avstånd, kommunens fel, framskrivningens fel) i procent, absolut,
    för varje målår i prognosen p där båda har ett värde och utfallet
    finns."""
    basar = p["prognosAr"] - 1
    bas = pa.get(basar)
    if bas is None:
        return
    for ar, varde in p["prognos"].items():
        malar = int(ar)
        kohort = framskriv(bas, malar - basar, aldrar) if malar in utfall else None
        if kohort is not None:
            facit = utfall[malar]
            yield (malar - p["prognosAr"], abs(100.0 * (varde - facit) / facit),
                   abs(100.0 * (kohort - facit) / facit))


def kohortjamforelse(pa: dict, prognoser: list, utfall: dict, aldrar: tuple) -> list:
    """Kommunens modell mot framskrivningen, vid samma horisont.

    En prognos gjord år P har kommunens folkmängd t.o.m. årsskiftet P−1 att
    utgå från, så framskrivningen får samma utgångspunkt: basåret P−1.
    Bara målår där båda har ett värde och det finns ett facit räknas,
    annars jämförs de på olika underlag."""
    per_avstand = {}
    for p in prognoser:
        for avst, kommun, kohort in jamforelsepar(p, pa, utfall, aldrar):
            rad = per_avstand.setdefault(avst, {"k": [], "p": []})
            rad["p"].append(kommun)
            rad["k"].append(kohort)
    return [
        {
            "avstand": avst,
            "antal": len(v["p"]),
            "kommunAbsPct": medelpct(v["p"]),        # talen är redan absoluta
            "kohortAbsPct": medelpct(v["k"]),
        }
        for avst, v in sorted(per_avstand.items())
    ]


def framskrivning_for(bas: dict, basar: int, aldrar: tuple) -> dict:
    """Hela framskrivningen från ett basår, så långt åldrarna räcker."""
    ut = {}
    k = 1
    while True:
        varde = framskriv(bas, k, aldrar)
        if varde is None:
            return ut
        ut[basar + k] = varde
        k += 1


def kohortargang(basar: int, framskrivning: dict, utfall: dict) -> dict:
    avvikelser = avvikelser_mot(utfall, framskrivning, ("framskrivning", basar))
    avv = list(avvikelser.values())
    v = [a["pct"] for a in avv]
    return {
        "basAr": basar,
        "sistaAr": max(framskrivning),
        "framskrivning": {str(a): x for a, x in sorted(framskrivning.items())},
        "avvikelser": {str(a): x for a, x in sorted(avvikelser.items())},
        "antal": len(v),
        "medelAbsPct": medelabs(v),
        "medelPct": medelpct(v),
        "maxAvstand": max((a["avstand"] for a in avv), default=None),
        "ettArPct": fel_vid_horisont(avv),
    }


def kohortargangar(pa: dict, utfall: dict, aldrar: tuple, forsta_basar: int) -> list:
    """En framskrivning per basår – kohortmodellens motsvarighet till
    kommunens prognosårgångar.

    Poängen är att kunna jämföra modellerna på lika villkor: kommunen gör
    en ny prognos varje år, och kohortmodellen kan göra detsamma ur samma
    års åldersklasser. Varje årgång får sina avvikelser mot facit, precis
    som prognosårgångarna."""
    framskrivningar = ((basar, framskrivning_for(pa[basar], basar, aldrar))
                       for basar in sorted(pa) if basar >= forsta_basar)
    return [kohortargang(basar, f, utfall) for basar, f in framskrivningar if f]


def ursprunget(bas: dict, basar: int, framskrivning: dict, aldrar: tuple) -> dict:
    """Vilka av basårets åldersklasser varje framskrivet år består av."""
    return {
        ar: [{"alder": a - (ar - basar), "antal": bas[a - (ar - basar)]}
             for a in range(aldrar[0], aldrar[1] + 1)]
        for ar in framskrivning
    }


def forsta_basaret(prognoser: list, pa: dict) -> int:
    """Årgångarna börjar där kommunens prognoser börjar, så att de två
    modellerna går att ställa mot varandra år för år. En prognos gjord år
    P hade folkmängden t.o.m. årsskiftet P−1 att utgå från, så den första
    jämförbara årgången är basåret P−1."""
    return min(p["prognosAr"] for p in prognoser) - 1 if prognoser else min(pa)


def mot_senaste(senaste, framskrivning: dict) -> list:
    """Kommunens senaste prognos vid sidan av framskrivningen, år för år."""
    if not senaste:
        return []
    par = ((int(ar), varde) for ar, varde in
           sorted(senaste["prognos"].items(), key=lambda x: int(x[0])))
    return [{"ar": malar, "kommun": varde, "kohort": framskrivning[malar],
             "diff": varde - framskrivning[malar]}
            for malar, varde in par if malar in framskrivning]


def bygg_kohort(scb: dict, prognoser: list, utfall: dict, aldrar) -> dict | None:
    """Kohortframskrivningen: vad som redan är fött och redan bor här."""
    pa = per_alder(scb) if aldrar is not None else {}
    basar = max(pa) if pa else None
    framskrivning = framskrivning_for(pa[basar], basar, aldrar) if pa else {}
    if not framskrivning:
        return None
    forsta = forsta_basaret(prognoser, pa)
    senaste = prognoser[-1] if prognoser else None
    return {
        "basAr": basar,
        "aldrar": list(aldrar),
        "sistaAr": max(framskrivning),
        "framskrivning": {str(a): v for a, v in sorted(framskrivning.items())},
        "ursprung": {str(a): v for a, v in
                     sorted(ursprunget(pa[basar], basar, framskrivning, aldrar).items())},
        "traffsakerhet": kohortfel(pa, utfall, aldrar),
        "jamforelse": kohortjamforelse(pa, prognoser, utfall, aldrar),
        "forstaBasAr": forsta,
        "argangar": kohortargangar(pa, utfall, aldrar, forsta),
        "senastePrognosAr": senaste["prognosAr"] if senaste else None,
        "motSenaste": mot_senaste(senaste, framskrivning),
    }
