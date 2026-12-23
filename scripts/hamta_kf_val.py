"""Läser ur kommunfullmäktiges protokoll vilka som valdes till nämnder och
styrelser inför en ny mandatperiod, och sparar dem som de står.

Källa: protokollen från fullmäktiges decembermöte efter valet, så som
arkivet https://moggleif.github.io/kungsbackakommun/kungsbacka.html
återger kommunens PDF-protokoll som text (varje protokollsida länkar till
kommunens egen PDF eller en Wayback-kopia). I protokollet har varje
valbeslut en paragraf med ledamöter, ersättare, ordförande och vice
ordförande, en person per rad med parti:

    § 173  Kommunstyrelsen 2015-01-01-2018-12-31   (2014-12-09)
    Ledamöter Hans Forsberg M
    Lisa Andersson M …
    Ordförande Hans Forsberg M

Det som sparas är raderna, inte en tolkning av dem: roll, namn, parti,
radens ordning inom rollen och paragrafen. Namn och parti kopplas till
Troman-id och kandidatlistor i ett senare steg.

Vad som *inte* finns i fullmäktiges protokoll:
  * Kommunstyrelsens arbetsutskott (KSAU). Kommunstyrelsen utser det själv
    ("val av utskott"), så det står i kommunstyrelsens protokoll.
  * Val som sker vid andra möten än det protokoll man ger skriptet.
Sådana beslut sparas inte här och listas som luckor i data/KALLOR.md.

Kontroller, som avbryter hellre än sparar något som inte stämmer:
  * varje valbeslut har minst en ledamot, ersättare eller revisor,
  * högst en ordförande per beslut,
  * rader som liknar en person men inte går att tolka hamnar under
    "ej_tolkade" i stället för att tyst försvinna.

Körs: python3 scripts/hamta_kf_val.py [organ/protokolldatum …]   (t.ex. kf/2022-12-06)
      (utan argument hämtas de kända decembermötena)
"""

import re
import sys
from html import unescape
from pathlib import Path

from filer import skriv_json
from hamtning import hamta_text

ROT = Path(__file__).resolve().parent.parent
UT = ROT / "data" / "uppdrag"
ARKIV = "https://moggleif.github.io/kungsbackakommun/kungsbacka/{organ}/{ar}/{datum}/protokoll.html"

# Decembermötena efter valen som finns i arkivet. 2018 saknas helt i
# arkivet (inga möten 2018), 2010 ligger före dess början (2013-08-13).
# organ/datum. Kommunstyrelsens första möte efter valet väljer
# kommunstyrelsens arbetsutskott (KSAU), som inte väljs av fullmäktige.
MOTEN = ["kf/2014-12-09", "kf/2022-12-06", "kf/2026-12-08", "ks/2015-01-20", "ks/2023-01-10"]

PARTIER = {"M", "S", "C", "L", "KD", "V", "MP", "SD", "KB", "FP"}

# Rollrubriker som inleder en lista. Längst först, så att "Vice
# ordförande" inte läses som "Ordförande".
ROLLER = [
    ("Styrelseledamöter", "styrelseledamot"),
    ("Styrelseledamot", "styrelseledamot"),
    ("Förste vice ordförande", "1:e vice ordförande"),
    ("Andre vice ordförande", "2:e vice ordförande"),
    ("Lekmannarevisorer", "lekmannarevisor"),
    ("Lekmannarevisor", "lekmannarevisor"),
    ("Partirepresentanter", "partirepresentant"),
    ("1:e v ordförande", "1:e vice ordförande"),
    ("2:e v ordförande", "2:e vice ordförande"),
    ("1:e vice ordförande", "1:e vice ordförande"),
    ("2:e vice ordförande", "2:e vice ordförande"),
    ("Vice ordförande", "vice ordförande"),
    ("Ordförande", "ordförande"),
    ("Ledamöter", "ledamot"),
    ("Ledamot", "ledamot"),
    ("Ersättare", "ersättare"),
    ("Suppleanter", "suppleant"),
    ("Suppleant", "suppleant"),
    ("Revisorer", "revisor"),
    ("Revisor", "revisor"),
]
STOPP = re.compile(r"^(Proposition|Beslutsgång|Beslutsunderlag|Beslutet skickas|"
                   r"Beslutsexpediering|Yrkande|Sammanfattning|Ordföranden |Kommunfullmäktiges |"
                   r"Valberedningens |Kommunfullmäktige beslutar)")
BRUS = re.compile(r"^(Justerare|Sida \d+|Kommunfullmäktige$|Datum$|\d{4}-\d\d-\d\d$|"
                  r"Kvalitet:|KUNGSBACKA KOMMUN)")
PARAGRAF = re.compile(r"^§ (\d+)(?: Dnr ([\w/:.-]+))?\s*$")
VALRUBRIK = re.compile(r"(?i)\bval\b|\d{4}-\d\d-\d\d\s*[-–]\s*\d{4}")
NAMN = re.compile(r"^[A-ZÅÄÖÉÜ][\wÅÄÖåäöéüáèçš'’.\-]*(?: [A-Za-zÅÄÖŠåäöéüáèçšć'’.\-]+){1,4}$")


def text_ur_html(html: str) -> str:
    html = re.sub(r"(?s)<(script|style|head).*?</\1>", "", html)
    text = unescape(re.sub(r"<[^>]+>", "", html))
    return "\n".join(" ".join(rad.split()) for rad in text.splitlines())


ROLLKOLON = re.compile(r"^((?:" + "|".join(re.escape(r) for r, _ in ROLLER) + r")):")


def rollrubrik(rad: str):
    """(rubrik, roll) för den rollrubrik raden inleds med, eller None."""
    return next(((r, roll) for r, roll in ROLLER if rad == r or rad.startswith(r + " ")), None)


def ar_tid(rest: str) -> bool:
    """En tidsangivelse efter rubriken: "Styrelse, från bolagsstämman 2015 …"."""
    return bool(re.search(r"\d{4}", rest)) or rest.startswith(",")


def roll_pa_rad(rad: str):
    """('ledamot', 'Hans Forsberg M') om raden inleds med en rollrubrik.

    Rubriken räknas bara som en roll om resten är ett namn, tomt, eller en
    tidsangivelse ("Styrelse, från bolagsstämman 2015 …"). Brödtext som
    råkar börja med ordet ("Ordförande Anders Ekström (M) prövar …") är
    ingen rolllista.
    """
    rad = ROLLKOLON.sub(r"\1", rad)
    traff = rollrubrik(rad)
    if traff is None:
        return None, rad
    rest = rad[len(traff[0]):].strip()
    if ar_tid(rest):
        return traff[1], ""
    if not rest or namn_och_parti(rest):
        return traff[1], rest
    return None, rad


def namn_och_parti(rad: str):
    """('Hans Forsberg', 'M') eller ('Daniel Hogner', None). None om raden
    inte ser ut som en person."""
    # Kommunstyrelsens protokoll skriver partiet inom parentes: "Hans Forsberg (M)".
    rad = re.sub(r" \(([A-Z]{1,2})\)$", r" \1", rad)
    if not NAMN.match(rad):
        return None
    delar = rad.split(" ")
    if delar[-1] in PARTIER:
        return " ".join(delar[:-1]), delar[-1]
    return rad, None


def ar_brus(rad: str) -> bool:
    return not rad or bool(BRUS.match(rad)) or rad.endswith(" fortsätter")


class Rollista:
    """Läser en paragrafs beslut rad för rad: en rollrubrik börjar en ny
    lista, en stopprad avslutar den, och varje rad däremellan är en person
    – eller, om den inte ser ut som en, en rad som inte gick att tolka."""

    def __init__(self):
        self.roll, self.ordning = None, 0
        self.poster, self.ejtolkade = [], []

    def las(self, rad: str) -> None:
        if ar_brus(rad):
            return
        ny, rest = roll_pa_rad(rad)
        if ny:
            self.roll, self.ordning, rad = ny, 0, rest
        elif STOPP.match(rad):
            self.roll = None
            return
        if rad and self.roll is not None:
            self.person(rad)

    def person(self, rad: str) -> None:
        np_ = namn_och_parti(rad)
        if np_ is None:
            self.ejtolkade.append({"roll": self.roll, "rad": rad})
            return
        self.ordning += 1
        self.poster.append({"roll": self.roll, "ordning": self.ordning,
                            "namn": np_[0], "parti": np_[1]})


def paragrafer(text: str):
    """Paragrafernas rader, från paragrafraden till nästa. Innehålls-
    förteckningen längst fram (paragrafrader utan ett "Beslut" efter sig)
    hoppas över."""
    rader = text.splitlines()
    starter = [i for i, r in enumerate(rader) if PARAGRAF.match(r)]
    for i, slut in zip(starter, starter[1:] + [len(rader)]):
        if "Beslut" in rader[i:slut]:
            yield rader[i:slut]


def beslut_ur(kropp: list):
    """Paragrafens valbeslut, eller None om den inte är ett."""
    m = PARAGRAF.match(kropp[0])
    beslut = kropp.index("Beslut")
    # Rubriken: raderna mellan paragrafraden och "Beslut".
    rubrik = " ".join(kropp[1:beslut]).strip()
    lista = Rollista()
    for rad in kropp[beslut + 1:]:
        lista.las(rad)
    if not (lista.poster and VALRUBRIK.search(rubrik)):
        return None
    return {"paragraf": int(m.group(1)), "dnr": m.group(2), "rubrik": rubrik,
            "poster": lista.poster, "ej_tolkade": lista.ejtolkade}


def valbeslut(text: str) -> list:
    """Alla paragrafer som innehåller rollistor."""
    return [b for b in map(beslut_ur, paragrafer(text)) if b]


def granska(datum: str, beslut: list) -> None:
    if not beslut:
        sys.exit(f"{datum}: hittade inga valbeslut – ändrad layout?")
    for b in beslut:
        roller = [p["roll"] for p in b["poster"]]
        if not set(roller) & {"ledamot", "ersättare", "revisor", "styrelseledamot", "suppleant"}:
            sys.exit(f"{datum} § {b['paragraf']}: inga ledamöter/ersättare")
        if roller.count("ordförande") > 1:
            sys.exit(f"{datum} § {b['paragraf']}: flera ordförande {b['rubrik']!r}")


def kalla_lank(html: str):
    m = re.search(r'href="([^"]+)"[^>]*>\s*källan', html)
    return m.group(1) if m else None


def hamta_protokoll(organ: str, datum: str) -> dict:
    url = ARKIV.format(organ=organ, ar=datum[:4], datum=datum)
    html = hamta_text(url)
    beslut = valbeslut(text_ur_html(html))
    granska(datum, beslut)
    return {"protokoll": {"organ": organ, "datum": datum, "arkiv": url,
                          "originalet": kalla_lank(html)},
            "beslut": beslut}


def main(argv: list) -> None:
    UT.mkdir(parents=True, exist_ok=True)
    for mote in argv or MOTEN:
        organ, datum = mote.split("/")
        ut = hamta_protokoll(organ, datum)
        fil = UT / f"{organ}_val_{datum}.json"
        skriv_json(fil, ut)
        antal = sum(len(b["poster"]) for b in ut["beslut"])
        ej = sum(len(b["ej_tolkade"]) for b in ut["beslut"])
        print(f"{organ} {datum}: {len(ut['beslut'])} beslut, {antal} poster, {ej} rader ej tolkade")


if __name__ == "__main__":
    main(sys.argv[1:])
