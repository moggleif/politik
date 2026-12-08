"""Bygger docs/data-efter-regionvalet.json: för varje val och varje parti med
mandat i regionfullmäktige i Region Halland, partiets valsedlar i
nummerordning med vad varje plats blev.

Allt kommer ur data/regionfullmaktige/ (ingenting hämtas här):
  kandidater_<år>.json   partiernas valsedlar (hamta_rf_valsedlar.py)
  ledamoter_<år>.json    ledamöterna, med byten under perioden (hamta_rf_valda.py)
  ersattare_<år>.json    ersättarna per ersättargrupp (hamta_rf_valda.py)
  uppdrag_<år>.json      regionstyrelsen, arbetsutskottet, utskott och nämnder
                         (extrahera_rf_uppdrag.py); saknas filen är uppdragen
                         inte beslutade än

Ett parti kan ha flera valsedlar. Ingen av dem är "partiets lista": rösterna på
alla räknas samman och mandaten går till kandidaterna i jämförelsetalens
ordning, så varje valsedel visas för sig och sidan låter läsaren välja.
Samma person kan stå på flera valsedlar; uppdragen syns då på alla platserna,
och `ocksaPa` säger vilka.

Personerna kopplas till platserna på namn (rf_matchning.py). Det som inte går
att koppla, för att namnet saknas på valsedlarna eller passar flera, hamnar i
partiets `okopplade` med skälet – aldrig tyst bort.

Per plats:
  namn          null när kandidaten inte lämnat samtycke (`samtycke` falskt)
  vald          ursprungligen vald ledamot; `personvald` om det skedde på personröster
  avgick        {datum, efterträdare} när ledamoten lämnat under perioden
  intradde      {datum, efter} när platsen tagit över ett mandat under perioden
  ersattare     [{grupp, ordning}] i fullmäktige; ordningen gäller inom gruppen
  styrelse, au  "ledamot" (även ordförande och vice), "ersättare" eller null
  ordforande    [{organ}], vice [{organ, ordning}] i styrelse, utskott och nämnder
  osakra        uppdrag som kopplats på ett namn som bara liknar platsens

Körs: python3 scripts/build_efter_regionvalet.py
"""

import json
from datetime import date
from pathlib import Path

from rf_matchning import koppla, personnyckel
from rf_uppdrag import satt_uppdrag

ROT = Path(__file__).resolve().parent.parent
DATA = ROT / "data" / "regionfullmaktige"
UT = ROT / "docs" / "data-efter-regionvalet.json"

VAL = [2026, 2022]
PERIOD = {2022: "2023–2026", 2026: "2027–2030"}
PARTI = {
    "Moderaterna": ("M", "Moderaterna"), "Arbetarepartiet-Socialdemokraterna": ("S", "Socialdemokraterna"),
    "Centerpartiet": ("C", "Centerpartiet"), "Liberalerna (tidigare Folkpartiet)": ("L", "Liberalerna"),
    "Kristdemokraterna": ("KD", "Kristdemokraterna"), "Miljöpartiet de gröna": ("MP", "Miljöpartiet"),
    "Sverigedemokraterna": ("SD", "Sverigedemokraterna"), "Vänsterpartiet": ("V", "Vänsterpartiet"),
}


def las(namn: str):
    fil = DATA / namn
    return json.loads(fil.read_text(encoding="utf-8")) if fil.exists() else None


def tom_rad(k: dict) -> dict:
    return {"plats": k["plats"], "namn": k["namn"] if k["samtycke"] else None, "uppgift": k["uppgift"] or None,
            "vald": False, "personvald": False, "avgick": None, "intradde": None, "ersattare": [],
            "styrelse": None, "au": None, "ordforande": [], "vice": [], "osakra": [], "ocksaPa": []}


def platser(listor: list) -> list:
    return [{**k, "lista": s["listnummer"]} for s in listor for k in s["kandidater"]]


def ocksa_pa(listor: list, index: dict) -> None:
    """Fyller `ocksaPa` för personer som står på flera av partiets valsedlar."""
    per_person = {}
    for p in platser(listor):
        if p["samtycke"]:
            per_person.setdefault(personnyckel(p), []).append((p["lista"], p["plats"]))
    for traffar in per_person.values():
        for lista, plats in traffar:
            index[(lista, plats)]["ocksaPa"] = [{"lista": a, "plats": b} for a, b in traffar if a != lista]


def efterfoljare(led: list, r: dict, nyckel: str):
    """Den som tog över (nyckel 'avgangsdatum') eller lämnade (nyckel 'invalsdatum') samma mandat samma dag."""
    motsatt = "invalsdatum" if nyckel == "avgangsdatum" else "avgangsdatum"
    for q in led:
        if q["parti"] == r["parti"] and q["mandat"] == r["mandat"] and q[motsatt] == r[nyckel] and q is not r:
            return q["namn"]
    return None


def satt_ledamot(rad: dict, r: dict, led: list) -> None:
    if r["invalsdatum"]:
        rad["intradde"] = {"datum": r["invalsdatum"], "efter": efterfoljare(led, r, "invalsdatum")}
    else:
        rad["vald"], rad["personvald"] = True, r["personvald"]
    if r["avgangsdatum"]:
        rad["avgick"] = {"datum": r["avgangsdatum"], "eftertradare": efterfoljare(led, r, "avgangsdatum")}


def koppla_alla(personer: list, alla: list, index: dict, satt) -> list:
    """Kopplar varje person, anropar satt(rad, person) och noterar osäkra kopplingar;
    svarar med de okopplade."""
    okopplade = []
    for p in personer:
        k = koppla(p["namn"], alla)
        if not k["sakerhet"]:
            okopplade.append({"namn": p["namn"], "skal": k["skal"], "som": p["som"]})
        for plats in k.get("platser", []):
            satt(index[plats], p)
            if k["sakerhet"] == "osäker":
                index[plats]["osakra"].append(f"{p['som']}: »{p['namn']}« i källan")
    return okopplade


def bygg_parti(p: dict, kalla: dict, ar: int) -> dict:
    kod, namn = PARTI[p["namn"]]
    index = {(s["listnummer"], k["plats"]): tom_rad(k) for s in p["listor"] for k in s["kandidater"]}
    alla, led = platser(p["listor"]), [r for r in kalla["led"] if r["parti"] == kod]
    okopplade = koppla_alla([{**r, "som": "ledamot i regionfullmäktige"} for r in led], alla, index,
                            lambda rad, r: satt_ledamot(rad, r, led))
    ers = [{**e, "som": f"ersättare {e['ordning']} i grupp {e['grupp']}"} for e in kalla["ers"] if e["parti"] == kod]
    okopplade += koppla_alla(ers, alla, index,
                             lambda rad, e: rad["ersattare"].append({"grupp": e["grupp"], "ordning": e["ordning"]}))
    if kalla["uppdrag"]:
        okopplade += satt_uppdrag(kalla["uppdrag"], kod, alla, index, koppla_alla)
    ocksa_pa(p["listor"], index)
    return {"kod": kod, "namn": namn, "mandat": sum(1 for r in led if not r["invalsdatum"]),
            "grupper": len({e["grupp"] for e in ers}), "okopplade": okopplade,
            "listor": [{"listnummer": s["listnummer"], "listnamn": s["listnamn"],
                        "rader": [index[(s["listnummer"], k["plats"])] for k in s["kandidater"]]} for s in p["listor"]]}


def bygg_val(ar: int) -> dict:
    kand, led, ers, upp = (las(f"{n}_{ar}.json") for n in ("kandidater", "ledamoter", "ersattare", "uppdrag"))
    kalla = {"led": led["ledamoter"], "ers": ers["ersattare"], "uppdrag": upp}
    mandat = {r["parti"] for r in led["ledamoter"]}
    partier = [bygg_parti(p, kalla, ar) for p in kand["partier"] if PARTI.get(p["namn"], ("",))[0] in mandat]
    partier.sort(key=lambda q: (-q["mandat"], q["namn"]))
    return {"ar": ar, "mandatperiod": PERIOD[ar], "uppdragStatus": "komplett" if upp else "ejBeslutat",
            "kallor": {"listor": kand["kalla"], "ledamoter": {"url": led["kalla"], "per": led["uppgift_per"]},
                       "ersattare": {"url": ers["kalla"], "per": ers["uppgift_per"]},
                       "uppdrag": [{k: b[k] for k in ("organ", "datum", "paragraf", "rubrik", "url", "sidor")}
                                   for b in (upp["beslut"] if upp else [])]},
            "partier": partier}


def main() -> None:
    ut = {"byggd": date.today().isoformat(), "val": [bygg_val(ar) for ar in VAL]}
    UT.write_text(json.dumps(ut, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    for v in ut["val"]:
        okopplade = [(p["kod"], o["namn"], o["som"], o["skal"]) for p in v["partier"] for o in p["okopplade"]]
        print(f"{v['ar']}: {[(p['kod'], p['mandat'], len(p['listor'])) for p in v['partier']]}; okopplade {okopplade}")


if __name__ == "__main__":
    main()
