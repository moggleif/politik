#!/usr/bin/env python3
"""Hämtar valresultatet per valdistrikt i Kungsbacka ur Valmyndighetens
öppna data – tre val och fem valår, femton filer i fem olika format.

Samma valdistrikt röstar i tre val samma dag: till kommunfullmäktige (K),
till regionfullmäktige (L i de äldre filerna, RF i de nyare) och till
riksdagen (R respektive RD). Valmyndigheten publicerar dem i var sin fil
med i stort sett samma innehåll, och skriptet skriver om dem till en
gemensam form i data/<valets mapp>/<år>.json:

  kommunval    2010  slutligt_valresultat_valdistrikt_K_antal.skv
  regionval    2010  slutligt_valresultat_valdistrikt_L.skv
  riksdagsval  2010  slutligt_valresultat_valdistrikt_R.skv
  kommunval    2014  2014_kommunval_per_valdistrikt.skv
  regionval    2014  2014_landstingsval_per_valdistrikt.skv
  riksdagsval  2014  2014_riksdagsval_per_valdistrikt.skv
  …2018        xlsx, ett blad per val ("K antal", "L antal", "R antal")
  …2022        xlsx i lång form, ett blad per val (roster_KF/RF/RD)
  …2026        zip med JSON, en fil per val

Alla femton säger samma sak: hur många röster varje parti fick i varje
valdistrikt, plus blanka, ogiltiga, röstande och röstberättigade. Vad som
skiljer dem åt är bara layouten, och den ligger i tabellen KALLOR i
valhamtning_kallor.py –
en post per val och år, med kolumnernas platser och namn. Läsarna själva
är tre: bred form (en kolumn per parti), lång form (en rad per parti) och
2026 års JSON.

**Avsteg från hur förtidsrösterna sparas.** Där ligger Valmyndighetens
rikstäckande filer orörda i data/, för de är små. Här är riksfilerna
tillsammans över 100 MB – riksdagsvalet 2022 är ensamt 16 MB, och 2026
års riksdagsfil täcker alla 6 626 valdistrikt i landet – för att komma åt
Kungsbackas dryga fyrtio rader per val. Filerna strömmas därför i minnet
och bara Kungsbackas rader sparas, ordagrant som de står i källan och
utan några framräknade tal. För att det ändå ska gå att räkna efter
sparas exakt vilken fil och vilket blad raderna kommer ur, och hur många
rader källan hade totalt (`raderIKallan`) – byts källan ut märks det.

Varje år kontrolleras dessutom mot sig självt: summan av partiernas
röster måste bli källans egen siffra för giltiga röster, och giltiga
plus blanka plus ogiltiga måste bli antalet röstande. Stämmer det inte
avbryts hämtningen.

Jämförbarheten mellan valen hämtas också, till
data/valdistrikt/jamforbarhet.json. Den ligger för sig och inte i något
av valens mappar, för den handlar om valdistrikten och inte om vad som
stod på valsedeln: distrikten ritas om mellan valen, och Valmyndigheten
publicerar själv sin bedömning av vilka distrikt som går att jämföra:

  2010 -> 2014  ingen fil behövs: alla 41 distrikt har samma kod och
                samma namn båda åren, vilket skriptet kontrollerar
  2014 -> 2018  mappning_2014_2018.zip, viktad (13840102 delas 62/38)
  2018 -> 2022  jamforelser-2018-och-2022-…xlsx
  2022 -> 2026  ligger inbyggd i 2026 års JSON, som
                valdistriktskodForegaendeVal och statusJamforelse

Att bedömningen är gemensam för de tre valen är inget antagande utan
kontrolleras: de två övergångar som räknas fram ur resultatfilerna
(2010 -> 2014 och 2022 -> 2026) jämförs mot den sparade filen, och
skiljer de sig avbryts hämtningen.

Den bedömningen är strängare än namnen antyder: elva Kungsbackadistrikt
underkänns 2018 -> 2022 trots att sju av dem heter precis likadant. Att
matcha på namn hade alltså ritat en obruten kurva tvärs över en
distriktsändring. Därför används Valmyndighetens bedömning och aldrig
namnen.

Körs:  python3 scripts/hamta_valresultat.py                 (alla valen)
       python3 scripts/hamta_valresultat.py --val riksdag   (ett val)
       python3 scripts/hamta_valresultat.py --ar 2026       (ett år)
"""

import argparse
from datetime import date
from pathlib import Path

from hamtning import hamta
from valen import AR, VALEN
from valhamtning_2026 import hamta_2026, las_2026, rostfordelningen
from valhamtning_bred import las_bred
from valhamtning_form import granska, skriv
from valhamtning_jamforbarhet import hamta_jamforbarhet
from valhamtning_kallor import KALLOR, sida_for
from valhamtning_lang import las_lang

ROT = Path(__file__).resolve().parent.parent
DELAT = ROT / "data" / "valdistrikt"

LASARE = {"bred": las_bred, "lang": las_lang, "json2026": las_2026}


def kallfilen(val: dict, kalla: dict) -> bytes:
    """Rådatat för ett år. 2026 väljer räkning, och adressen och
    räkningstillfället skrivs då in i kalla."""
    if kalla["ar"] != 2026:
        return hamta(kalla["url"])
    raa, kalla["url"], rakning = hamta_2026(val)
    kalla["rakningstillfalle"] = rakning
    print(f"  {rakning} räkning: {kalla['url']}")
    return raa


def arets_fil(val: dict, kalla: dict, distrikt: list) -> dict:
    data = {
        "val": val["namn"],
        "ar": kalla["ar"],
        "kalla": kalla["kalla"], "kallaUrl": kalla["url"],
        "sidaUrl": sida_for(kalla["ar"]),
        "hamtad": date.today().isoformat(),
        "raderIKallan": kalla["raderIKallan"],
        "distrikt": distrikt,
    }
    for falt in ("blad", "rakningstillfalle"):
        if kalla.get(falt):
            data[falt] = kalla[falt]
    return data


def hamta_aret(valnyckel: str, ar: int) -> tuple:
    """Hämtar, läser, granskar och skriver ett år. Returnerar distrikten
    och, för 2026, den råa JSON:en som jämförbarheten läses ur."""
    val = VALEN[valnyckel]
    kalla = dict(KALLOR[valnyckel][ar], ar=ar)
    print(f"Hämtar {val['kort']} {ar} …")
    raa = kallfilen(val, kalla)
    raa_2026 = rostfordelningen(raa) if ar == 2026 else None
    distrikt, okanda, kalla["raderIKallan"] = LASARE[kalla["las"]](raa, kalla)
    granska(ar, distrikt, okanda)
    distrikt.sort(key=lambda d: d["kod"])
    andrad = skriv(ROT / "data" / val["mapp"] / f"{ar}.json",
                   arets_fil(val, kalla, distrikt))
    fysiska = [d for d in distrikt if not d["uppsamling"]]
    print(f"  {len(fysiska)} valdistrikt, "
          f"{sum(d['giltiga'] for d in distrikt)} giltiga röster"
          f"{'' if andrad else ' (oförändrad)'}")
    return distrikt, raa_2026


def hamta_valet(valnyckel: str, ar_att_hamta: list) -> tuple:
    """Hämtar ett val, år för år. Returnerar distrikten per år och 2026
    års råa JSON, som jämförbarheten 2022–2026 läses ur."""
    distrikt_per_ar, raa_2026 = {}, None
    for ar in ar_att_hamta:
        distrikt_per_ar[ar], raa = hamta_aret(valnyckel, ar)
        raa_2026 = raa or raa_2026
    return distrikt_per_ar, raa_2026


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--val", choices=sorted(VALEN),
                   help="hämta bara det här valet")
    p.add_argument("--ar", type=int, choices=AR,
                   help="hämta bara det här året")
    args = p.parse_args()
    valen = [args.val] if args.val else sorted(VALEN)
    hamtat = {v: hamta_valet(v, [args.ar] if args.ar else AR) for v in valen}
    # Jämförbarheten vilar på alla fem åren och hämtas därför bara vid en
    # full körning. Den är gemensam för de tre valen, och de val som
    # hämtats den här körningen får säga emot varandra innan den skrivs.
    if not args.ar:
        hamta_jamforbarhet(hamtat, DELAT / "jamforbarhet.json")


if __name__ == "__main__":
    main()
