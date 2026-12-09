"""Läser ur Region Hallands valbeslut vilka som valdes till regionstyrelsen,
dess arbetsutskott och utskott, och till ordförande och vice ordförande i
nämnderna, och sparar raderna som de står – utan koppling till valsedlarna.

Källor, mandatperioden 2023–2026 (valet 2022):

  Regionfullmäktige 2022-12-14 § 128, "Val till styrelse, nämnder och uppdrag för
  mandatperioden 2023-2026": fullmäktige utsåg ledamöter och ersättare "i
  enlighet med valberedningens förslag", och valförteckningen (2022-12-09) är
  bilagd protokollet på sidorna 18–39.
  Regionstyrelsen 2023-01-11 § 4, "Valärende 2023-2026 för Regionstyrelsen":
  styrelsen utsåg arbetsutskottet, utskotten och beredningen enligt
  valförteckningen "Valärenden för regionstyrelsen", som ligger i kallelsen
  (protokollet hänvisar till den men bifogar den inte).

PDF:erna hämtas från Region Hallands sajt (politik.regionhalland.se), läses
med pdfplumber och kastas; bara raderna sparas, med adress, sha256 och sidor.
Tolkningen av texten ligger i valforteckning.py.

Bara organen i ORGAN tas med: regionstyrelsen, dess arbetsutskott och
utskott, beredningen och nämnderna. Bolag, stiftelser, revisorer och
samverkansorgan utanför regionen tas inte med.

Kontroller som avbryter hellre än sparar något som inte stämmer: varje organ
finns exakt en gång, inga rader är otolkade, och antalet ledamöter och
ersättare är det förteckningen själv anger ("Antal ledamöter: 9 + 5"). De två
gemensamma nämnderna anger hela nämndens storlek (11 + 11), men förteckningen
tar bara upp regionens fem plus fem och en vice ordförande som kommunerna
nominerar; där kontrolleras 6 + 5.

Mandatperioden 2027–2030 väljs av regionfullmäktige 2026-12-09; läggs till
här när protokollet finns.

Skriver data/regionfullmaktige/uppdrag_<val>.json.
Körs: python3 scripts/extrahera_rf_uppdrag.py   (kräver pdfplumber)
"""

import hashlib
import io
import json
import sys
from pathlib import Path

import pdfplumber

from hamtning import hamta
from valforteckning import block_ur, raknade, rena_rader

ROT = Path(__file__).resolve().parent.parent
UT = ROT / "data" / "regionfullmaktige"
SAJT = "https://politik.regionhalland.se"
BESLUT = {2022: [
    {"organ": "Regionfullmäktige", "datum": "2022-12-14", "paragraf": 128, "sidor": [18, 39],
     "rubrik": "Val till styrelse, nämnder och uppdrag för mandatperioden 2023-2026",
     "url": SAJT + "/committees/regionfullmaktige/mote-2022-12-14/protocol/fullmaktige-protokoll-14-december-2022pdf"},
    {"organ": "Regionstyrelsen", "datum": "2023-01-11", "paragraf": 4, "sidor": [1, 10],
     "rubrik": "Valärende 2023-2026 för Regionstyrelsen (valförteckningen i kallelsen)",
     "url": SAJT + "/welcome-sv/namnder-styrelser/regionstyrelsen/mote-2023-01-11/agenda/valarenden-for-regionstyrelsenpdf"},
]}
PERIOD = {2022: "2023–2026"}
GEMENSAM = [6, 5]
# Förteckningens namn -> (kortnamn på sidan, slag, antal som ska finnas om det skiljer sig från förteckningens)
ORGAN = {
    "Regionstyrelse": ("Regionstyrelsen", "styrelse", None),
    "Regionstyrelsens arbetsutskott": ("Arbetsutskottet", "au", None),
    "Regionstyrelsens Hälso- och sjukvårdsutskott": ("Hälso- och sjukvårdsutskottet", "utskott", None),
    "Regionstyrelsens Tillväxtutskott": ("Tillväxtutskottet", "utskott", None),
    "Regionstyrelsens Beredning för social hållbarhet": ("Beredningen för social hållbarhet", "utskott", None),
    "Krisledningsnämnd": ("Krisledningsnämnden", "namnd", None),
    "Driftnämnden Hallands sjukhus": ("Hallands sjukhus", "namnd", None),
    "Driftnämnden ambulans, diagnostik och hälsa": ("Ambulans, diagnostik och hälsa", "namnd", None),
    "Driftnämnden närsjukvård": ("Närsjukvård", "namnd", None),
    "Driftnämnden psykiatri": ("Psykiatri", "namnd", None),
    "Driftnämnden regionservice": ("Regionservice", "namnd", None),
    "Driftnämnden kultur och skola": ("Kultur och skola", "namnd", None),
    "Driftnämnden Kollektivtrafik": ("Kollektivtrafik", "namnd", None),
    "Gemensamma nämnden för Hemsjukvård och Hjälpmedel, gemensam med länets kommuner":
        ("Hemsjukvård och hjälpmedel", "namnd", GEMENSAM),
    "Patientnämnden Halland, gemensam med länets kommuner": ("Patientnämnden", "namnd", GEMENSAM),
}


def sidtext(raa: bytes, sidor: list) -> str:
    with pdfplumber.open(io.BytesIO(raa)) as pdf:
        return "\n".join(pdf.pages[n].extract_text() or "" for n in range(sidor[0] - 1, sidor[1]))


def valda_organ(block: list) -> list:
    """Blocken för organen i ORGAN, kontrollerade mot förteckningens antal."""
    ut = []
    for b in block:
        if b["organ"] not in ORGAN:
            continue
        kort, slag, antal = ORGAN[b["organ"]]
        if b["ej_tolkade"] or raknade(b) != (antal or b["antal"]):
            sys.exit(f"{b['organ']}: {raknade(b)} rader mot {antal or b['antal']}, otolkat {b['ej_tolkade']}")
        ut.append({"organ": b["organ"], "kortnamn": kort, "slag": slag, "antal": raknade(b), "poster": b["poster"]})
    return ut


def ett_beslut(beslut: dict) -> dict:
    raa = hamta(beslut["url"] + "?downloadMode=open")
    organ = valda_organ(block_ur(rena_rader(sidtext(raa, beslut["sidor"]))))
    return {**beslut, "sha256": hashlib.sha256(raa).hexdigest(), "valda_organ": organ}


def main() -> None:
    for ar, beslut in BESLUT.items():
        ut = [ett_beslut(b) for b in beslut]
        hittade = [o["organ"] for b in ut for o in b["valda_organ"]]
        if sorted(hittade) != sorted(ORGAN):
            sys.exit(f"{ar}: organen {sorted(set(ORGAN) - set(hittade))} saknas eller förekommer flera gånger")
        (UT / f"uppdrag_{ar}.json").write_text(json.dumps(
            {"val": ar, "mandatperiod": PERIOD[ar], "beslut": ut}, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
        print(f"{ar}: {len(hittade)} organ, {sum(len(o['poster']) for b in ut for o in b['valda_organ'])} rader")


if __name__ == "__main__":
    main()
