"""Bygger docs/data-efter-valet.json: för varje val 2010–2026 och varje parti som
suttit i fullmäktige, partiets lista i nummerordning med vad varje plats blev
(fullmäktigeledamot, kommunstyrelsen, kommunstyrelsens arbetsutskott,
ordförande och vice ordförande i en nämnd).

Allt kommer ur data/ (ingenting hämtas här):
  data/kandidater/<år>.json     alla platser på partiets lista (plats, ålder, kön,
                                uppgift; namn för 2022 och 2026)
  data/valda/<år>.json          vilka listplatser som blev mandat i fullmäktige
  data/valda/ersattare_<år>.json  ersättarna i fullmäktige med listplats (bara 2022 och
                                2026; Valmyndigheten har inga ersättarfiler för äldre val)
  data/uppdrag/narvaro.json     datum för första protokollet med text per organ (visas
                                för perioder där uppdragen kommer ur närvarolistor)
  data/personer/<parti>.json    namn på platserna 2010–2018 (matchningen, med
                                säkerhetsgrad) och 2022/2026
  data/valdes_till/<år>.json    uppdrag per person (ur fullmäktiges beslut eller,
                                där beslut saknas, närvarolistor)
  data/styre.json               vilka partier som styrde (för sorteringen)

Raderna är listans platser i nummerordning. Per rad:
  vald          platsen blev ett mandat i fullmäktige
  kfErsattare   ersättarordningen i fullmäktige (1 = första ersättare) eller null;
                null betyder "inte ersättare" 2022/2026 och "okänt" för äldre val
  ort           orten ur Valmyndighetens uppgiftsrad (2014–2026), igenkänd mot
                ORTER; null där ingen ort står (hela 2010, och enstaka kandidater)
  ks, ksau      "ledamot" (även ordförande och vice), "ersättare" eller null.
                I perioder med närvarolistor betyder "ersättare" att personen
                tjänstgjorde som ersättare vid något av mötena
  ordforande    [{organ, senare}] – organ där personen var ordförande
  vice          [{organ, ordning, senare}] – organ där personen var vice
                ordförande (ordning "1:e", "2:e" eller "")
  senare        uppdraget syntes inte vid organets första möte (byte under
                perioden; bara i perioder där uppgifterna kommer ur närvarolistor)
  namnSakerhet  hur namnet är framtaget när Valmyndigheten gallrat det: "bestämd",
                "stark", "möjlig" (annars null)
Namn som saknas är null, aldrig ett tomt namn: "tomt är inte noll".
Uppdrag för personer vars plats på listan inte är känd ligger i `utanPlats`.

Per val finns `protokollDatum` {KS, KSAU}: datumet för det första protokollet
med text som närvarolistan kommer ur (bara perioder utan valbeslut), så att
läsaren ser hur långt in i perioden ögonblicksbilden är tagen.

Partierna sorteras i sidan: styrande först (data/styre.json), därefter efter
antal mandat.

Uppdragen skrivs i efter_valet_uppdrag.py, partierna och orterna står i
efter_valet_kandidat.py och ett partis rader byggs i efter_valet_parti.py.

Körs: python3 scripts/build_efter_valet.py
"""

from datetime import date
from pathlib import Path

from efter_valet_kandidat import PARTI_AB, PARTIER
from efter_valet_parti import Valet, partipost
from filer import lasa_json, skriv_json

ROT = Path(__file__).resolve().parent.parent
DATA = ROT / "data"
UT = ROT / "docs" / "data-efter-valet.json"

VAL = [2026, 2022, 2018, 2014, 2010]
PERIOD = {2010: "2011–2014", 2014: "2015–2018", 2018: "2019–2022", 2022: "2023–2026", 2026: "2027–2030"}
UPPDRAG_STATUS = {2022: "komplett", 2014: "komplett", 2018: "partiell", 2010: "partiell", 2026: "ejBeslutat"}
def las(sokvag: str):
    return lasa_json(DATA / sokvag)


def personer_per_plats() -> dict:
    """{(parti, val, plats): (namn, säkerhet)} ur personfilerna."""
    ut = {}
    for f in sorted((DATA / "personer").glob("*.json")):
        if f.name.startswith("_"):
            continue
        d = las(f"personer/{f.name}")
        for p in d["personer"]:
            for c in p["kandidaturer"]:
                sak = c.get("sakerhet") if c.get("kalla") != "Valmyndighetens kandidatlista" else None
                ut[(d["kortnamn"], c["val"], c["plats"])] = (p["namn"], sak)
    return ut


def forsta_ks_protokollen(period: str) -> dict:
    """{'KS': datum, 'KSAU': datum} för första protokollet med text i perioden, ur narvaro.json."""
    d = las("uppdrag/narvaro.json")
    ut = {}
    for p in d["poster"]:
        if p["period"] == period and p["slug"] in ("ks", "ks-au"):
            ut["KS" if p["slug"] == "ks" else "KSAU"] = p.get("datum")
    return ut


def las_om_finns(sokvag: str):
    return las(sokvag) if (DATA / sokvag).exists() else None


def uppdrag_per_plats(vt) -> tuple[dict, dict]:
    """Uppdragsfilens personer per (parti, plats), och de utan plats per parti."""
    per_plats, utan_plats = {}, {}
    for p in (vt["personer"] if vt else []):
        if p["listplats"] is None:
            utan_plats.setdefault(p["parti"], []).append(p)
        else:
            per_plats[(p["parti"], p["listplats"])] = p
    return per_plats, utan_plats


def las_valet(ar: int, personer: dict, st) -> tuple[Valet, dict, dict]:
    """Valet ur valda-, ersättar- och uppdragsfilerna; ger också uppdrags- och ersättarfilen."""
    vt = las_om_finns(f"valdes_till/{ar}.json")
    ers = las_om_finns(f"valda/ersattare_{ar}.json")
    per_plats, utan_plats = uppdrag_per_plats(vt)
    valet = Valet(ar, personer, las(f"valda/{ar}.json")["ledamoter"],
                  ersattare={(e["parti"], e["listplats"]): e["ordning"]
                             for e in (ers["ersattare"] if ers else [])},
                  uppdrag=per_plats, utan_plats=utan_plats,
                  styrande=st["partier"] if st else [])
    return valet, vt, ers


def partier(valet: Valet) -> list:
    """De kända partiernas poster, styrande först och sedan efter mandat."""
    kand = las(f"kandidater/{valet.ar}.json")
    ut = [partipost(valet, PARTI_AB.get(p["namn"]), p["listor"][0]["kandidater"])
          for p in kand["partier"] if PARTI_AB.get(p["namn"]) in PARTIER]
    return sorted(ut, key=lambda q: (not q["styrande"], -q["mandat"], q["namn"]))


def bygg_val(ar: int, personer: dict, styre: dict) -> dict:
    """Ett val: vilka som valdes, vilka uppdrag de fick och hur raderna skrivs."""
    period = PERIOD[ar]
    st = styre["perioder"].get(period)
    valet, vt, ers = las_valet(ar, personer, st)
    return {"ar": ar, "mandatperiod": period, "uppdragStatus": UPPDRAG_STATUS[ar],
            "styre": ({"partier": st["partier"], "kalla": st["kalla"], "url": st["url"],
                       "styrkt": st["styrkt"]} if st else None),
            "uppdragKalla": (vt["kalla"] if vt else None),
            "protokollDatum": (forsta_ks_protokollen(period) if UPPDRAG_STATUS[ar] == "partiell" else None),
            "ersattareKalla": ({"url": ers["kalla"], "uppgiftPer": ers["uppgift_per"]}
                               if ers else None),
            "partier": partier(valet)}


def main() -> None:
    personer = personer_per_plats()
    styre = las("styre.json")
    ut = {"byggd": date.today().isoformat(), "val": [bygg_val(ar, personer, styre) for ar in VAL]}
    skriv_json(UT, ut)
    for v in ut["val"]:
        n = sum(len(p["rader"]) for p in v["partier"])
        namn = sum(1 for p in v["partier"] for r in p["rader"] if r["namn"])
        print(f"{v['ar']}: {len(v['partier'])} partier, {n} platser, {namn} med namn, "
              f"{sum(1 for p in v['partier'] for r in p['rader'] if r['vald'])} valda; "
              f"ordning {[p['kod'] for p in v['partier']]}")


if __name__ == "__main__":
    main()
