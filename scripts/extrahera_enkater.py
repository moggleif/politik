#!/usr/bin/env python3
"""Läser råfilerna i data/enkater/raw/ och skriver den rensade tidy-filen
data/enkater/clean/enkater.csv, en rad per källa, omgång, enhet,
respondentgrupp, årskurs och frågeområde.

Två källor, två format:

**Skolenkäten (Excel).** Skolinspektionens filer har en rad per skolenhet
och ett block kolumner per fråga, med frågeområdets index (0–10) i en
egen kolumn överst i varje block. Layouten har ändrats flera gånger
(2015, 2017, 2018, 2021 och 2022 ser olika ut) och läses därför inte på
fasta kolumnnummer: rubrikraderna letas upp ("Antal i gruppen" och
"Index"), frågeområdena hämtas ur kolumnerna där det står "Index", och
radernas skolenhetskod, namn och huvudman identifieras på typ. Raden
avgör nivån: kommunraden ("Kungsbacka kommun"), riksraden ("Samtliga
deltagande skolor") eller en skolenhet vars kod finns i Skolverkets
register över Kungsbackas enheter. Kommer en rad med Kungsbacka som
lägeskommun men en kod som registret inte känner till loggas den i
omatchade.csv i stället för att tyst tas med eller tappas.

Varje frågeområde får ett *frågesatsmärke*: en kortkod över de frågor som
ingår, i den ordning de står. Byter frågorna – och Skolenkäten bytte i
HT 2018 och igen 2022 – byter märket, och det är det märket som sidan
använder för att veta var en trendlinje måste brytas. Det är en
mekanisk jämförelse av frågetexten, inte ett omdöme om vad som är
jämförbart.

**Regiongemensam elevenkät (GR, PDF).** Rapporterna är på regionnivå;
tabellen "Frågeområde per enhet" har en rad för GR som helhet och en för
varje kommun, och Kungsbacka plockas därifrån. Kolumnrubrikerna bryts
över flera rader i PDF:en och läses därför ur ordens koordinater: varje
rubrikord tillhör den talkolumn dess mittpunkt ligger närmast. Skalan
skiljer sig mellan åren och är en del av datat (se SKALOR i enkat_gr.py): 2022 index
0–100, 2023 index 0–10 ("likt Skolinspektionens enkät"), 2024– medelvärde
0–100. Värden på 0–100 räknas om till 0–10 genom division med 10, men
raden bär sin originalskala och ett märke om skalbyte i kommentaren.

Körs:  python3 scripts/extrahera_enkater.py
"""

import csv
import re
import sys
from collections import defaultdict

from enkat_gemensam import (KOLUMNER, MAPPNING, MAPPNINGSRUBRIK, OMATCHADE, RAW, ROT, UT,
                            harmonisera, las_mappning, las_register)
from enkat_gr import gr_poster
from enkat_skolenkaten import las_excel

ORGNR_HUVUDMAN = re.compile(r"orgnr (\d{10})")


def las_skolenkaten(register: dict) -> tuple:
    """Alla Skolenkätsfiler: (poster, omatchade). Filerna "huvudman-som…"
    är inga resultat per skolenhet och hoppas över."""
    poster, omatchade = [], []
    for fil in sorted((RAW / "skolenkaten").glob("*/*.xlsx")):
        if fil.name.startswith("huvudman-som"):
            continue
        p, o = las_excel(fil, register)
        poster += p
        omatchade += o
        print(f"{fil.relative_to(RAW)}: {len(p)} rader")
    return poster, omatchade


def las_gr() -> list:
    poster = []
    for fil in sorted((RAW / "gr").glob("*/*.pdf")):
        p = gr_poster(fil)
        poster += p
        if p:
            print(f"{fil.relative_to(RAW)}: {len(p)} rader")
    return poster


def narmaste(per_ar: dict, ar: int):
    return per_ar[min(per_ar, key=lambda a: abs(a - ar))]


def fyll_huvudman_ur_orgnr(poster: list) -> None:
    """Äldre layouter har bara huvudmannens organisationsnummer. Namnet
    hämtas då ur närmaste år med samma organisationsnummer som har ett
    (huvudmannens namn vid tillfället, där filen ger det)."""
    org_namn = defaultdict(dict)
    for p in poster:
        if not ORGNR_HUVUDMAN.fullmatch(p["huvudman"]) and p["huvudman"] and p["nivå"] == "skola":
            org_namn[p["orgnr"]][p["år"]] = p["huvudman"]
    for p in poster:
        m = ORGNR_HUVUDMAN.fullmatch(p["huvudman"])
        if m and org_namn.get(m.group(1)):
            p["huvudman"] = narmaste(org_namn[m.group(1)], p["år"])


def fyll_huvudman_ur_kod(poster: list) -> None:
    """Samma sak där raden saknar organisationsnummer helt (KMS, VT 2015):
    namnet från närmaste år för samma skolenhetskod."""
    kod_namn = defaultdict(dict)
    for p in poster:
        if p["nivå"] == "skola" and p["huvudman"]:
            kod_namn[p["skolenhetskod"]][p["år"]] = p["huvudman"]
    for p in poster:
        if p["nivå"] == "skola" and not p["huvudman"] and kod_namn.get(p["skolenhetskod"]):
            p["huvudman"] = narmaste(kod_namn[p["skolenhetskod"]], p["år"])


def harmonisera_alla(poster: list) -> dict:
    """Sätter det harmoniserade frågeområdet; ger de som saknas i
    mappningen som {(källa, grupp, område): {år}}."""
    kart = las_mappning()
    saknas = defaultdict(set)
    for p in poster:
        try:
            p["frågeområde_harmoniserat"], p["serie"] = harmonisera(p, kart)
        except KeyError:
            saknas[(p["källa"], p["respondentgrupp"], p["frågeområde_original"])].add(p["år"])
    return saknas


def stanna_for_nya_omraden(saknas: dict) -> None:
    """Nya frågeområden läggs till som utkast med "?" i den harmoniserade
    kolumnen. Mappningen fylls i för hand och körningen upprepas; ett
    kvarvarande "?" stoppar bygget."""
    ny_fil = not MAPPNING.exists()
    with open(MAPPNING, "a", encoding="utf-8", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        if ny_fil:
            w.writerow(MAPPNINGSRUBRIK)
        for (kalla, grupp, omr), ar in sorted(saknas.items()):
            w.writerow([kalla, grupp, omr, min(ar), max(ar), "?", "", ""])
    raise SystemExit(f"{len(saknas)} nya frågeområden lades till i "
                     f"{MAPPNING.relative_to(ROT)} med '?'. Fyll i den "
                     "harmoniserade kolumnen (tom = lämnas oharmoniserat) "
                     "och kör igen.")


def skriv_csv(sokvag, falt: list, rader: list) -> None:
    with open(sokvag, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=falt, lineterminator="\n")
        w.writeheader()
        w.writerows(rader)


def skriv(poster: list, omatchade: list) -> None:
    for p in poster:
        p.pop("orgnr", None)
    poster.sort(key=lambda p: (p["källa"], p["år"], p["omgång"], p["respondentgrupp"],
                               p["årskurs"], p["nivå"], p["skolenhetskod"],
                               p["frågeområde_original"]))
    UT.parent.mkdir(parents=True, exist_ok=True)
    skriv_csv(UT, KOLUMNER, poster)
    skriv_csv(OMATCHADE, ["omgång", "kod", "namn", "huvudman", "källfil"], omatchade)
    print(f"{len(poster)} rader → {UT.relative_to(ROT)}; "
          f"{len(omatchade)} omatchade → {OMATCHADE.relative_to(ROT)}")


def main():
    poster, omatchade = las_skolenkaten(las_register())
    poster += las_gr()
    fyll_huvudman_ur_orgnr(poster)
    fyll_huvudman_ur_kod(poster)
    saknas = harmonisera_alla(poster)
    if saknas:
        stanna_for_nya_omraden(saknas)
    if any(p["frågeområde_harmoniserat"] == "?" for p in poster):
        raise SystemExit("mapping_fragomraden.csv har rader med '?' kvar.")
    skriv(poster, omatchade)
    return 0


if __name__ == "__main__":
    sys.exit(main())
