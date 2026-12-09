#!/usr/bin/env python3
"""Bygger docs/data-enkater.json och docs/enkater.csv av
data/enkater/clean/enkater.csv.

Underlaget är den rensade tidy-filen (en rad per källa, omgång, enhet,
respondentgrupp, årskurs och frågeområde; se extrahera_enkater.py).
Här sätts den ihop till tidsserier för sidan.

**En serie** är en källa, en respondentgrupp, en enhet (en skola,
Kungsbacka kommun, riket eller GR som region) och ett frågeområde. Serier
som heter olika i olika år men är samma sak i mappningstabellen
(`serie`-kolumnen) bildar en serie.

**Skolor med flera enheter.** Skolverkets enheter byter kod när en skola
byter namn eller delas (program.ENKATSKOLOR). Har en skola flera enheter ett
år blir dess värde ett medelvärde av enheternas, vägt med antal svar (exakt, med
Decimal, och avrundat till två decimaler). Är
något av enhetens värden dolt – färre än fem svar – blir skolans värde
dolt: ett medelvärde av det som syns vore ett annat mått. En enhet utan
några svar alls räknas inte med; den har inget värde att dölja.

**Brott.** En trendlinje får aldrig dras över något som inte är samma
mått. Varje serie delas därför i *segment*, och sidan ritar linje bara
inom ett segment. Ett nytt segment börjar när
  * skalan ändrats (GR:s rapport 2023 redovisades på 0–10, de andra åren
    på 0–100; `skala_original`),
  * frågorna eller beräkningen ändrats (`frågesats`: Skolenkäten bytte
    frågor i HT 2018 och 2022, och GR:s rapporter bytte ord och skala),
  * det saknas en mätning på mer än två år (Skolenkäten görs vartannat
    år, GR:s årskurs 5, 8 och gy 2 likaså; två år mellan punkterna är alltså
    normalt, tre är ett glapp), eller
  * ett värde är dolt, vilket gör punkten till en lucka i linjen.
Orsaken följer med i `brott` så att sidan kan säga den.

**Utesluten rad.** GR:s rapport för 2025 har en Kungsbacka-rad i
årskurs 5 och 8 trots att kommunen det året mätte via Skolinspektionen
(de flesta enheterna deltog inte) och talen avviker kraftigt från året
före och året efter (tryggheten 69 respektive 85 mot 85 och 84 i åk 5).
Raderna bygger troligen på enstaka enheter och är inget kommunvärde;
de ligger kvar i CSV:en men tas inte med i serierna (UTESLUTNA).

**Kontroll.** Skolenkätens kommunrad är kommunala skolor sammanräknade;
bygget stannar om summan av de kommunala enheternas antal svar inte är
kommunens, eller om deras viktade medelindex avviker mer än `TOLERANS`
från kommunens. Då har en enhet fallit bort eller hamnat i fel skola.

Stegen ligger i egna moduler: grupperna och de uteslutna raderna i
enkater_grupper.py, insamlingen per serie och år i enkater_insamling.py,
sammanslagningen och segmenten i enkater_serier.py, kontrollen av
kommunraden i enkater_kontroll.py och skolorna och källorna i
enkater_utdata.py.

Körs:  python3 scripts/build_enkater.py
"""

import csv
import json
import shutil
import sys
from pathlib import Path

from enkater_insamling import samla
from enkater_kontroll import kontrollera_kommunraden
from enkater_serier import serier
from enkater_utdata import grupper, hamtad, kallor, omraden, skolor, uteslutna
from program import enkatskolor

ROT = Path(__file__).resolve().parent.parent
KATALOG = ROT / "data" / "enkater"
CLEAN = KATALOG / "clean" / "enkater.csv"
KALLFILER = KATALOG / "KALLFILER.csv"
UT_JSON = ROT / "docs" / "data-enkater.json"
UT_CSV = ROT / "docs" / "enkater.csv"


def las_rader(sokvag=CLEAN):
    with open(sokvag, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def bygg(rader, kallfiler=None):
    """Hela data-enkater.json.

    Stegen: värdena samlas per serie och år, skolornas enheter slås ihop
    och serierna delas i segment, kommunraden kontrolleras och till sist
    skolorna, grupperna och källorna.
    """
    skolnamn = enkatskolor()
    insamling = samla(rader, skolnamn)
    per_entitet = serier(insamling.poster)
    kontrollera_kommunraden(rader)
    ar_alla = sorted({int(r["år"]) for r in rader})
    return {
        "kommun": "Kungsbacka",
        "ar": [ar_alla[0], ar_alla[-1]],
        "grupper": grupper(),
        "omraden": omraden(),
        "skolor": skolor(insamling.skoldata, skolnamn),
        "serier": per_entitet,
        "kallor": kallor(insamling.anvanda_filer, kallfiler),
        "uteslutna": uteslutna(),
        "hamtad": hamtad(kallfiler),
    }


def main():
    rader = las_rader()
    kallfiler = {}
    if KALLFILER.exists():
        with open(KALLFILER, encoding="utf-8", newline="") as f:
            kallfiler = {r["fil"]: r for r in csv.DictReader(f)}
    ut = bygg(rader, kallfiler)
    UT_JSON.write_text(json.dumps(ut, ensure_ascii=False, separators=(",", ":")) + "\n",
                       encoding="utf-8")
    shutil.copyfile(CLEAN, UT_CSV)
    antal = sum(len(s["punkter"]) for g in ut["serier"].values()
                for lista in g.values() for s in lista)
    print(f"Skrev {UT_JSON.name}: {len(ut['skolor'])} skolor, "
          f"{sum(len(l) for g in ut['serier'].values() for l in g.values())} serier, "
          f"{antal} punkter; kopierade {UT_CSV.name}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
