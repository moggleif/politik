#!/usr/bin/env python3
"""Läser platserna per program ur nämndens utbudsbeslut.

Nämnden för Gymnasium & Arbetsmarknad fastställer varje höst hur många
platser kommunens två gymnasieskolor erbjuder på varje program inför
nästa läsår. Talen står i tjänsteskrivelsen i mötets handlingar;
protokollet återger dem inte, det belägger bara att beslutet fattades.

Handlingen har haft tre former, och skriptet klarar alla tre:

  bilaga-2024   "Utbudsplanering 25/26", nämnden 2024-11-20. En bifogad
                tabell per skola med fem talkolumner: organisationen för
                innevarande läsår, antalet elever i årskurs 1 i oktober,
                den planerade organisationen för nästa läsår, och hur
                många av platserna som är sökbara via
                introduktionsprogrammens programinriktade val respektive
                yrkesintroduktion. Ger alltså två läsår i ett dokument.

  tabell-2025   "Planerat utbud på gymnasieskolorna läsår 2026/2027",
                nämnden 2025-10-16. En tabell per skola med två
                talkolumner: antal platser, och varav sökbara via
                programinriktat val.

  lista-2026    "Planerat utbud ... läsår 2027/2028", nämnden 2026-09-17.
                Samma uppgift, men som punktlista i löptext.

Talen sitter i kolumner utan avgränsare i texten, så tabellformerna läses
ur ordens koordinater med rutnätet i pdftabell.py. Namnen skrivs av som
de står i handlingen; normaliseringen hör hemma i build_platser.py, av
samma skäl som på meritvärdessidan.

Tolkningen av cellerna är rena funktioner i utbud_celler.py,
utbud_tabell.py, utbud_bilaga.py och utbud_lista.py; här läses bara
PDF:en och utkastet skrivs.

Körs:  python3 scripts/extrahera_utbud.py docs/rapporter/utbud-2026-2027.pdf
Utskriften är ett JSON-utkast att spara som data/utbud/utbud_<år>.json
efter att källänkarna fyllts i.
"""

import argparse
import json
import re
import sys

try:
    import pdfplumber
except ImportError:
    sys.exit("Saknar pdfplumber. Installera med:  pip install pdfplumber")

from pdftabell import celler, kolumnlinjer, radlinjer
from utbud_bilaga import bilaga_2024, vald_kolumn
from utbud_lista import lista_2026
from utbud_tabell import tabell_2025

FYLL_I = ("beslutsdatum", "paragraf", "diarienummer", "arendenamn", "status",
          "kallaUrl")


def rutnat(sida):
    return celler(sida, kolumnlinjer(sida), radlinjer(sida))


def sidornas_text(pdf) -> str:
    return "\n".join((sida.extract_text() or "") for sida in pdf.pages)


def las_tabell_2025(pdf):
    return tabell_2025([rutnat(sida) for sida in pdf.pages]), "tabell-2025"


def las_bilaga_2024(pdf):
    rader, lasar = bilaga_2024([rutnat(sida) for sida in pdf.pages])
    return rader, "bilaga-2024", lasar


def las_lista_2026(pdf):
    return lista_2026(sidornas_text(pdf)), "lista-2026"


def las_handling(sokvag):
    """(rader, form, läsåren i handlingen) för den form handlingen har."""
    with pdfplumber.open(sokvag) as pdf:
        text = sidornas_text(pdf)
        if "Utbudsplanering inför läsåret" in text:
            return (*las_lista_2026(pdf), {})
        if "ÅK 1 elever" in text:
            return las_bilaga_2024(pdf)
        return (*las_tabell_2025(pdf), {})


def lasaret(text):
    m = re.search(r"(20\d\d)\s*[/–-]\s*(20\d\d)", text)
    return f"{m.group(1)}/{m.group(2)}" if m else None


def forsta_sidans_text(sokvag) -> str:
    with pdfplumber.open(sokvag) as pdf:
        return pdf.pages[0].extract_text() or ""


def utkast(args, lasning: tuple) -> dict:
    """Utkastet till data/utbud/ ur läsningens (rader, form, läsår)."""
    rader, form, lasar = lasning
    valt = args.lasar or lasar.get(args.kolumn) or lasaret(forsta_sidans_text(args.pdf))
    ut = {
        "lasar": valt,
        "antagningsar": int(valt.split("/")[0]) if valt else None,
        "form": form,
        **{falt: "FYLL I" for falt in FYLL_I},
        "lokalPdf": "rapporter/" + args.pdf.split("/")[-1],
        "utbildningar": rader,
    }
    if lasar:
        ut["lasarIHandlingen"] = lasar
    return ut


def argument():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("pdf")
    p.add_argument("--lasar", help="läsåret utbudet gäller, t.ex. 2026/2027")
    p.add_argument("--kolumn", choices=("innevarande", "planerad"), default="planerad",
                   help="vilket av bilagans två läsår som ska läsas (bara bilaga-2024)")
    return p.parse_args()


def main() -> None:
    args = argument()
    rader, form, lasar = las_handling(args.pdf)
    if not rader:
        sys.exit("Hittade ingen utbudstabell i handlingen.")
    if form == "bilaga-2024":
        rader = vald_kolumn(rader, args.kolumn)
    print(json.dumps(utkast(args, (rader, form, lasar)), ensure_ascii=False, indent=1))
    print(f"\n# {len(rader)} rader lästa ur {args.pdf} ({form}).", file=sys.stderr)


if __name__ == "__main__":
    main()
