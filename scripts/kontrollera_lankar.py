#!/usr/bin/env python3
"""Kontrollerar att webbplatsens interna referenser pekar på filer som finns.

Tre kontroller, alla utan nätverk:

  1. Varje relativ href/src i docs/*.html ska peka på en fil i docs/.
     En adress som börjar med / hör till en annan sajt på samma värd, som
     Giffås gemensamma meny under /giffa/, och kontrolleras inte här.
  2. Varje docs/data*.json och docs/data-*/*.json ska gå att läsa som JSON.
  3. Varje lokalPdf/lokalFil i data/**/*.json ska peka på en fil i docs/.

Körs:  python3 scripts/kontrollera_lankar.py
Avslutar med felkod och en lista över brutna referenser om något saknas.
"""

import json
import re
import sys
from pathlib import Path
from urllib.parse import urlparse

ROT = Path(__file__).resolve().parent.parent
DOCS = ROT / "docs"
LOKALA = ("lokalPdf", "lokalFil")


def ar_intern(url: str) -> bool:
    p = urlparse(url)
    return not p.scheme and not p.netloc and bool(p.path) and not p.path.startswith("/")


def sidans_fel(html: Path):
    """1. Relativa href/src som inte pekar på en fil i docs/."""
    for m in re.finditer(r'\b(?:href|src)="([^"]+)"', html.read_text(encoding="utf-8")):
        url = m.group(1)
        if ar_intern(url) and not (DOCS / urlparse(url).path).resolve().is_file():
            yield f"{html.name}: {url}"


def json_fel(datafil: Path):
    """2. En datafil som inte går att läsa som JSON."""
    try:
        json.loads(datafil.read_text(encoding="utf-8"))
    except ValueError as e:
        yield f"{datafil.name}: ogiltig JSON ({e})"


def barn(objekt):
    if isinstance(objekt, dict):
        return objekt.items()
    if isinstance(objekt, list):
        return ((None, v) for v in objekt)
    return ()


def leta_lokala(objekt, kalla: str):
    """3. lokalPdf/lokalFil på alla nivåer som inte pekar på en fil i docs/."""
    for nyckel, varde in barn(objekt):
        if nyckel in LOKALA and isinstance(varde, str):
            if not (DOCS / varde).is_file():
                yield f"{kalla}: {nyckel} -> {varde}"
        else:
            yield from leta_lokala(varde, kalla)


def alla_fel() -> list:
    fel = [f for html in sorted(DOCS.glob("*.html")) for f in sidans_fel(html)]
    datafiler = sorted(list(DOCS.glob("data*.json")) + list(DOCS.glob("data-*/*.json")))
    fel += [f for datafil in datafiler for f in json_fel(datafil)]
    return fel + [f for datafil in sorted((ROT / "data").rglob("*.json"))
                  for f in leta_lokala(json.loads(datafil.read_text(encoding="utf-8")),
                                       str(datafil.relative_to(ROT)))]


def main() -> None:
    fel = alla_fel()
    if fel:
        print(f"{len(fel)} brutna referenser:")
        for rad in fel:
            print("  " + rad)
        sys.exit(1)
    print("Alla interna referenser hittade sina filer.")


if __name__ == "__main__":
    main()
