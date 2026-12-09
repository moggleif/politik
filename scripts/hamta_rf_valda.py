"""Hämtar ledamöterna och ersättarna i regionfullmäktige i Region Halland efter
valen 2022 och 2026, så som Valmyndigheten redovisar dem.

Källor (länkade från https://www.val.se/valresultat-och-statistik/riksdags--region--och-kommunval/nuvarande-och-avgangna-ledamoter):

  https://resultat.val.se/filer/val<år>/info/ledamoter_med_historik.csv
      en rad per ledamot: de ursprungligen valda (utan invalsdatum) och de
      som tagit över ett mandat under perioden (med invalsdatum), med
      avgångsdatum för den som lämnat. "Mandat (invalsordning)" är samma för
      den som avgick och den som tog över, så att bytet går att följa.
  https://resultat.val.se/filer/val<år>/info/ledamoter_och_ersattare_utokad.csv
      ersättarna, per ersättargrupp och i ersättarordning. Ett parti kan ha
      flera grupper (Moderaterna 2022 hade fyra, en per valsedel), och
      ordningen gäller inom gruppen.

Raderna för regionfullmäktige i Region Halland (valtyp RF, länskod 13) sparas
som de står, utan koppling till valsedlarna; den görs i bygget. Datumet i
filens första rad sparas som `uppgift_per`: filerna visar läget den dagen,
inte de ursprungligen utsedda ersättarna.

Kontroller som avbryter hellre än sparar något som inte stämmer:
  * raderna gäller "Regionfullmäktige i Region Halland",
  * de ursprungligen valda är 71, och varje partis mandat är 1..n,
  * varje plats i en ersättargrupp har ett enda namn.

Skriver data/regionfullmaktige/ledamoter_<år>.json och ersattare_<år>.json.
Körs: python3 scripts/hamta_rf_valda.py
"""

import csv
import io
import json
import re
import sys
from datetime import date
from pathlib import Path

from hamtning import hamta
from val import LAN

ROT = Path(__file__).resolve().parent.parent
UT = ROT / "data" / "regionfullmaktige"
VAL = (2022, 2026)
ORGAN = "Regionfullmäktige i Region Halland"
MANDAT = 71
BAS = "https://resultat.val.se/filer/val{ar}/info/{fil}.csv"


def tabell(raa: bytes) -> tuple:
    """(rader för regionfullmäktige som dict, uppgift_per) ur en av Valmyndighetens CSV-filer."""
    text = raa.decode("utf-8-sig", "replace").replace("\r\n", "\n").replace("\r", "\n")
    rader = list(csv.reader(io.StringIO(text), delimiter=";"))
    per = re.search(r"Valmyndigheten (\d{4}-\d\d-\d\d)", text[:200])
    i = next(n for n, r in enumerate(rader) if "Valtyp" in r)
    rubrik = rader[i]
    valda = [dict(zip(rubrik, r)) for r in rader[i + 1:] if r and r[0] == "RF" and r[2] == LAN]
    if {r["Val till"] for r in valda} != {ORGAN}:
        sys.exit(f"Oväntat organ: {sorted({r['Val till'] for r in valda})}")
    return valda, per.group(1) if per else None


def ledamot(r: dict) -> dict:
    return {"parti": r["Partiförkortning"], "mandat": int(r["Mandat (invalsordning)"]),
            "namn": f"{r['Ledamot förnamn']} {r['Ledamot efternamn']}".strip(),
            "kandidatnummer": r["Kandidatnummer ledamot"],
            "invalsdatum": r["Invalsdatum"][:10] or None, "avgangsdatum": r["Avgångsdatum"][:10] or None,
            "personvald": r["Personvald"].strip().lower() == "personvald",
            "alder": int(r["Ålder valdag"]) if r["Ålder valdag"].isdigit() else None, "kon": r["Kön"]}


def granska_ledamoter(ar: int, rader: list) -> None:
    ursprungliga = [r for r in rader if not r["invalsdatum"]]
    if len(ursprungliga) != MANDAT:
        sys.exit(f"{ar}: {len(ursprungliga)} ursprungligen valda, väntade {MANDAT}")
    per_parti = {}
    for r in ursprungliga:
        per_parti.setdefault(r["parti"], []).append(r["mandat"])
    for parti, mandat in per_parti.items():
        if sorted(mandat) != list(range(1, len(mandat) + 1)):
            sys.exit(f"{ar}: {parti} har mandaten {sorted(mandat)}, väntade 1..n")


def ersattare(rader: list) -> list:
    """En post per (parti, grupp, ordning): filen upprepar ersättarna för varje ledamot i gruppen."""
    ut = {}
    for r in rader:
        if not r["Namn ersättare"].strip():
            continue
        nyckel = (r["Partiförkortning"], int(r["Ersättargrupp"]), int(r["Ersättarordning"]))
        post = {"parti": nyckel[0], "grupp": nyckel[1], "ordning": nyckel[2], "namn": r["Namn ersättare"].strip(),
                "kandidatnummer": r["Kandidatnummer ersättare"]}
        if ut.setdefault(nyckel, post)["namn"] != post["namn"]:
            sys.exit(f"Två namn på samma ersättarplats {nyckel}: {ut[nyckel]['namn']}, {post['namn']}")
    return sorted(ut.values(), key=lambda e: (e["parti"], e["grupp"], e["ordning"]))


def spara(namn: str, innehall: dict) -> None:
    (UT / namn).write_text(json.dumps(innehall, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


def main() -> None:
    UT.mkdir(parents=True, exist_ok=True)
    for ar in VAL:
        url = BAS.format(ar=ar, fil="ledamoter_med_historik")
        rader, per = tabell(hamta(url))
        led = sorted((ledamot(r) for r in rader), key=lambda r: (r["parti"], r["mandat"], r["invalsdatum"] or ""))
        granska_ledamoter(ar, led)
        spara(f"ledamoter_{ar}.json", {"val": ar, "valtyp": "RF", "lan": LAN, "kalla": url,
                                       "hamtad": date.today().isoformat(), "uppgift_per": per, "ledamoter": led})
        url = BAS.format(ar=ar, fil="ledamoter_och_ersattare_utokad")
        rader, per = tabell(hamta(url))
        ers = ersattare(rader)
        spara(f"ersattare_{ar}.json", {"val": ar, "valtyp": "RF", "lan": LAN, "kalla": url,
                                       "hamtad": date.today().isoformat(), "uppgift_per": per,
                                       "observera": "Ersättarna vid uppgift_per, inte de ursprungligen utsedda.",
                                       "ersattare": ers})
        print(f"{ar}: {len(led)} ledamotsrader, {len(ers)} ersättare, uppgift per {per}")


if __name__ == "__main__":
    main()
