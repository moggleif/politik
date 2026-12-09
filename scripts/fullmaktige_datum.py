"""Datum och längder ur titlarna och länktexterna i fullmäktiges källor.

Hör till build_fullmaktige.py, vars docstring säger att ett möte är ett
datum.
"""

import re

MANADER = {
    "januari": 1, "jan": 1, "februari": 2, "feb": 2, "mars": 3, "mar": 3,
    "april": 4, "apr": 4, "maj": 5, "juni": 6, "jun": 6, "juli": 7, "jul": 7,
    "augusti": 8, "aug": 8, "september": 9, "sep": 9, "sept": 9,
    "oktober": 10, "okt": 10, "november": 11, "nov": 11, "december": 12,
    "dec": 12,
}
DATUM = re.compile(r"(\d{1,2})\s+([A-Za-zåäöÅÄÖ]+)\.?\s+(\d{4})")
DAG_MANAD = re.compile(r"^(\d{1,2})\s+([A-Za-zåäöÅÄÖ]+)")


def datum(ar: int, manad: str, dag: int) -> str:
    m = MANADER.get(manad.lower())
    if m is None:
        raise SystemExit(f"Okänd månad: {manad!r}")
    return f"{ar:04d}-{m:02d}-{dag:02d}"


def datum_ur_text(text: str) -> str | None:
    """Första datumet i en text som "Kommunfullmäktige 7  mars 2023"
    eller "Streamades live 8 feb. 2022"."""
    m = DATUM.search(text)
    return datum(int(m.group(3)), m.group(2), int(m.group(1))) if m else None


def datum_ur_lank(rubrik: str, text: str) -> str:
    """Kommunens länktext ("13 juni - budetdebatt") under en årsrubrik."""
    m = DAG_MANAD.match(text)
    if not m or not re.fullmatch(r"\d{4}", rubrik):
        raise SystemExit(f"Kommunsidan: kan inte läsa ett datum ur {rubrik!r} / {text!r}")
    return datum(int(rubrik), m.group(2), int(m.group(1)))


def sekunder(langd: str) -> int:
    """"1:49:50" eller "49:50" som sekunder."""
    tal = [int(x) for x in langd.split(":")]
    while len(tal) < 3:
        tal.insert(0, 0)
    return tal[0] * 3600 + tal[1] * 60 + tal[2]
