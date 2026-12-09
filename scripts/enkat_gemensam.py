"""Det som elevenkäternas två läsare delar: radformatet, talen och
mappningen till harmoniserade frågeområden.

Del av scripts/extrahera_enkater.py, som beskriver källorna.
"""

import csv
import hashlib
import json
import re
from collections import defaultdict
from pathlib import Path

ROT = Path(__file__).resolve().parent.parent
KATALOG = ROT / "data" / "enkater"
RAW = KATALOG / "raw"
REGISTER = KATALOG / "skolenheter_kungsbacka_skolverket.json"
MAPPNING = KATALOG / "mapping_fragomraden.csv"
UT = KATALOG / "clean" / "enkater.csv"
OMATCHADE = KATALOG / "clean" / "omatchade.csv"

KOLUMNER = [
    "källa", "år", "omgång", "nivå", "skolenhetskod", "skola_id",
    "skolnamn_vid_tillfället", "huvudman", "respondentgrupp", "årskurs",
    "frågeområde_original", "frågeområde_harmoniserat", "serie", "index_0_10",
    "index_original", "skala_original", "antal_svar", "svarsfrekvens",
    "frågesats", "kommentar", "källfil",
]

SKOLENKATEN = "Skolenkäten"
GR = "GR-enkäten"
RIKET_NAMN = "Samtliga deltagande skolor"
KOMMUN_RAD = "Kungsbacka kommun"



def tal(v):
    """Ett tal ur en cell, eller None. Skolinspektionens prickning ('-',
    '*') och GR:s tomma celler blir None – tomt är inte noll."""
    if v is None or isinstance(v, bool):
        return None
    if isinstance(v, (int, float)):
        return float(v)
    try:
        return float(str(v).strip().replace(",", ".").replace(" ", ""))
    except ValueError:
        return None


def fmt(x, dec=4):
    """Ett tal som kort text i CSV:en: heltal utan decimaler, annars högst
    `dec`, utan efterföljande nollor. Tomt för None."""
    if x is None:
        return ""
    s = f"{round(x, dec):.{dec}f}".rstrip("0").rstrip(".")
    return "0" if s in ("", "-0") else s


def kod_text(v):
    """Skolenhetskod som text ('11231816'), oavsett om cellen är heltal,
    flyttal eller text."""
    if v is None:
        return ""
    if isinstance(v, float) and v == int(v):
        v = int(v)
    return str(v).strip()


def normalisera(text):
    return re.sub(r"\s+", " ", str(text or "")).strip()


def omrade_utan_nummer(text):
    """'9. Trygghet' -> 'Trygghet'."""
    return re.sub(r"^\d+\.\s*", "", normalisera(text))


def frasatsmarke(fragor):
    """Kortkod över frågorna i ett frågeområde, i ordning. Gemener och
    enkla blanksteg så att en ändrad radbrytning inte räknas som en ny
    fråga; ett ändrat ord gör det."""
    underlag = "|".join(normalisera(f).lower() for f in fragor)
    return hashlib.sha1(underlag.encode("utf-8")).hexdigest()[:8]


def omgang_av(mapp):
    """'ht-2015' -> (2015, 'HT 2015'); '2021' -> (2021, '2021')."""
    m = re.fullmatch(r"(ht|vt)-(\d{4})", mapp)
    if m:
        return int(m.group(2)), f"{m.group(1).upper()} {m.group(2)}"
    if re.fullmatch(r"\d{4}", mapp):
        return int(mapp), mapp
    raise ValueError(f"okänd omgång: {mapp}")


def las_register(sokvag=REGISTER):
    with open(sokvag, encoding="utf-8") as f:
        return {r["kod"]: r for r in json.load(f)}


MAPPNINGSRUBRIK = ["källa", "respondentgrupp", "frågeområde_original", "från_år",
                   "till_år", "frågeområde_harmoniserat", "serie", "kommentar"]


def las_mappning(sokvag=MAPPNING):
    """{(källa, respondentgrupp, original): [(från_år, till_år, harmoniserat)]}"""
    kart = defaultdict(list)
    if not Path(sokvag).exists():
        return kart
    with open(sokvag, encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f):
            nyckel = (r["källa"], r["respondentgrupp"], normalisera(r["frågeområde_original"]).lower())
            kart[nyckel].append((int(r["från_år"]), int(r["till_år"]),
                                 r["frågeområde_harmoniserat"], r["serie"]))
    return kart


def harmonisera(post, kart):
    nyckel = (post["källa"], post["respondentgrupp"],
              normalisera(post["frågeområde_original"]).lower())
    for fran, till, harm, serie in kart.get(nyckel, []):
        if fran <= post["år"] <= till:
            return harm, serie or normalisera(post["frågeområde_original"])
    raise KeyError(nyckel + (post["år"],))
