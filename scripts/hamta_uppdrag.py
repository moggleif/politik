"""Hämtar förtroendevaldas uppdrag ur kommunens register (Troman) och sparar
dem som de står – inga tolkningar.

Källa: https://kungsbacka.tromanpublik.se/ – kommunens register över
förtroendevalda, vanlig HTML, uppdateras varje natt. Registret visar bara
*nuläget*:

  * Varje organisation (kommunfullmäktige, kommunstyrelsen, utskott,
    nämnder, kommunalråd) har en sida med dem som sitter där nu, under den
    mandatperiod sidan anger. Perioden 2023-01-01 – 2026-12-31 är den som
    valdes efter valet 2022. Perioden efter valet 2026 finns inte i
    registret förrän fullmäktige valt den; en ögonblicksbild som tas före
    dess beskriver alltså fortfarande 2023–2026.
  * Varje person har en sida med sina nuvarande uppdrag (med start och
    slut) och en "Uppdragshistorik". Historiken innehåller i praktiken bara
    perioder som fullmäktigeledamot; avslutade poster i kommunstyrelse och
    nämnder ligger inte kvar. Det är en lucka i källan, inte i hämtningen,
    och den fylls för 2010–2018 ur fullmäktiges protokoll (se
    data/KALLOR.md).

Ändringar under mandatperioden (avgångna, inträdande ersättare) tas inte
ut särskilt: sidan visar den som sitter nu, och start- och slutdatum
sparas som källan anger dem.

Sparas i data/uppdrag/troman_<hämtdatum>.json:
  organisationer  en post per hämtad organisation med mandatperiod och
                  alla uppdragsrader (person-id, namn, parti, uppdrag,
                  ordningsnummer)
  personer        en post per person som förekommer, med uppdrag och
                  uppdragshistorik som sidan anger dem
  utelamnade      organisationer som finns i registret men inte hämtas
                  (bolag och stiftelser), så att luckan syns

Kontroller som avbryter hellre än sparar något som inte stämmer:
antalet rader i tabellen är det sidan själv anger ("(30 st)"), varje rad
har ett person-id, och kolumnrubrikerna är de vi väntar oss.

HTML-tolken ligger i `uppdrag_sida.py`.

Körs: python3 scripts/hamta_uppdrag.py
"""

import re
import sys
import time
from datetime import date
from html import unescape
from pathlib import Path

from filer import skriv_json
from hamtning import hamta_text
from uppdrag_sida import tolka

ROT = Path(__file__).resolve().parent.parent
UT = ROT / "data" / "uppdrag"
BAS = "https://kungsbacka.tromanpublik.se"
PAUS = 0.15   # sekunder mellan sidor; registret är kommunens, var snäll

# Organisationstyper på startsidan som hämtas. Bolag och stiftelser
# hämtas inte (det är ointressanta poster) men listas som utelämnade.
HAMTA_TYPER = {"Nämnder", "Utskott", "Övrigt"}
ORG_KOLUMNER = ["Efternamn", "Förnamn", "Parti", "Uppdrag", "Ordningsnummer"]


PERSONTABELLER = {
    ("Organisation", "Uppdrag", "Start", "Slut"):
        ("uppdrag", ["organisation", "uppdrag", "start", "slut"]),
    ("Organisation", "Uppdrag", "Parti", "Start", "Slut"):
        ("uppdragshistorik", ["organisation", "uppdrag", "parti", "start", "slut"]),
}


def id_ur(href: str, prefix: str) -> str:
    m = re.fullmatch(rf"(?:{re.escape(BAS)})?/{prefix}/([0-9a-f-]{{36}})", href or "")
    if not m:
        sys.exit(f"Väntade en adress /{prefix}/<id>, fick {href!r}")
    return m.group(1)


def organisationer_pa_startsidan(html: str) -> list:
    """[(typ, namn, id)] i den ordning startsidan visar dem. En typ är en
    länk till /organisationstyp/…, följd av organisationerna under den."""
    ut, typ = [], None
    for href, text in tolka(html).lankar:
        if (href or "").startswith("/organisationstyp/"):
            typ = text
        elif (href or "").startswith("/organisation/") and typ:
            ut.append((typ, text, id_ur(href, "organisation")))
    return ut


def uppdragsrad(rad: list) -> dict:
    efternamn, fornamn, parti, uppdrag, ordning = rad
    return {
        "person_id": id_ur(efternamn[1], "person"),
        "efternamn": efternamn[0],
        "fornamn": fornamn[0],
        "parti": parti[0] or None,
        "parti_id": id_ur(parti[1], "parti") if parti[1] else None,
        "uppdrag": uppdrag[0],
        "ordningsnummer": int(ordning[0]) if ordning[0].isdigit() else None,
    }


def uppdragsrader(tabell: dict, antal) -> list:
    """Tabellens rader; stannar om kolumnerna eller antalet inte stämmer."""
    rubrik = [t for t, _ in tabell["rader"][0]]
    if rubrik != ORG_KOLUMNER:
        sys.exit(f"Oväntade kolumner i organisationstabellen: {rubrik}")
    rader = [uppdragsrad(rad) for rad in tabell["rader"][1:]]
    if not antal or int(antal.group(1)) != len(rader):
        sys.exit(f"Sidan anger {antal.group(1) if antal else '?'} uppdrag "
                 f"men tabellen har {len(rader)} rader")
    return rader


def organisationssida(html: str) -> dict:
    perioder = re.findall(r"Mandatperiod:\s*</strong>\s*(\d{4}-\d\d-\d\d)\s*-\s*"
                          r"(\d{4}-\d\d-\d\d)?", html)
    tabell = next((t for t in tolka(html).tabeller if t["id"] == "engagementTable"), None)
    antal = re.search(r"Uppdrag\s*<small>\((\d+) st\)", html)
    if tabell is None:
        return {"mandatperiod": perioder[0] if perioder else None,
                "antal_enligt_sidan": int(antal.group(1)) if antal else 0,
                "uppdrag": []}
    rader = uppdragsrader(tabell, antal)
    return {"mandatperiod": list(perioder[0]) if perioder else None,
            "antal_enligt_sidan": int(antal.group(1)), "uppdrag": rader}


def personsida(html: str) -> dict:
    s = tolka(html)
    ut = {"namn": next((t for n, t in s.rubriker if n == "h1"), None),
          "uppdrag": [], "uppdragshistorik": []}
    for t in s.tabeller:
        rader = [[c for c, _ in r] for r in t["rader"]]
        falt = PERSONTABELLER.get(tuple(rader[0])) if rader else None
        if falt:
            ut[falt[0]] = [dict(zip(falt[1], r)) for r in rader[1:]]
    return ut


def hamta_organisationer(alla: list) -> tuple:
    """(organisationer, utelämnade) ur startsidans lista."""
    organisationer, utelamnade = [], []
    for typ, namn, oid in alla:
        if typ not in HAMTA_TYPER and namn != "Kommunfullmäktige":
            utelamnade.append({"typ": typ, "namn": namn, "id": oid})
            continue
        sida = organisationssida(hamta_text(f"{BAS}/organisation/{oid}"))
        time.sleep(PAUS)
        organisationer.append({"id": oid, "typ": typ, "namn": namn, **sida})
        print(f"{namn}: {len(sida['uppdrag'])} uppdrag, period {sida['mandatperiod']}")
    return organisationer, utelamnade


def hamta_personer(organisationer: list) -> dict:
    """Personsidorna för alla med uppdrag, i den ordning de först förekommer."""
    personer = {}
    for pid in dict.fromkeys(r["person_id"] for o in organisationer for r in o["uppdrag"]):
        personer[pid] = personsida(hamta_text(f"{BAS}/person/{pid}"))
        time.sleep(PAUS)
    return personer


def uppdaterad(start: str):
    m = re.search(r"Senast uppdaterad:\s*([\d-]+ [\d:]+)", unescape(start))
    return m.group(1) if m else None


def main() -> None:
    start = hamta_text(BAS + "/")
    alla = organisationer_pa_startsidan(start)
    if not alla:
        sys.exit("Hittade inga organisationer på startsidan – ändrad layout?")
    organisationer, utelamnade = hamta_organisationer(alla)
    personer = hamta_personer(organisationer)
    print(f"{len(personer)} personer, {len(utelamnade)} organisationer utelämnade")
    ut = {
        "kalla": BAS + "/",
        "hamtad": date.today().isoformat(),
        "uppdaterad_enligt_kallan": uppdaterad(start),
        "organisationer": organisationer,
        "personer": personer,
        "utelamnade": utelamnade,
    }
    UT.mkdir(parents=True, exist_ok=True)
    fil = UT / f"troman_{ut['hamtad']}.json"
    skriv_json(fil, ut)
    print("Skrev", fil.relative_to(ROT))


if __name__ == "__main__":
    main()
