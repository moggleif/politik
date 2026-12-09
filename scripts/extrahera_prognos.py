#!/usr/bin/env python3
"""Plockar ut total folkmängd per år ur en prognosrapport i PDF-format.

Kommunens rapporter redovisar totalprognosen i en tabell där åren står på
en rad och folkmängden på nästa ("Tabell 1 Folkmängd och folkökning..."),
eller i en förändringstabell med ett år per rad. Skriptet klarar båda
formerna och skriver ut ett färdigt JSON-utkast.

Siffrorna MÅSTE kontrolleras mot rapporten innan de används – layouten
skiljer sig mellan årgångar och textextraktion ur PDF är aldrig helt
tillförlitlig.

Körs:  python3 scripts/extrahera_prognos.py <rapport.pdf>
"""

import json
import re
import sys

try:
    import pypdf
except ImportError:
    sys.exit("Saknar pypdf. Installera med:  pip install pypdf")

# Rimlighetsintervall för Kungsbackas folkmängd; filtrerar bort årtal,
# sidnummer och andra tal som råkar stå i tabellerna.
MIN_FOLKMANGD = 50_000
MAX_FOLKMANGD = 200_000


def tal(s: str) -> int:
    return int(s.replace(" ", "").replace(" ", ""))


def rader_per_ar(text: str) -> dict:
    """Förändringstabell: '2026  86 424  656  735 ...' – ett år per rad.

    Vissa årgångar sätter en etikett före årtalet på den rad där prognosen
    tar vid ("Progn 2021 85 754 ..."), så ett inledande ord tillåts.
    """
    ut = {}
    monster = (
        r"^[ \t]*(?:[A-Za-zÅÄÖåäö.]+[ \t]+)?"
        r"(20\d\d)\s+(\d{2,3}(?:[  ]?\d{3}))\s+\d"
    )
    for m in re.finditer(monster, text, re.M):
        v = tal(m.group(2))
        if MIN_FOLKMANGD <= v <= MAX_FOLKMANGD:
            ut[m.group(1)] = v
    return ut


def folkmangder(rad: str) -> list:
    varden = [tal(v) for v in re.findall(r"\d{2,3}(?:[  ]?\d{3})", rad)]
    return [v for v in varden if MIN_FOLKMANGD <= v <= MAX_FOLKMANGD]


def folkmangdsrad(rader: list, i: int):
    """Raden med folkmängder bland de tre som följer på årsraden i, eller None."""
    return next((r for r in rader[i + 1:i + 4] if re.search(r"(?i)folkm[aä]ngd", r)), None)


def ar_rad_och_vardesrad(text: str) -> dict:
    """Tabell 1: en rad med årtal följd av en rad med folkmängder."""
    ut = {}
    rader = text.splitlines()
    for i, rad in enumerate(rader):
        ar = re.findall(r"\b(20\d\d)\b", rad)
        nasta = folkmangdsrad(rader, i) if len(ar) >= 3 else None
        varden = folkmangder(nasta) if nasta else []
        if nasta and len(varden) == len(ar):
            ut.update(dict(zip(ar, varden)))
    return ut


GRUPPTAL = re.compile(r"\d{1,2}[  ]?\d{3}|\d{3,5}")
ARSMONSTER = re.compile(r"(?i)^[ \t]*Ålder[ \t]+((?:20\d\d[ \t]+)+20\d\d)[ \t]*$", re.M)


def gruppens_serie(text: str, grupp: str) -> dict:
    """Gruppens rad ur en sida med tabellen "Antal per åldersgrupp", eller {}."""
    lag, hog = grupp.split("-")
    radmonster = re.compile(
        rf"^[ \t]*{lag}[ \t]*[-–][ \t]*{hog}[ \t]+([\d  ]{{10,}})$", re.M
    )
    m_ar, m_rad = ARSMONSTER.search(text), radmonster.search(text)
    if not (re.search(r"(?i)antal per ålder", text) and m_ar and m_rad):
        return {}
    ar = m_ar.group(1).split()
    varden = [tal(m.group(0)) for m in GRUPPTAL.finditer(m_rad.group(1))]
    return dict(zip(ar, varden)) if len(ar) == len(varden) else {}


def aldersgrupp(lasare, grupp: str) -> dict:
    """Läser en åldersgrupps rad ur bilagans tabell "Antal per åldersgrupp".

    Den tabellen används framför tabellerna i löptexten: den har en egen
    årsrubrik och dess kolumner summerar till totalprognosen. Första året
    är rapportens utfallsår.
    """
    serier = (gruppens_serie(sida.extract_text() or "", grupp) for sida in lasare.pages)
    return next((s for s in serier if s), {})


def aldersgrupper(lasare, grupper: list) -> dict:
    hittade = {}
    for g in grupper:
        serie = aldersgrupp(lasare, g)
        if serie:
            hittade[g] = serie
        else:
            print(
                f"# Hittade ingen rad för åldersgruppen {g}. Rapporten kan "
                "använda en annan indelning – kontrollera i PDF:en.",
                file=sys.stderr,
            )
    return hittade


def utkast(funna: dict, grupper: dict) -> dict:
    ut = {falt: None for falt in ("prognosAr", "rapportTitel", "publicerad", "kallaUrl",
                                  "arkivUrl", "lokalPdf", "sidhanvisning")}
    ut["prognos"] = dict(sorted(funna.items()))
    if grupper:
        ut["aldersgrupper"] = grupper
    return ut


def main() -> None:
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    pdf = sys.argv[1]
    lasare = pypdf.PdfReader(pdf)
    text = "\n".join((sida.extract_text() or "") for sida in lasare.pages)
    funna = ar_rad_och_vardesrad(text)
    funna.update(rader_per_ar(text))  # förändringstabellen täcker fler år
    if not funna:
        sys.exit(
            "Hittade ingen folkmängdstabell. Öppna rapporten och läs av "
            "siffrorna för hand – layouten skiljer sig mellan årgångar."
        )
    grupper = aldersgrupper(lasare, sys.argv[2:])  # t.ex. 16-19
    print(json.dumps(utkast(funna, grupper), ensure_ascii=False, indent=2))
    print(
        f"\n# {len(funna)} år funna ({min(funna)}–{max(funna)}) i {pdf}."
        "\n# Fyll i metadatafälten och KONTROLLERA siffrorna mot rapporten."
        "\n# Första året i varje serie är rapportens utfallsår, inte prognos.",
        file=sys.stderr,
    )


if __name__ == "__main__":
    main()
