#!/usr/bin/env python3
"""Läser meritvärdena för Kungsbackas gymnasieskolor ur GR:s antagningsrapport.

Göteborgsregionen (GR) sköter gymnasieantagningen för Kungsbacka och
publicerar efter varje slutantagning en PDF med två tal per utbildning:

  antagningspoäng   den sist antagna elevens meritvärde, alltså den gräns
                    som gällde för att komma in
  medelmeritvärde   medelvärdet av de antagna elevernas meritvärden

Rapporternas layout har bytt form tre gånger. Skriptet klarar alla tre:

  grupperad   2017–2024. En avdelning per kommun, raden inleds med
              "Skola,Utbildning" (eller "Utbildning,Skola" – samma tabell
              trycks två gånger, sorterad på olika sätt). Kolumnerna är
              prel/slut/reserv i par.
  platt-6     2025. En rad per utbildning med egna kolumner för kommun och
              skola, och bara slutantagningens två tal.
  platt-9     2026. Som ovan, men med både preliminär- och slutantagning.

Talen sitter i sina kolumner utan att raderna har någon avgränsare i
texten, så tabellen läses ur ordens koordinater: de vågräta linjerna i
PDF:en avgränsar raderna och kolumnernas x-lägen tas ur tabellhuvudet.

Att samma tabell trycks två gånger i de äldre rapporterna är en fördel:
skriptet läser båda och jämför. Skiljer sig talen åt flaggas raden.

Radernas tolkning ligger i antagning_rader.py och sammanfogningen av
rapportens två sorteringar i antagning_sammanfoga.py; här läses bara
PDF:en och utkastet skrivs.

Körs:  python3 scripts/extrahera_antagning.py <rapport.pdf> [--ar 2022]
Utskriften är ett JSON-utkast att spara som data/antagning/antagning_<år>.json
efter att källänkarna fyllts i.
"""

import argparse
import collections
import json
import re
import sys

try:
    import pdfplumber
except ImportError:
    sys.exit("Saknar pdfplumber. Installera med:  pip install pdfplumber")

from antagning_rader import KODER, SKOLOR, grupperad_rad, platt_rad
from antagning_sammanfoga import sammanfoga
from pdftabell import celler, radlinjer, slaihop

PLATTA_RUBRIKER = ("Lägeskommun", "Gymnasieskola", "Program", "Inriktning")
ARTAL = re.compile(r"(?:[Ss]lutantagning\w*|[Aa]ntagningsår)[^\n]{0,25}?(20\d\d)")


def kolumner_grupperad(sida):
    """Kolumnerna syns som upprepade vågräta streck – ett per cell och rad."""
    antal = collections.Counter((round(e["x0"]), round(e["x1"]))
                                for e in sida.edges if e["orientation"] == "h")
    segment = [k for k, v in antal.items() if v >= 3]
    return slaihop({s[0] for s in segment} | {s[1] for s in segment})


def kolumner_ur_rubriken(ord_, topp):
    """Kolumngränserna ur rubrikradens ord, när linjerna saknas (2025)."""
    # Bara rubrikraden – samma ord förekommer även i skolnamn längre ned.
    xg = slaihop([o["x0"] for o in ord_
                  if o["text"] in PLATTA_RUBRIKER and abs(o["top"] - topp) < 3])
    # Talkolumnerna är högerställda, så deras vänsterkant tas ur rubriken.
    tal_ = slaihop([o["x0"] for o in ord_
                    if o["text"].startswith(("Antagningspoäng", "Medelmeritvärde"))
                    and o["top"] < topp + 30 and o["x0"] > xg[-1]], tol=20)
    return xg + tal_


def kolumner_platt(sida):
    lodrat = slaihop([e["x0"] for e in sida.edges if e["orientation"] == "v"])
    if len(lodrat) >= 6:                      # 2026 har utritade kolumnlinjer
        return [round(x) for x in lodrat] + [10_000]
    ord_ = sida.extract_words()
    lage = [o for o in ord_ if o["text"] == "Lägeskommun"]
    if not lage:
        return None
    return [round(x) for x in kolumner_ur_rubriken(ord_, lage[0]["top"])] + [10_000]


def sidornas_rader(pdf, kolumner):
    """Rutnätet på varje sida som nämner skolorna och har kolumner."""
    for sida in pdf.pages:
        if not any(s in (sida.extract_text() or "") for s in SKOLOR):
            continue
        xg = kolumner(sida)
        if xg:
            yield from celler(sida, xg, radlinjer(sida))


def las_grupperad(pdf):
    def kolumner(sida):
        xg = kolumner_grupperad(sida)
        return xg if len(xg) >= 6 else None
    return filter(None, map(grupperad_rad, sidornas_rader(pdf, kolumner)))


def las_platt(pdf, i_poang, i_medel):
    return filter(None, (platt_rad(rad, (i_poang, i_medel))
                         for rad in sidornas_rader(pdf, kolumner_platt)))


def las_rapport(sokvag):
    with pdfplumber.open(sokvag) as pdf:
        forsta = " ".join((s.extract_text() or "") for s in pdf.pages[:2])
        if "Lägeskommun" in forsta:
            # 2026 redovisar både preliminär- och slutantagning, 2025 bara slut
            kolumnpar = (2, 3) if "prel" in forsta else (0, 1)
            rader = list(las_platt(pdf, *kolumnpar))
            layout = "platt-9" if kolumnpar == (2, 3) else "platt-6"
        else:
            rader = list(las_grupperad(pdf))
            layout = "grupperad"
    artal = ARTAL.search(forsta)
    return rader, layout, int(artal.group(1)) if artal else None


def utkast(artal: int, layout: str, utbildningar: list) -> dict:
    return {
        "ar": artal,
        "omgang": "slutantagning",
        "rapportTitel": f"Antagningspoäng och medelvärde, slutantagningen {artal}",
        "kallaUrl": "FYLL I",
        "arkivUrl": None,
        "lokalPdf": f"rapporter/antagning-slutantagning-{artal}.pdf",
        "layout": layout,
        "koder": KODER,
        "utbildningar": utbildningar,
    }


def argument():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("pdf")
    p.add_argument("--ar", type=int, help="antagningsår, om det inte kan läsas ur filen")
    return p.parse_args()


def main() -> None:
    args = argument()
    rader, layout, artal = las_rapport(args.pdf)
    artal = args.ar or artal
    if artal is None:
        sys.exit("Kunde inte läsa antagningsåret ur rapporten – ange det med --ar")
    sammanslaget, avvikande = sammanfoga(rader, layout != "grupperad")
    for skola, utbildning, falt, a, b in avvikande:
        print(f"# VARNING: {skola}, {utbildning}: {falt} läses som {a} och {b}",
              file=sys.stderr)
    utbildningar = [{"skola": skola, "utbildning": utbildning, **varden}
                    for (skola, utbildning), varden in sorted(sammanslaget.items())]
    print(json.dumps(utkast(artal, layout, utbildningar), ensure_ascii=False, indent=1))
    print(f"\n# {len(utbildningar)} utbildningar lästa ur {args.pdf} ({layout}).",
          file=sys.stderr)


if __name__ == "__main__":
    main()
