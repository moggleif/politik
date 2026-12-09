#!/usr/bin/env python3
"""Räknar ut var Kungsbackas nya valdistrikt 2022 kom ifrån, ur
Valmyndighetens egna valdistriktskartor.

Bakgrunden är ett hål i den officiella mappningen. För övergångarna
2010 -> 2014, 2014 -> 2018 och 2022 -> 2026 talar Valmyndigheten om
vilket tidigare distrikt varje distrikt kommer ur, och 2014 -> 2018 till
och med med vikt (Tölö Landsbygd delas 47,1/52,9 mellan Tölö och
Björkris). Men i jamforelser-2018-och-2022-…xlsx står ursprungskolumnerna
tomma på exakt de rader där de skulle behövas: de elva distrikt som
ritades om, däribland de fyra som är helt nya. Filen svarar på frågan
"går det att jämföra?", inte på frågan "var kommer distriktet ifrån?".

Kartorna svarar på den andra frågan. Valmyndigheten publicerar
valdistriktens gränser för både 2018 och 2022, båda i SWEREF99 TM, så de
kan läggas ovanpå varandra:

  2018  2018_valgeografi_valdistrikt.zip   ESRI-shapefil, hela riket
  2022  valdistrikt-hallands-lan.zip       GeoJSON, ett län

Skriptet rastrerar varje nytt distrikt i punkter och slår upp vilket
2018-distrikt varje punkt låg i. Andelen punkter är andelen yta.

**Ytandel är inte väljarandel.** Punkterna vet ingenting om var
människor bor, så ett stort skogsområde väger lika tungt som ett
villakvarter. Talen används därför bara till att väga ihop en
*indikator* för de val distriktet inte fanns, aldrig till att påstå ett
valresultat, och sidan ritar indikatorn med streckad linje.

Metoden kontrollerar sig själv: de distrikt Valmyndigheten *har*
bedömt som jämförbara mellan 2018 och 2022 ska hamna på sig själva.
Gör de inte det stämmer inte kartorna, rastreringen eller koderna, och
skriptet avbryter hellre än att skriva en fil som ser rimlig ut.

Skriver:  data/valdistrikt/harkomst.json

Härkomsten ligger under data/valdistrikt/ och inte i något av valens
mappar: den är ren geografi och gäller därför lika i kommun-, region-
och riksdagsvalet.

Kartan läses i `harkomst_shapefil.py`, punkterna räknas i
`harkomst_geometri.py` och andelarna och kontrollen i `harkomst_rakning.py`.

Körs:  python3 scripts/hamta_harkomst.py
Tar en dryg minut: rastreringen är ren python, och 2018 års shapefil är
31 MB som läses i sin helhet för att komma åt Kungsbackas 43 distrikt.
"""

import json
import zipfile
from datetime import date
from io import BytesIO
from pathlib import Path

from filer import skriv_json
from harkomst_geometri import omslutande, yta
from harkomst_rakning import MINSTA_ANDEL, OVERGANG, kontrollera, rakna
from harkomst_shapefil import las_dbf, las_shp
from hamtning import hamta
from val import KOMMUN

ROT = Path(__file__).resolve().parent.parent
UT_MAPP = ROT / "data" / "valdistrikt"
UT = UT_MAPP / "harkomst.json"

KARTA_2018 = {
    "url": "https://historik.val.se/val/val2018/statistik/"
           "2018_valgeografi_valdistrikt.zip",
    "kalla": "Valmyndigheten, Valgeografi 2018: valdistrikt",
    "sidaUrl": "https://historik.val.se/val/val2018/statistik/index.html",
}
KARTA_2022 = {
    "url": "https://www.val.se/download/18.162047b519a91d053311a218/"
           "1662820377293/valdistrikt-hallands-lan.zip",
    "kalla": "Valmyndigheten, Valdistrikt 2022: Hallands län",
    "sidaUrl": "https://www.val.se/valresultat-och-statistik/statistik-och-data/"
               "radata-fran-val-2002-2022.html",
}

# ---------- Kartorna ----------

def distrikt_2018() -> list:
    z = zipfile.ZipFile(BytesIO(hamta(KARTA_2018["url"])))
    poster = las_dbf(z.read("alla_valdistrikt.dbf"))
    former = las_shp(z.read("alla_valdistrikt.shp"))
    ut = []
    for post, ringar in zip(poster, former):
        if post["KOM"] != KOMMUN or not ringar:
            continue
        ut.append({"kod": post["VD"], "namn": post["VD_NAMN"],
                   "ringar": ringar, "bbox": omslutande(ringar),
                   "yta": yta(ringar)})
    return ut


def distrikt_2022() -> list:
    z = zipfile.ZipFile(BytesIO(hamta(KARTA_2022["url"])))
    karta = json.loads(z.read(z.namelist()[0]))
    ut = []
    for f in karta["features"]:
        kod = f["properties"]["Lkfv"]
        if not kod.startswith(KOMMUN):
            continue
        g = f["geometry"]
        delar = ([g["coordinates"]] if g["type"] == "Polygon"
                 else g["coordinates"])
        ringar = [[(p[0], p[1]) for p in ring] for poly in delar for ring in poly]
        ut.append({"kod": kod, "namn": f["properties"]["Vdnamn"].strip(),
                   "ringar": ringar, "bbox": omslutande(ringar)})
    return ut


METOD = (
    "Andelen av det nya valdistriktets yta som 2018 låg i ett visst "
    "valdistrikt, uträknad genom att distriktet rastreras i punkter "
    "ur Valmyndighetens egna valdistriktskartor (båda i SWEREF99 TM). "
    "Ytandel är inte väljarandel: punkterna vet inte var människor "
    "bor. Talen används bara för att väga ihop en indikator för de "
    "val distriktet inte fanns."
)


def utan_officiellt_ursprung(alla: dict, jamforbarhet: dict) -> dict:
    """Bara de distrikt Valmyndigheten inte anger något ursprung för
    skrivs. Där de själva svarar är det deras svar som gäller, och en
    egen uträkning bredvid hade bara varit ännu ett tal att välja mellan."""
    officiellt = jamforbarhet.get("overgangar", {}).get(OVERGANG, {})
    return {kod: post for kod, post in alla.items()
            if not (officiellt.get(kod) or {}).get("foregaende")}


def utdata(kontroll: dict, distrikt: dict) -> dict:
    return {
        "overgang": OVERGANG,
        "kalla": {
            "kalla": f"{KARTA_2018['kalla']}; {KARTA_2022['kalla']}",
            "kallaUrl": KARTA_2018["url"],
            "kallaUrl2022": KARTA_2022["url"],
            "sidaUrl": KARTA_2022["sidaUrl"],
        },
        "metod": METOD,
        "kontroll": kontroll,
        "minstaAndel": MINSTA_ANDEL,
        "distrikt": distrikt,
        "hamtad": date.today().isoformat(),
    }


def rastrera_alla(jamforbarhet: dict) -> tuple:
    """(alla distrikts härkomst, kontrollen mot de jämförbara)."""
    print("Hämtar valdistriktskartorna …")
    gamla = distrikt_2018()
    nya = distrikt_2022()
    print(f"  2018: {len(gamla)} distrikt, 2022: {len(nya)} distrikt")
    print("Rastrerar …")
    alla = rakna(nya, gamla)
    kontroll = kontrollera(alla, jamforbarhet)
    print(f"  metoden kontrollerad mot {kontroll['jamforbaraDistrikt']} "
          f"jämförbara distrikt, lägsta egenträff "
          f"{kontroll['lagstaEgentraff']} % "
          f"({kontroll['lagstaEgentraffDistrikt']})")
    return alla, kontroll


def main() -> None:
    jamforbarhet = json.loads((UT_MAPP / "jamforbarhet.json").read_text(encoding="utf-8"))
    alla, kontroll = rastrera_alla(jamforbarhet)
    distrikt = utan_officiellt_ursprung(alla, jamforbarhet)
    UT.parent.mkdir(parents=True, exist_ok=True)
    skriv_json(UT, utdata(kontroll, distrikt), indrag=2)
    print(f"Skrev {UT.relative_to(ROT)}: {len(distrikt)} distrikt utan "
          "officiellt ursprung")
    for _, post in sorted(distrikt.items()):
        print(f"  {post['namn']}: " + ", ".join(
            f"{f['namn']} {f['andelAvNytt']} %" for f in post["fran"]))


if __name__ == "__main__":
    main()
