"""En PDF-sida som text, för testerna av extraheringsskripten.

Skripten läser sidorna med pdfplumber (linjerna i `edges`, orden ur
`extract_words` och texten ur `extract_text`) eller med pypdf (bara
`extract_text`). En Sida här svarar på samma frågor ur en sparad
JSON-fil i tests/fixtures/pdf/, så att tolkningen går att testa utan
PDF och utan att testet beror på hur pdfplumber läser filen.

Spara en sida ur en av rapporterna (sidnumret räknas från 0), med
pdfplumber eller, för skripten som läser med pypdf, bara texten:

    python3 tests/pdfsida.py docs/rapporter/<fil>.pdf <sida> <namn>
    python3 tests/pdfsida.py docs/rapporter/<fil>.pdf <sida> <namn> pypdf
"""

import json
import sys
from pathlib import Path

FIXTURER = Path(__file__).resolve().parent / "fixtures" / "pdf"


class Sida:
    def __init__(self, text="", edges=(), words=()):
        self.text = text
        self.edges = list(edges)
        self.words = list(words)

    def extract_text(self):
        return self.text

    def extract_words(self, extra_attrs=None):
        return self.words


class Pdf:
    def __init__(self, sidor):
        self.pages = sidor


def las(namn):
    """Sidan som sparats under namnet i tests/fixtures/pdf/."""
    return Sida(**json.loads((FIXTURER / f"{namn}.json").read_text(encoding="utf-8")))


def med_pdfplumber(sokvag, nummer):
    import pdfplumber
    with pdfplumber.open(sokvag) as pdf:
        sida = pdf.pages[nummer]
        return {
            "text": sida.extract_text() or "",
            "edges": [{"orientation": e["orientation"], "top": round(e["top"], 2),
                       "x0": round(e["x0"], 2), "x1": round(e["x1"], 2)}
                      for e in sida.edges],
            "words": [{"text": o["text"], "fontname": o["fontname"],
                       **{k: round(o[k], 2) for k in ("x0", "x1", "top")}}
                      for o in sida.extract_words(extra_attrs=["fontname"])],
        }


def med_pypdf(sokvag, nummer):
    import pypdf
    return {"text": pypdf.PdfReader(sokvag).pages[nummer].extract_text() or ""}


def spara(data, namn):
    FIXTURER.mkdir(parents=True, exist_ok=True)
    (FIXTURER / f"{namn}.json").write_text(
        json.dumps(data, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")


if __name__ == "__main__":
    las_med = med_pypdf if sys.argv[4:] == ["pypdf"] else med_pdfplumber
    spara(las_med(sys.argv[1], int(sys.argv[2])), sys.argv[3])
