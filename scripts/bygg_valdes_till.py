"""Kopplar personerna på valsedlarna till vad de valdes till efter valet:
kommunstyrelsen (KS), kommunstyrelsens arbetsutskott (KSAU), och ordförande
eller vice ordförande i en nämnd. Övriga poster (revisorer, bolag, stiftelser,
nämndledamöter) tas inte med.

Utgår från personfilerna (data/personer/<parti>.json: plats på valsedeln och om
platsen blev ett mandat i fullmäktige) och från protokollen:

  2026 (period 2027–2030)  fullmäktiges beslut 2026-12-08; KSAU väljs av KS
                           2027-01-12 och saknas tills dess
  2022 (period 2023–2026)  fullmäktiges beslut 2022-12-06 + KS 2023-01-10 (KSAU)
  2014 (period 2015–2018)  fullmäktiges beslut 2014-12-09 + KS 2015-01-20 (KSAU)
  2018 (period 2019–2022)  beslut saknas: närvarolistor ur första protokollet
                           med text per organ (data/uppdrag/narvaro.json)
  2010 (period 2011–2014)  samma, närvarolistor

Beslut anger vilka som valdes (ledamot, ersättare, ordförande, vice ordförande);
närvarolistor anger bara vem som satt vid ett möte (och titeln om den står
efter namnet), så de ger ordförande, vice ordförande och närvarande ledamöter.
Ersättare i KS och KSAU syns bara när de tjänstgjort vid något av mötena
(roll "ersättare", källa närvarolista); de ordinarie ersättarlistorna är okända. Varje uppdrag har `kalla` (beslut eller närvaro) och
datum, så att läsaren ser hur säkert det är.

En person som i protokollet inte går att knyta till en plats på valsedeln
(listplats okänd, t.ex. för att namnet saknas för det valet eller personen inte
stod på listan) hamnar ändå med, med `listplats: null`, och räknas i
`luckor`.

Skriver data/valdes_till/<val>.json. Körs: python3 scripts/bygg_valdes_till.py
"""

from collections import Counter
from datetime import date
from pathlib import Path

from filer import las_json, skriv_json
from personer_grund import nyckel
from valdes_till_kallor import beslutsrader, narvarorader

ROT = Path(__file__).resolve().parent.parent
DATA = ROT / "data"
UT = DATA / "valdes_till"

KALLOR = {
    2026: ("2027–2030", ["kf_val_2026-12-08"]),
    2022: ("2023–2026", ["kf_val_2022-12-06", "ks_val_2023-01-10"]),
    2018: ("2019–2022", []),
    2014: ("2015–2018", ["kf_val_2014-12-09", "ks_val_2015-01-20"]),
    2010: ("2011–2014", []),
}


def personnycklar(d: dict):
    """((parti, nyckel(namn)), person) för varje namnvariant och äldre kortnamn."""
    for p in d["personer"]:
        post = {**p, "kortnamn": d["kortnamn"]}
        for v in p["namnvarianter"]:
            for kort in [d["kortnamn"], *d.get("aldre_kortnamn", [])]:
                yield (kort, nyckel(v)), post


def las_personer() -> dict:
    """{(parti, nyckel(namn)): person} ur data/personer/*.json."""
    idx = {}
    for f in sorted((DATA / "personer").glob("*.json")):
        if not f.name.startswith("_"):
            idx.update(personnycklar(las_json(f)))
    return idx


def uppdrag_ur_beslut(filer: list) -> list:
    """[{parti, namn, organ, grupp, roll, kalla}] ur valbesluten."""
    return [rad for stam in filer
            for rad in beslutsrader(las_json(DATA / "uppdrag" / f"{stam}.json"))]


def uppdrag_ur_narvaro(period: str) -> list:
    """Närvarolistor: ordförande/vice (titel efter namnet), närvarande ledamöter och tjänstgörande
    ersättare i KS och KSAU, ur de (upp till) tolv första protokollen med text per organ. Samma person, organ och roll
    slås ihop med alla mötesdatum där den syns."""
    return narvarorader(las_json(DATA / "uppdrag" / "narvaro.json"), period)


def personpost(personer: dict, u: dict, p, ar: int) -> dict:
    """Personens post, knuten till personfilen när namnet finns där."""
    nyck = (p["kortnamn"], p["id"]) if p is not None else (u["parti"], nyckel(u["namn"]))
    post = personer.setdefault(nyck, {"parti": u["parti"], "namn": u["namn"],
                                      "person_id": p["id"] if p else None,
                                      "listplats": None, "vald": None, "uppdrag": []})
    k = [c for c in p["kandidaturer"] if c["val"] == ar] if p is not None else []
    if k:
        post["listplats"], post["vald"] = k[0]["plats"], k[0].get("vald")
    return post


def personer_med_uppdrag(uppdrag: list, idx: dict, ar: int) -> list:
    """En post per person, med varje uppdrag en gång, i partiets listordning."""
    personer = {}
    for u in uppdrag:
        post = personpost(personer, u, idx.get((u["parti"], nyckel(u["namn"]))), ar)
        rad = {"organ": u["organ"], "roll": u["roll"], "kalla": u["kalla"]}
        if rad not in post["uppdrag"]:
            post["uppdrag"].append(rad)
    return sorted(personer.values(),
                  key=lambda p: (p["parti"], p["listplats"] is None, p["listplats"] or 0, p["namn"]))


def luckor(lista: list) -> dict:
    return {
        "utan_listplats": [p["namn"] for p in lista if p["listplats"] is None],
        "inte_valda_i_fullmaktige": [p["namn"] for p in lista
                                     if p["listplats"] is not None and not p["vald"]],
    }


def bygg(ar: int, idx: dict) -> dict:
    period, filer = KALLOR[ar]
    uppdrag = uppdrag_ur_beslut(filer) if filer else uppdrag_ur_narvaro(period)
    lista = personer_med_uppdrag(uppdrag, idx, ar)
    return {"val": ar, "mandatperiod": period, "byggd": date.today().isoformat(),
            "kalla": "beslut" if filer else "närvarolistor (första protokollet med text per organ)",
            "personer": lista, "luckor": luckor(lista)}


def main() -> None:
    idx = las_personer()
    UT.mkdir(parents=True, exist_ok=True)
    for ar in KALLOR:
        d = bygg(ar, idx)
        skriv_json(UT / f"{ar}.json", d)
        p = d["personer"]
        roller = Counter(({"Kommunstyrelsen": "KS", "Kommunstyrelsens arbetsutskott": "KSAU"}.get(u["organ"], "nämnd"), u["roll"])
                         for x in p for u in x["uppdrag"])
        print(f"{ar} ({d['mandatperiod']}, {d['kalla'][:7]}): {len(p)} personer med uppdrag; "
              f"{sum(1 for x in p if x['listplats'] is not None)} med känd listplats, "
              f"{sum(1 for x in p if x['vald'])} av dem valda i fullmäktige; "
              f"utan listplats: {len(d['luckor']['utan_listplats'])}")
        print("   ", {f"{o} {r}": n for (o, r), n in sorted(roller.items())})


if __name__ == "__main__":
    main()
