"""Läsning och skrivning av JSON-filerna, gemensamt för byggskripten.

Skrivformatet är detsamma för alla genererade filer: UTF-8 utan
escapning av å, ä och ö, ett blanksteg per indragsnivå och en radbrytning
sist. Valresultatens filer har två blanksteg; det är argumentet `indrag`.
"""

import json
from pathlib import Path


def lasa_json(sokvag: Path):
    return json.loads(sokvag.read_text(encoding="utf-8"))


def skriv_json(sokvag: Path, innehall, indrag: int = 1) -> None:
    sokvag.write_text(json.dumps(innehall, ensure_ascii=False, indent=indrag) + "\n",
                      encoding="utf-8")
