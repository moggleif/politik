"""Prognosernas fel mot utfallet, mätt på fyra sätt.

Del av scripts/build_data.py, som beskriver filerna som byggs. Ett mått
per funktion: felet per prognos, träffsäkerheten per avstånd, skevheten
per årgång och felet vid en fast horisont.
"""

import math


def medelabs(v: list):
    """Genomsnittligt absolut fel i procent: hur STORT felet är."""
    return round(math.fsum(abs(x) for x in v) / len(v), 2) if v else None


def medelpct(v: list):
    """Genomsnittligt fel med tecken: åt vilket HÅLL felet lutar."""
    return round(math.fsum(v) / len(v), 2) if v else None


def avvikelser_mot(utfall: dict, varden: dict, kalla: tuple) -> dict:
    """{målår: avvikelse} för de år som har ett utfall. kalla är (namnet
    på värdet, året avståndet räknas från)."""
    namn, startar = kalla
    return {ar: {namn: varde, "utfall": utfall[ar], "diff": varde - utfall[ar],
                 "pct": round(100.0 * (varde - utfall[ar]) / utfall[ar], 2),
                 "avstand": ar - startar}
            for ar, varde in varden.items() if ar in utfall}


def fel_vid_horisont(avvikelser) -> float | None:
    """Felet ett år framåt. Medelvärdet per årgång blandar horisonter: en
    gammal årgång har hunnit utvärderas många år framåt, en ny bara på
    kort sikt. Felet vid en och samma horisont är det som faktiskt går att
    följa över tid."""
    ettar = [a["pct"] for a in avvikelser if a["avstand"] == 1]
    return round(ettar[0], 2) if ettar else None


def serie_ur_rapport(rapport: dict, grupp) -> dict:
    if grupp is None:
        return rapport["prognos"]
    return rapport.get("aldersgrupper", {}).get(grupp, {})


def prognosposten(rapport: dict, utfall: dict, grupp):
    """Rapporten med sin prognos och sina avvikelser, eller None när
    rapporten saknar serien, t.ex. har en annan åldersindelning."""
    rad = serie_ur_rapport(rapport, grupp)
    if not rad:
        return None
    prognos = {int(a): v for a, v in rad.items()}
    avvikelser = avvikelser_mot(utfall, prognos, ("prognos", rapport["prognosAr"]))
    p = {k: v for k, v in rapport.items()
         if k not in ("prognos", "aldersgrupper", "sidhanvisningAldersgrupp")}
    if grupp is not None:
        # åldersgruppssiffrorna står i en annan tabell än totalprognosen;
        # rapportfilen kan peka ut den själv, annars gäller Kungsbackas
        # rapportmall
        p["sidhanvisning"] = rapport.get("sidhanvisningAldersgrupp") or (
            f'Tabellen "Antal per åldersgrupp" i rapportens bilaga, raden {grupp} år'
        )
    p["prognos"] = {str(k): v for k, v in sorted(prognos.items())}
    p["avvikelser"] = {str(k): v for k, v in sorted(avvikelser.items())}
    return p


def fel_per_prognos(rapporter: list, utfall: dict, grupp) -> list:
    """Varje rapport med avvikelsen mot utfallet per målår, äldst först."""
    prognoser = [prognosposten(r, utfall, grupp) for r in rapporter]
    return sorted((p for p in prognoser if p), key=lambda p: p["prognosAr"])


def avstandets_matt(avst: int, v: list) -> dict:
    tal = [x for x, _ in v]
    return {
        "avstand": avst,
        "medelAbsPct": medelabs(tal),
        "maxAbsPct": round(max(abs(x) for x in tal), 2),
        "medelPct": medelpct(tal),
        "antalOver": sum(1 for x in tal if x > 0),
        "antal": len(v),
        "argangar": sorted({ar for _, ar in v}),
    }


def traffsakerhet_per_avstand(prognoser: list) -> list:
    """Träffsäkerhet per avstånd (0 år = prognosens eget startår, 1 år i
    förväg, ...).

    Två olika mått, och skillnaden är själva poängen:
      medelAbsPct  hur STORT felet är (riktningen borträknad)
      medelPct     åt vilket HÅLL felet lutar, med tecken
    Slumpmässiga fel tar ut varandra och ger medelPct nära noll, medan ett
    medelPct tydligt skilt från noll betyder att felen dragit åt samma håll
    i materialet.

    Grupperna innehåller olika prognosårgångar: ett långt avstånd kan bara
    mätas för de äldsta årgångarna, och prognoslängden har dessutom ändrats
    över tid. Vilka årgångar som ligger bakom varje avstånd följer därför
    med ut, så att sidan kan skriva ut det i stället för att låta läsaren
    tro att staplarna isolerar horisontens effekt."""
    per_avstand = {}
    for p in prognoser:
        for a in p["avvikelser"].values():
            per_avstand.setdefault(a["avstand"], []).append((a["pct"], p["prognosAr"]))
    return [avstandets_matt(avst, v) for avst, v in sorted(per_avstand.items()) if avst >= 0]


def skevhet_per_argang(prognoser: list) -> list:
    """Skevhet per årgång. En modell kan ha bytt riktning över tid – t.ex.
    underskattat under en tillväxtperiod och överskattat efter en
    vändning. Det är en annan sorts fel än en konstant skevhet, och kräver
    en annan åtgärd, så det redovisas separat. Måttet blandar horisonter;
    se fel_vid_horisont."""
    ut = []
    for p in (p for p in prognoser if p["avvikelser"]):
        avv = list(p["avvikelser"].values())
        v = [a["pct"] for a in avv]
        ut.append({
            "prognosAr": p["prognosAr"],
            "medelPct": medelpct(v),
            "antalOver": sum(1 for x in v if x > 0),
            "antal": len(v),
            "maxAvstand": max(a["avstand"] for a in avv),
            "ettArPct": fel_vid_horisont(avv),
        })
    return ut


def skevhet(prognoser: list, per_argang: list):
    """Alla avvikelser tillsammans, och om årgångarnas skevhet bytt
    riktning."""
    alla = [a["pct"] for p in prognoser for a in p["avvikelser"].values()]
    if not alla:
        return None
    return {
        "antal": len(alla),
        "antalOver": sum(1 for x in alla if x > 0),
        "medelPct": medelpct(alla),
        "medelAbsPct": medelabs(alla),
        "bytterRiktning": len({x["medelPct"] > 0 for x in per_argang}) > 1,
    }
