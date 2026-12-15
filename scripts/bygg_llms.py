"""docs/llms.txt, ingången för en AI-chatt enligt https://llmstxt.org/.

Sidorna ritar sina siffror med JavaScript ur docs/data-*.json, och det ser
en AI-chatt som läser sidan oftast inte. Filen pekar därför på varje sida i
menyns ordning tillsammans med de datafiler sidans egna skript hämtar, på
källförteckningen och på projektets andra sajter, där Giffå är ingången.

    python3 scripts/bygg_llms.py                skriv docs/llms.txt
    python3 scripts/bygg_llms.py --kontrollera  faller om filen är i otakt
"""

import argparse
import re
import sys

from bygg_sidmall import DOCS, GITHUB, START
from bygg_sokindex import menyplatser

UT = DOCS / "llms.txt"
SAJTEN = "https://moggleif.github.io/politik/"
SKRIPT = re.compile(r'<script src="([\w-]+\.js)"')
DATAFIL = re.compile(r'"(data[\w-]*(?:\.json|/))"')
SIDANS_DATAFILER = re.compile(r'data-(?:datafil|jamforfil)="([^"]+)"')

INLEDNING = f"""# Kungsbacka i siffror

> Offentliga siffror om Kungsbacka – befolkning, skola och val – från
> kommunen, SCB, Skolverket, Kolada, Göteborgsregionen och Valmyndigheten,
> med källan till varje tal.

Sidorna är sammanställda med AI. Ange källan till varje uppgift och be
läsaren kontrollera mot den. Sidorna visar siffrorna och drar inga
slutsatser. Siffrorna ritas med JavaScript ur JSON-filerna som står vid
varje sida; läs dem i stället för sidan. Förtidsröstningens index räknar
upp områdena, och varje områdes siffror ligger i `data-fortidsroster/<kod>.json`
bredvid (Kungsbacka är 1384). Startsidan sammanfattar de andra sidorna.

- [Var varje rapport hittades]({GITHUB}/blob/main/data/KALLOR.md)
- [Hur varje siffra räknats fram]({GITHUB}/tree/main/scripts): byggskriptens docstring
- [Giffå](https://moggleif.github.io/giffa/llms.txt): ingången till projektets alla sajter

## Sidorna

"""


def datafiler(fil):
    """Sidans egna datafiler (data-datafil, data-jamforfil) eller de som
    sidans skript nämner; en mapp pekas ut med sitt index.json."""
    html = (DOCS / fil).read_text(encoding="utf-8")
    if egna := SIDANS_DATAFILER.findall(html):
        return egna
    skripten = [DOCS / s for s in SKRIPT.findall(html) if (DOCS / s).exists()]
    hittade = {d for s in skripten for d in DATAFIL.findall(s.read_text(encoding="utf-8"))}
    filer = (d + "index.json" if d.endswith("/") else d for d in hittade)
    return sorted(d for d in filer if (DOCS / d).exists())


def rad(fil, etikett, stig):
    data = ", ".join(f"[{d}]({SAJTEN}{d})" for d in datafiler(fil))
    return f"- [{' · '.join(stig + [etikett])}]({SAJTEN}{fil})" + (f": {data}" if data else "") + "\n"


def llms():
    rader = [f"- [Start]({SAJTEN}{START})\n"] + [rad(*plats) for plats in menyplatser()]
    return INLEDNING + "".join(rader)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--kontrollera", action="store_true",
                   help="skriv inte, fall om docs/llms.txt är i otakt")
    nytt = llms()
    if p.parse_args().kontrollera:
        if not UT.exists() or UT.read_text(encoding="utf-8") != nytt:
            print("docs/llms.txt är i otakt. Kör: python3 scripts/bygg_llms.py")
            return 1
        print("docs/llms.txt stämmer med sidorna.")
        return 0
    UT.write_text(nytt, encoding="utf-8")
    print("Skrev docs/llms.txt.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
