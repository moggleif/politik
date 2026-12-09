"""Oberoende kontroller av namnförslagen i data/matchning/forslag.json.

Varje förslag (plats, ålder, kön, parti → namn) kontrolleras mot sådant som inte användes
för att ta fram det:

  A. ålder    samma namn (samma parti) i ett annat val: ålder ska skilja lika många år som
              valen (±1; födelsedagarna ligger olika)
  B. kön      samma namn på en plats i ett annat val: könet ska vara detsamma
              (Valmyndighetens uppgift om platsens kön, inte en gissning från namnet)
  C. logg     namnet står på samma plats i en andra fullmäktigelogg (2014-04-08 för 2010,
              som är läsbar bara delvis; Moderaterna är komplett)
  D. protokoll  namnet finns bland partiets namn i protokollen för perioden (valbeslut,
              närvarolistor, fullmäktiges logg) – bekräftar att personen fanns i politiken då

Ett avvikande resultat (A eller B) betyder att förslaget troligen är fel (t.ex. en
ersättare). Resultatet skrivs till data/matchning/kontroller.json och skrivs ut per
säkerhetsgrad.

Kontrollerna A, B och D görs förslag för förslag i `forslagets_utfall`,
C för hela partiblock i `logg_utfall`.

Körs: python3 scripts/kontrollera_matchning.py
"""

import json
import re
from collections import Counter
from pathlib import Path
from typing import NamedTuple

from filer import skriv_json
from matchning_grund import FuzzyNamn, nyckel
from matchning_las import protokollnamn
from hamta_kf_logg import logg as las_logg
from hamta_kf_val import text_ur_html
from hamtning import NATFEL, hamta_text

ROT = Path(__file__).resolve().parent.parent
DATA = ROT / "data"
ARKIV = "https://moggleif.github.io/kungsbackakommun/kungsbacka/kf/{ar}/{d}/protokoll.html"
VAL = (2010, 2014, 2018, 2022, 2026)
PERIOD = {2010: "2011–2014", 2014: "2015–2018", 2018: "2019–2022"}
PARTI_AB = {"Moderaterna": "M", "Moderata Samlingspartiet": "M", "Arbetarepartiet-Socialdemokraterna": "S",
            "Centerpartiet": "C", "Liberalerna (tidigare Folkpartiet)": "L", "Folkpartiet liberalerna": "L",
            "Kristdemokraterna": "KD", "Miljöpartiet de gröna": "MP", "Sverigedemokraterna": "SD",
            "Vänsterpartiet": "V", "Kungsbackaborna": "KB"}


class Kallor(NamedTuple):
    """Det förslagen kontrolleras mot: kända platser, protokollens namn och andra loggen."""
    kanda: dict
    protokollnamn: dict
    logg2: list | None


def json_(sokvag):
    return json.loads((DATA / sokvag).read_text(encoding="utf-8"))


def listans_alder(uppgift: str | None) -> int | None:
    """Åldern i listans uppgift: "52 år, lärare" eller "56, lärare"."""
    m = re.search(r"(\d{2})\s*år", uppgift or "") or re.match(r"\s*(\d{2})\b", uppgift or "")
    return int(m.group(1)) if m else None


def platser_pa_listorna(ar: int):
    """(parti, namn, val, ålder, kön) för listorna 2022/2026 (kön saknas där)."""
    for p in json_(f"kandidater/{ar}.json")["partier"]:
        a = PARTI_AB.get(p["namn"])
        for k in (p["listor"][0]["kandidater"] if a else []):
            yield a, k["namn"], ar, listans_alder(k.get("uppgift")), None


def valda(ar: int):
    for r in json_(f"valda/{ar}.json")["ledamoter"]:
        yield r["parti"], r["namn"], ar, r["alder"], r["kon"]


def kopplade(fil: str):
    """Bekräftade eller bestämda platser, med ålder och kön ur listan."""
    for b in json_(fil)["platser"]:
        k = next((k for p in json_(f"kandidater/{b['val']}.json")["partier"] if PARTI_AB.get(p["namn"]) == b["parti"]
                  for k in p["listor"][0]["kandidater"] if k["plats"] == b["plats"]), None)
        if k:
            yield b["parti"], b["namn"], b["val"], k["alder"], k["kon"]


def alla_platser():
    for ar in (2022, 2026):
        yield from platser_pa_listorna(ar)
        yield from valda(ar)
    yield from kopplade("matchning/bekraftade.json")
    yield from kopplade("kopplingar_platser.json")


def kanda_platser():
    """{(parti, namn): [(val, ålder, kön)]} för alla personer vars plats vi känner ur något val:
    namn på listan 2022/2026 (kön saknas där) samt bekräftade/bestämda platser och valda."""
    ut = {}
    for parti, namn, ar, alder, kon in alla_platser():
        if alder is not None or kon:
            ut.setdefault((parti, nyckel(namn)), []).append((ar, alder, kon))
    return ut


def andra_logg_2014_04():
    """Den andra loggen ur arkivet, eller tom med en rad om varför."""
    try:
        return las_logg(text_ur_html(hamta_text(ARKIV.format(ar=2014, d="2014-04-08"))))
    except NATFEL as fel:
        print(f"Kunde inte hämta loggen 2014-04-08 ({fel}); kontroll C görs inte.")
        return []


def utfall_mot_val(r: dict, ar: int, kand: tuple):
    """A och B mot samma namn i ett annat val: (kontroll, ok, avvikelse)."""
    val, alder, kon = kand
    bas = (ar, r["parti"], r["listplats"], r["namn_forslag"])
    if alder is not None:
        yield "A_alder", abs((alder - (val - ar)) - r["alder"]) <= 1, ("ålder", *bas, r["alder"], val, alder)
    if kon:
        yield "B_kon", kon == r["kon"], ("kön", *bas, r["kon"], val, kon)


def i_protokollen(namn: str, namnen: dict) -> bool:
    return FuzzyNamn(list(namnen)).hitta(namn) is not None or nyckel(namn) in namnen


def forslagets_utfall(r: dict, ar: int, kallor: Kallor):
    """Kontrollerna A, B och D för ett förslag, i den ordning de räknas."""
    for kand in kallor.kanda.get((r["parti"], nyckel(r["namn_forslag"])), []):
        if kand[0] != ar:
            yield from utfall_mot_val(r, ar, kand)
    namnen = kallor.protokollnamn.get((r["parti"], PERIOD[ar]), {})
    if namnen:
        yield "D_protokoll", i_protokollen(r["namn_forslag"], namnen), None


def logg_utfall(logg2: list) -> Counter:
    """C: samma plats i andra loggen (läsbar del). Hela partiblocket jämförs i ordning."""
    per_parti = {}
    for r in logg2:
        per_parti.setdefault(r["parti"], []).append(r["namn"])
    forsta = json_("uppdrag/kf_logg_2013-10-08.json")["ledamoter"] if per_parti else []
    utfall = Counter()
    for parti, namn2 in per_parti.items():
        namn1 = [x["namn"] for x in forsta if x["parti"] == parti]
        utfall.update((parti, FuzzyNamn([b]).hitta(a) is not None) for a, b in zip(namn1, namn2))
    return utfall


def kontrollera(ar: int, forslag: list, kallor: Kallor) -> tuple:
    res = {"A_alder": Counter(), "B_kon": Counter(), "C_logg": Counter(), "D_protokoll": Counter()}
    avvik = []
    for r in (r for r in forslag if r["namn_forslag"]):
        for kontroll, ok, avvikelse in forslagets_utfall(r, ar, kallor):
            res[kontroll][(r["sakerhet"] or "-", ok)] += 1
            if not ok and avvikelse:
                avvik.append(avvikelse)
    if ar == 2010:
        res["C_logg"] = logg_utfall(kallor.logg2 or [])
    return {k: {str(kk): vv for kk, vv in v.items()} for k, v in res.items()}, avvik


def skriv_ut(ar: int, res: dict, avvik: list) -> None:
    print(f"\n=== {ar} ===")
    for k, v in res.items():
        print(f"  {k:12}", dict(sorted(v.items())))
    for a in avvik:
        print("   AVVIKER:", a)


def main() -> None:
    forslag = json_("matchning/forslag.json")
    kanda, pn, logg2 = kanda_platser(), protokollnamn(), andra_logg_2014_04()
    ut = {}
    for ar in (2010, 2014, 2018):
        kallor = Kallor(kanda, pn, logg2 if ar == 2010 else None)
        res, avvik = kontrollera(ar, forslag["valda"][str(ar)], kallor)
        ut[str(ar)] = {"resultat": res, "avvikelser": avvik}
        skriv_ut(ar, res, avvik)
    skriv_json(DATA / "matchning" / "kontroller.json", ut)


if __name__ == "__main__":
    main()
