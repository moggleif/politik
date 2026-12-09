"""Hämtar fullmäktiges närvarologg för ordinarie ledamöter ur första
fullmäktigeprotokoll med logg i varje mandatperiod: namn och parti för de 61
ledamöterna.

Källa: arkivet https://moggleif.github.io/kungsbackakommun/kungsbacka.html
(fullmäktiges protokoll som text). Protokollens logg heter "Närvarologg för
ordinarie ledamöter" (nyare) eller "Närvarolista för ordinarie ledamöter".

  2011–2014  2013-10-08   (arkivet saknar fullmäktige före 2013-08, och
                           protokollen 2013-08/09 saknar text)
  2015–2018  2014-11-11   första mötet efter valet
  2019–2022  2019-08-13   (hela 2018 saknas i arkivet; första protokollet med logg)
  2023–2026  2022-10-18   första mötet efter valet

Det är det första fullmäktigeprotokoll med logg som finns i arkivet för
perioden. Bara 2014-11-11 och 2022-10-18 är *första mötet efter valet* och
därmed de ursprungligen valda 61; i de andra två kan ledamöter redan ha
ersatts. Det sparas som `forsta_motet_efter_valet` så att den som använder
loggen kan skilja på "uttömmande lista över de valda" och "namn som fanns
i fullmäktige vid det mötet". Ledamöter vars parti saknas i systemet står med
parti `-` (2013); de kan inte föras till något parti.

Loggens ordning är inte en pålitlig nyckel till Valmyndighetens
mandatordning (2022 stämmer 52 av 61 platser, 2014 inte) och sparas bara
som ordning.

Kontroll: 61 ledamöter på första mötet; på de övriga 55–67 (ersättare som
ersatt någon kan ge några fler).

Loggen läses ur tabellerna "Ledamot / Logg" (`tabellloggen`) eller, i
nyare protokoll, ur den numrerade loggen (`numrerad_logg`).

Körs: python3 scripts/hamta_kf_logg.py
"""

import re
import sys
from collections import Counter
from datetime import date
from pathlib import Path

from filer import skriv_json
from hamta_kf_val import text_ur_html
from hamtning import hamta_text

ROT = Path(__file__).resolve().parent.parent
UT = ROT / "data" / "uppdrag"
ARKIV = "https://moggleif.github.io/kungsbackakommun/kungsbacka/kf/{ar}/{datum}/protokoll.html"
# (datum, mandatperiod, första mötet efter valet?, valdag)
MOTEN = [
    ("2013-10-08", "2011–2014", False, "2010-09-19"),
    ("2014-11-11", "2015–2018", True, "2014-09-14"),
    ("2019-08-13", "2019–2022", False, "2018-09-09"),
    ("2022-10-18", "2023–2026", True, "2022-09-11"),
]
LEDAMOT = re.compile(r"Ledamot\s*(?:\||\n)\s*Logg")
ERSATTARE = re.compile(r"Ersättare\s*(?:\||\n)\s*Logg|Närvaro(?:logg|lista) för ersättare|Närvaro(?:logg|lista) för ordinarie|Beslutsgång|^§ \d+", re.M)
LOGGRAD = re.compile(r"^(\*?\s*[A-ZÅÄÖ][^\n(]*?) \(([A-Z]{1,3}|-)\)(.*)$")
ERSATTER = re.compile(r"ersätter|autoers|\bers\.")
NUMRERAD = re.compile(r"^(\d+) ([A-ZÅÄÖ][^\n(]*?) \(([A-Z]{1,3})\)", re.M)
PARTIBYTE = {"FP": "L", "Kbabo": "KB"}


def ledamot(namn: str, parti: str) -> dict:
    return {"namn": namn, "parti": PARTIBYTE.get(parti, parti)}


def segment(text: str):
    """Varje tabell "Ledamot / Logg", till nästa "Ersättare / Logg" eller
    nästa loggrubrik (loggen kan fortsätta över flera sidor)."""
    for m in LEDAMOT.finditer(text):
        start = m.end()
        slut = ERSATTARE.search(text, start)
        yield text[start:slut.start() if slut else start + 9000]


def ur_rad(rad: str) -> dict | None:
    r = LOGGRAD.match(rad)
    if not r or ERSATTER.search(r.group(3)):
        return None
    namn = r.group(1).strip(" *")
    return None if namn.startswith("Närvaro") else ledamot(namn, r.group(2))


def tabellloggen(text: str) -> list:
    rader = (ur_rad(rad) for seg in segment(text) for rad in seg.splitlines())
    return [p for p in rader if p]


def numrerad_logg(text: str) -> list:
    """Nyare format (2022): "Närvarologg för ledamöter" med löpnummer 1–61 per rad."""
    i = text.find("Närvarologg för ledamöter")
    if i < 0:
        return []
    return [ledamot(r.group(2).strip(), r.group(3))
            for r in NUMRERAD.finditer(text[i:i + 6000]) if int(r.group(1)) <= 61]


def logg(text: str) -> list:
    return tabellloggen(text) or numrerad_logg(text)


def kontrollera(datum: str, forsta: bool, antal: int) -> None:
    if forsta and antal != 61:
        sys.exit(f"{datum}: {antal} ledamöter i loggen, väntade 61 (första mötet efter valet)")
    if not forsta and not 55 <= antal <= 67:
        sys.exit(f"{datum}: {antal} ledamöter i loggen, väntade 55–67")


def hamta_mote(datum: str, period: str, forsta: bool, valdag: str) -> None:
    url = ARKIV.format(ar=datum[:4], datum=datum)
    poster = logg(text_ur_html(hamta_text(url)))
    kontrollera(datum, forsta, len(poster))
    for i, p in enumerate(poster, 1):
        p["ordning"] = i
    dagar = (date.fromisoformat(datum) - date.fromisoformat(valdag)).days
    skriv_json(UT / f"kf_logg_{datum}.json", {
        "protokoll": url, "datum": datum, "mandatperiod": period,
        "forsta_motet_efter_valet": forsta, "dagar_efter_valdagen": dagar, "ledamoter": poster})
    per = Counter(p["parti"] for p in poster)
    print(datum, period, f"{dagar} dagar efter valet,", len(poster), "ledamöter", dict(sorted(per.items())))


def main() -> None:
    for mote in MOTEN:
        hamta_mote(*mote)


if __name__ == "__main__":
    main()
