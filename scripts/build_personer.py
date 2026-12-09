"""Bygger en personfil för ett parti: varje person som förekommer på partiets
kandidatlistor eller i fullmäktiges valbeslut, med sina kandidaturer och
uppdrag per mandatperiod.

Indata (alla i data/, inget annat):
  kandidater/<år>.json         partiernas kandidatlistor (Valmyndigheten)
  uppdrag/<organ>_val_<datum>.json  valbeslut i fullmäktiges decemberprotokoll (kf)
                               och kommunstyrelsens första möte (ks)
  uppdrag/troman_<datum>.json  kommunens register – bara som bekräftelse
  uppdrag/narvaro.json         närvarolistor ur första protokollet med text
                               per organ och period – ersättningskälla för
                               perioder utan valbeslut (2011–2014, 2019–2022)

Det som sparas är det källorna säger, ihopparat på namn *inom partiet*:

  * Personen är nyckeln. Samma namn i samma parti i flera källor är samma
    person. Namnet jämförs utan versaler, accenter och bindestrechens
    skillnader ("Ermin Škorić" = "Ermin Skoric"); alla stavningar som
    förekommer sparas under `namnvarianter`.
  * Två personer med samma namn i samma parti går inte att skilja åt.
    Förekommer ett namn två gånger på samma kandidatlista, eller två
    gånger i samma roll i samma valbeslut, listas det under
    `tvetydiga_namn` i stället för att tyst slås ihop.
  * Troman bekräftar: `troman` anger registrets person-id och parti om
    namnet finns där *med samma parti*, annars `funnen: false`. Finns samma
    namn bara i ett annat parti sparas det som `annan_med_samma_namn` men
    räknas inte som bekräftelse. Ingen träff är inget fel – registret visar
    den som sitter nu.
  * Ingen tolkning av vad ett uppdrag "betyder": rubriken ur protokollet
    sparas ordagrant; `organisation` är rubriken med beslutsfrasen
    avskalad, och `null` när det inte går.

Perioder utan underlag syns i `perioder` med status "saknas" och en
anledning, i stället för att utebli. Kandidatlistor vars valbeslut inte
fattats än (2026) står med status "valbeslut ej fattat".

Körs: python3 scripts/build_personer.py [partinamn-i-kandidatfilen]
      (utan argument: alla partier i PARTIER)
"""

import sys
from datetime import date
from pathlib import Path

from filer import lasa_json, skriv_json
from personer_grund import VAL, Kallor, Parti, Personer, filnamn, nyckel
from personer_kallor import (bekrafta_troman, lagg_bekraftade, lagg_kandidaturer, lagg_narvaro,
                             lagg_valbeslut, markera_mandat)
from personer_kopplingar import tillampa_kopplingar, utan_parti

ROT = Path(__file__).resolve().parent.parent
DATA = ROT / "data"
UT = DATA / "personer"

# Partierna som suttit i fullmäktige 2011–2030 -> (kortnamn i protokollen,
# äldre förkortningar). Partier som aldrig fått mandat (Medborgerlig Samling,
# Alternativ för Sverige, Kungsbacka Framtidsparti, Kristna Värdepartiet)
# har ingen personfil; deras kandidatlistor ligger kvar i data/kandidater/.
# Liberalerna hette Folkpartiet (FP) före 2018/2019.
PARTIER = {
    "Moderaterna": ("M", ()),
    "Arbetarepartiet-Socialdemokraterna": ("S", ()),
    "Centerpartiet": ("C", ()),
    "Kristdemokraterna": ("KD", ()),
    "Liberalerna (tidigare Folkpartiet)": ("L", ("FP",)),
    "Miljöpartiet de gröna": ("MP", ()),
    "Sverigedemokraterna": ("SD", ()),
    "Vänsterpartiet": ("V", ()),
    "Kungsbackaborna": ("KB", ()),
}




def kandidatlistans_status(kandidater: dict, ar: int) -> str:
    if ar not in kandidater:
        return "saknas"
    gallrade = any(k["namn"] is None for q in kandidater[ar]["partier"]
                   for l in q["listor"] for k in l["kandidater"])
    return "finns utan namn" if gallrade else "finns"


def perioden(ar: int, kallor: Kallor) -> dict:
    period, datum, orsak = VAL[ar]
    beslut = bool(datum) and all(d in kallor.valbeslut for d in datum)
    return {
        "val": ar, "mandatperiod": period,
        "kandidatlista": kandidatlistans_status(kallor.kandidater, ar),
        "valbeslut": "finns" if beslut else "valbeslut ej fattat" if ar == 2026 else "saknas",
        "protokoll": datum,
        "narvarolista": sum(1 for q in (kallor.narvaro or {}).get("poster", [])
                            if q["period"] == period and q.get("datum")),
        "anledning": None if (ar in kallor.kandidater and beslut) else orsak}


def perioder(kallor: Kallor) -> list:
    """Varje mandatperiod med vad som finns, och varför det som saknas
    saknas."""
    return [perioden(ar, kallor) for ar in VAL]


def numrera(P: Personer) -> list:
    personer = sorted(P.perso.values(), key=lambda p: nyckel(p["namn"]))
    for i, p in enumerate(personer, 1):
        p["id"] = f"{P.parti.kort.lower()}-{i:03d}"
    return personer


def bygg(parti: Parti, kallor: Kallor) -> dict:
    P = Personer(parti)
    lagg_kandidaturer(P, kallor.kandidater)
    lagg_bekraftade(P, kallor.bekraftade, kallor.kandidater)
    lagg_valbeslut(P, kallor.valbeslut)
    lagg_narvaro(P, kallor.narvaro, kallor.valbeslut)
    markera_mandat(P, kallor.valda)
    bekrafta_troman(P, kallor.troman)
    return {
        "parti": parti.namn, "kortnamn": parti.kort, "aldre_kortnamn": list(parti.alias),
        "byggd": date.today().isoformat(),
        "kallor": {
            "kandidatlistor": "data/kandidater/<år>.json (Valmyndighetens valpresentation)",
            "valbeslut": "data/uppdrag/kf_val_<datum>.json (fullmäktiges protokoll)",
            "bekraftelse": "data/uppdrag/troman_<datum>.json (kommunens register, nuläget)"},
        "perioder": perioder(kallor),
        "tvetydiga_namn": P.tvetydiga,
        "ej_personer": P.ej_personer,
        "personer": numrera(P),
    }


def las_valbeslut() -> dict:
    valbeslut = {}
    for f in sorted((DATA / "uppdrag").glob("*_val_*.json")):
        organ, datum = f.stem.split("_val_")
        valbeslut[f"{organ}/{datum}"] = lasa_json(f)
    return valbeslut


def las_bekraftade() -> list:
    """Bekräftade platser ur matchningen, och de bestämda platserna i
    data/kopplingar_platser.json, som går före om samma plats finns i båda."""
    bek_fil = DATA / "matchning" / "bekraftade.json"
    bekraftade = lasa_json(bek_fil)["platser"] if bek_fil.exists() else []
    best_fil = DATA / "kopplingar_platser.json"
    if not best_fil.exists():
        return bekraftade
    bestamda = {(b["parti"], b["val"], b["plats"]): {
        "parti": b["parti"], "val": b["val"], "plats": b["plats"], "namn": b["namn"],
        "sakerhet": b.get("sakerhet", "bestämd"), "grund": "bestämd av uppdragsgivaren"}
        for b in lasa_json(best_fil)["platser"]}
    return ([b for b in bekraftade if (b["parti"], b["val"], b["plats"]) not in bestamda]
            + list(bestamda.values()))


def las_valda() -> dict:
    """{år: {(parti, listplats)}} ur ledamotsfilerna data/valda/<år>.json.
    Ersättarfilerna (ersattare_<år>.json) har en annan form och läses inte."""
    valda = {}
    for f in sorted((DATA / "valda").glob("[0-9]*.json")):
        d = lasa_json(f)
        valda[d["val"]] = {(r["parti"], r["listplats"]) for r in d["ledamoter"]}
    return valda


def las_kallor() -> Kallor:
    trom = sorted((DATA / "uppdrag").glob("troman_*.json"))
    if not trom:
        sys.exit("Ingen Troman-fil i data/uppdrag/ – kör hamta_uppdrag.py")
    narv_fil = DATA / "uppdrag" / "narvaro.json"
    return Kallor(
        kandidater={int(f.stem): lasa_json(f) for f in sorted((DATA / "kandidater").glob("*.json"))},
        valbeslut=las_valbeslut(), troman=lasa_json(trom[-1]),
        narvaro=lasa_json(narv_fil) if narv_fil.exists() else None,
        bekraftade=las_bekraftade(), valda=las_valda())


def rapportera(partinamn: str, ut: dict) -> None:
    pp = ut["personer"]
    print(f"{partinamn[:36]:36} {len(pp):4} personer, {sum(1 for p in pp if p['kandidaturer']):3} med kandidatur, "
          f"{sum(1 for p in pp if p['uppdrag']):3} med uppdrag, {sum(1 for p in pp if p['troman']['funnen']):3} i Troman, "
          f"{len(ut['tvetydiga_namn'])} tvetydiga")


def skriv_utan_parti(valbeslut: dict) -> None:
    saknar = utan_parti(valbeslut)
    skriv_json(UT / "_utan_parti.json", {
        "forklaring": "Poster i valbesluten där protokollet inte anger något parti.",
        "poster": saknar})
    print(f"Utan parti i protokollen: {len(saknar)} poster (data/personer/_utan_parti.json)")


def main(argv: list) -> None:
    kallor = las_kallor()
    partier = [argv[0]] if argv else list(PARTIER)
    UT.mkdir(parents=True, exist_ok=True)
    utdata = {PARTIER[n][0]: bygg(Parti(n, *PARTIER[n]), kallor) for n in partier}
    kopp_fil = DATA / "kopplingar.json"
    oavgjorda = tillampa_kopplingar(utdata, lasa_json(kopp_fil)) if kopp_fil.exists() else []
    for partinamn in partier:
        ut = utdata[PARTIER[partinamn][0]]
        skriv_json(UT / f"{filnamn(partinamn)}.json", ut)
        rapportera(partinamn, ut)
    if oavgjorda and not argv:
        print("Samma namn i flera partier utan beslut i data/kopplingar.json:", ", ".join(oavgjorda))
    if not argv:
        skriv_utan_parti(kallor.valbeslut)


if __name__ == "__main__":
    main(sys.argv[1:])
