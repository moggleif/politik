"""Kursbetygen i gymnasiet samlade till en serie per program.

Hör till bygg_kursbetyg.py. Varje program får en serie för Kungsbackas
kommunala skolor och en för riket, läsår för läsår, med antalet
avgångselever bredvid andelarna så att sidan kan visa vad ett värde
bygger på.
"""

from program import programnamn, typ_av

HUVUDMAN = "Kommunal"
GRUPPER = ["Nationella program", "Yrkesprogram", "Högskoleförberedande program"]

# Skolverkets kolumn, sidans id i adressen (?kurs=), kursens namn och
# ämnet i nian som samma elever läste tre år tidigare (None när det inte
# finns ett ämne att jämföra med: Naturvetenskap 1 svarar mot tre ämnen
# i nian, gymnasiearbetet mot inget).
KURSER = [
    ("Eng 5", "eng5", "Engelska 5", "Engelska"),
    ("Historia 1", "hi1", "Historia 1", "Historia"),
    ("Idrott 1", "idh1", "Idrott och hälsa 1", "Idrott och hälsa"),
    ("Ma 1", "ma1", "Matematik 1", "Matematik"),
    ("Na 1", "na1", "Naturvetenskap 1", None),
    ("Re 1", "re1", "Religionskunskap 1", "Religionskunskap"),
    ("Sam 1", "sam1", "Samhällskunskap 1", "Samhällskunskap"),
    ("Sv 1", "sv1", "Svenska 1", "Svenska"),
    ("Sv andraspr. 1", "sva1", "Svenska som andraspråk 1", "Svenska som andraspråk"),
    ("Gymnarb.", "gyarb", "Gymnasiearbetet", None),
]
KURS_ID = {kol: id_ for kol, id_, _, _ in KURSER}


def per_id(andelar: dict) -> dict:
    """Skolverkets kolumnnamn bytta mot sidans id."""
    return {KURS_ID[k]: v for k, v in andelar.items()}


def kommunvarde(rad: dict) -> dict:
    return {"antal": rad["antal"], "antalPrickat": rad["antalPrickat"],
            "andelar": per_id(rad["andelar"]), "prickar": per_id(rad["prickar"])}


def riketvarde(post: dict) -> dict:
    kurser = per_id(post["kurser"])
    return {"antal": post["antal"], "kommuner": post["kommuner"],
            "andelar": {k: v["andel"] for k, v in kurser.items()},
            "utanVarde": {k: v["utanVarde"] for k, v in kurser.items() if v["utanVarde"]}}


def rader_per_program(arsfiler: list) -> tuple:
    """({program: {år: kommunvärde}}, {program: {år: riketvärde}}) under dagens namn."""
    egna, riket = {}, {}
    for d in arsfiler:
        for r in d["rader"]:
            if r["huvudman"] == HUVUDMAN:
                egna.setdefault(programnamn(r["program"]), {})[d["ar"]] = kommunvarde(r)
        for p in d["riket"]:
            riket.setdefault(programnamn(p["program"]), {})[d["ar"]] = riketvarde(p)
    return egna, riket


def typ(namn: str) -> str:
    return "grupp" if namn in GRUPPER else typ_av(namn)


def ordning(namn: str) -> tuple:
    forst = {"grupp": 0, "hogskoleforberedande": 1, "yrkesprogram": 2}
    nyckel = GRUPPER.index(namn) if namn in GRUPPER else namn
    return (forst.get(typ(namn), 3), str(nyckel))


def har_elever(varden: dict) -> bool:
    return any(v["antal"] for v in varden.values())


def programserier(arsfiler: list) -> list:
    """En serie per program med elever i kommunens skolor, grupperna först."""
    ar = [d["ar"] for d in arsfiler]
    egna, riket = rader_per_program(arsfiler)
    namn = sorted((p for p in egna if har_elever(egna[p])), key=ordning)
    return [{"namn": p, "typ": typ(p),
             "varden": {a: egna[p].get(a) for a in ar},
             "riket": {a: riket.get(p, {}).get(a) for a in ar}} for p in namn]
