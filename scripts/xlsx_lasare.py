"""Läser ett blad ur en Excel-fil (xlsx) med enbart standardbiblioteket
(zip + XML), åt skripten som hämtar ur Valmyndighetens öppna data, så att
inget extra beroende behövs.
"""

import sys
import xml.etree.ElementTree as ET
import zipfile
from io import BytesIO

NS = {
    "m": "http://schemas.openxmlformats.org/spreadsheetml/2006/main",
    "r": "http://schemas.openxmlformats.org/officeDocument/2006/relationships",
}


def blad_sokvag(z: zipfile.ZipFile, namn: str) -> str:
    rels = {r.get("Id"): r.get("Target")
            for r in ET.fromstring(z.read("xl/_rels/workbook.xml.rels"))}
    for s in ET.fromstring(z.read("xl/workbook.xml")).find("m:sheets", NS):
        if s.get("name") == namn:
            mal = rels[s.get(f"{{{NS['r']}}}id")]
            return mal.lstrip("/") if mal.startswith("/") else "xl/" + mal
    sys.exit(f"Bladet {namn!r} finns inte i filen")


def kolumnindex(referens: str):
    """Cellreferensen "D5" -> kolumnindex 3. None om referensen saknas."""
    if not referens:
        return None
    n = 0
    for tecken in referens:
        if not tecken.isalpha():
            break
        n = n * 26 + (ord(tecken.upper()) - 64)
    return n - 1 if n else None


def delade_strangar(z: zipfile.ZipFile) -> list:
    if "xl/sharedStrings.xml" not in z.namelist():
        return []
    return ["".join(t.text or "" for t in si.iter(f"{{{NS['m']}}}t"))
            for si in ET.fromstring(z.read("xl/sharedStrings.xml")).findall("m:si", NS)]


def har_varde(c) -> bool:
    return c.find("m:v", NS) is not None or c.get("t") == "inlineStr"


def cellvarde(c, strangar: list):
    v = c.find("m:v", NS)
    if v is not None:
        return strangar[int(v.text)] if c.get("t") == "s" else v.text
    return "".join(t.text or "" for t in c.iter(f"{{{NS['m']}}}t"))


def radens_celler(elem, strangar: list) -> list:
    """Raden med varje cell på den plats referensen anger."""
    celler = {}
    for i, c in enumerate(elem.findall("m:c", NS)):
        if har_varde(c):
            plats = kolumnindex(c.get("r"))
            celler[i if plats is None else plats] = cellvarde(c, strangar)
    return [celler.get(i) for i in range(max(celler) + 1)] if celler else []


def las_blad(raa: bytes, namn: str):
    """Raderna i ett blad som listor av strängar (None för tom cell).

    Tomma celler skrivs inte ut i xlsx-filens XML. Cellens plats måste
    därför läsas ur attributet r ("D5"), inte ur ordningen mellan
    <c>-elementen – annars glider kolumnerna åt vänster så fort en cell
    mitt i raden är tom. Det händer på riktigt: i Valmyndighetens fil
    2018_K_per_valdistrikt.xlsx saknar kommuner med en enda valkrets
    både VALKRETSKOD och VALKRETSNAMN, och varje partikolumn hamnar då
    två steg fel.

    Alla rader fylls ut till den längsta radens längd, så att ett
    kolumnindex från rubrikraden alltid går att slå upp.
    """
    z = zipfile.ZipFile(BytesIO(raa))
    strangar = delade_strangar(z)
    rader = []
    for _, elem in ET.iterparse(z.open(blad_sokvag(z, namn))):
        if elem.tag == f"{{{NS['m']}}}row":
            rader.append(radens_celler(elem, strangar))
            elem.clear()
    bredd = max((len(r) for r in rader), default=0)
    for rad in rader:
        rad.extend([None] * (bredd - len(rad)))
    return rader
