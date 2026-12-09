"""Parningen i build_kull.py: varje meritvärdesserie med sin slutbetygsserie."""


def gemensamma_skolor(slut: dict, merit: dict) -> dict:
    """Kortnamn -> fullt namn för de skolor som finns i antagningsdatat.

    Skärningen mellan de två filernas skollistor, så att en skola som bara
    finns i den ena källan inte tas med. Fulla namn hämtas ur
    slutbetygsdatats skollista.
    """
    kort_till_namn = {s["kort"]: s["namn"] for s in slut["skolor"]}
    return {s["kort"]: kort_till_namn[s["kort"]]
            for s in merit["skolor"]
            if s["kort"] in kort_till_namn}


def kandidater(mp: dict, slut: dict, hem_fullt) -> list:
    """Slutbetygsserierna för samma program som redovisats på hemskolan."""
    return [u for u in slut["utbildningar"]
            if u["program"] == mp["namn"]
            and hem_fullt in {h["skola"] for h in u["skolhistorik"]}]


def har_poang(u: dict) -> bool:
    return any(v.get("betygspoang") is not None for v in u["varden"].values())


def para_program(merit: dict, slut: dict):
    """Para varje meritvärdesserie med sin slutbetygsserie.

    Regeln: samma program, och meritvärdesseriens hemskola finns bland de
    skolor där slutbetygsserien faktiskt har redovisade värden
    (skolhistoriken). Att gå på "skolar" räcker inte: ett program kan ha
    funnits på en skola utan att någonsin nå tio avgångselever där, och
    då kommer seriens siffror från en annan skola. Returnerar
    (par, meritUtanSlut, slutUtanMerit) där de oparade listas med namn
    för redovisning.
    """
    skolnamn = gemensamma_skolor(slut, merit)
    par, merit_utan = [], []
    for mp in merit["program"]:
        hittade = kandidater(mp, slut, skolnamn.get(mp["hem"]))
        if len(hittade) == 1:
            par.append((mp, hittade[0]))
        else:
            merit_utan.append(mp)
    parade = {id(su) for _, su in par}
    gemensamma = set(skolnamn.values())
    slut_utan = [u for u in slut["utbildningar"]
                 if id(u) not in parade
                 and set(u["skolar"]) & gemensamma and har_poang(u)]
    return par, merit_utan, slut_utan
