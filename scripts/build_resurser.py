#!/usr/bin/env python3
"""Bygger docs/data-resurser.json: vad kommunen valt att lägga på skolan.

Läser:
  data/kolada/resurser_grundskola.json   (från hamta_kolada.py --del resurser)
  data/scb/folkmangd_kungsbacka.json     (från hamta_scb.py)
  data/scb/bnp.json                      (från hamta_bnp.py)

Skriver:
  docs/data-resurser.json

Kostnadssidan svarar på vad grundskolan kostade. Den här sidan svarar på
en annan fråga: vad kommunen *valde*. Skillnaden är inte akademisk –
kostnaden per elev rör sig när elevantalet ändras, när avtalen höjer
lönerna och när priserna stiger, och inget av det är ett beslut.

**Ingen prisomräkning görs här, och det är avsiktligt.** Varje mått på
sidan är en jämförelse inom samma år: en avvikelse mot en referenskostnad
för samma år, eller en andel av samma års driftkostnad. Inflationen finns
i båda leden och tar ut sig själv. Därför läses KPI-filen inte alls, och
därför är de här måtten robustare än kronor per elev när frågan gäller
politiken.

Det enda som räknas fram här är **skolålderns andel av folkmängden**:
antalet 6–15-åringar delat med hela folkmängden, ur SCB:s
befolkningsstatistik. Den behövs för att skolans andel av kommunens
driftkostnad ska gå att läsa. Faller skolans budgetandel i takt med att
barnen blir färre är det demografi; faller den snabbare är det ett val.
Utan barnandelen är det en brasklapp i text, med den är det något
läsaren ser.

De två andelarna mäter olika saker – andel av en budget och andel av en
befolkning – och får därför inte läsas mot samma axel. De ställs i stället
mot varandra som index med ett gemensamt basår, där bara *rörelsen*
jämförs.

Dessutom räknas **grundskolans andel av BNP i riket** fram. Den fyller en
blind fläck i resten av sidan: referenskostnaden är en relativ måttstock,
framräknad ur vad kommunerna faktiskt lägger. Drar alla kommuner ner
samtidigt sjunker referensen med dem, och en kommun kan närma sig noll
utan att ha lagt en krona mer. Avvikelsen mäter avstånd till genomsnittet,
aldrig genomsnittets nivå. BNP är en nämnare utanför kommunsektorn och
visar därmed om måttstocken själv rört sig.

    andel av BNP = kostnad per invånare × folkmängd / BNP

Alla tre talen avser samma år och löpande priser. Fasta priser i täljaren
eller nämnaren, men inte båda, vore ett räknefel.

Körs:  python3 scripts/build_resurser.py
"""

import json
from pathlib import Path

from filer import lasa_json, skriv_json
from resurser_jamforelser import (
    KUNGSBACKA,
    SKOLALDER,
    andel_av_bnp,
    jamforelse,
    referensaren,
    skolalderns_andel,
)
from resurser_serier import alla_ar, bygg_post

ROT = Path(__file__).resolve().parent.parent

# Kostnadsutjämningen har byggts om under periodens gång. En ändrad modell
# flyttar avvikelsen utan att kommunen gjort något, så åren markeras i
# diagrammet – men räknas aldrig bort. Att markera ett brott och att
# justera för det är två olika saker.
REFORMER = [
    {"ar": 2014,
     "text": "Modellen ändrad",
     "kalla": "Ändringar i kostnadsutjämningen, i kraft 1 januari 2014",
     "kallaUrl": "https://www.riksdagen.se/sv/dokument-och-lagar/dokument/"
                 "betankande/andringar-i-kostnadsutjamningen-for-kommuner-och_H701FiU18/html/"},
    {"ar": 2020,
     "text": "Modellen ändrad",
     "kalla": "Prop. 2019/20:11, Ändringar i kostnadsutjämningen för "
              "kommuner och landsting, i kraft 1 januari 2020",
     "kallaUrl": "https://www.riksdagen.se/sv/dokument-och-lagar/dokument/"
                 "proposition/andringar-i-kostnadsutjamningen-for-kommuner-och_H70311/html/"},
]


def kalluppgifter(kolada: dict, scb: dict) -> dict:
    """Källorna och måtten för nyckeltalen och befolkningen."""
    return {
        "kalla": kolada["kalla"],
        "kallaUrl": kolada["kallaUrl"],
        "apiUrl": kolada["apiUrl"],
        "hamtad": kolada["hamtad"],
        "befolkningKalla": scb.get("kalla"),
        "befolkningKallaUrl": scb.get("kallaUrl"),
        "befolkningHamtad": scb.get("hamtad"),
        "befolkningMatt": f"Antal {SKOLALDER.start}–{SKOLALDER.stop - 1}-åringar "
                          "och deras andel av folkmängden, 31 december",
    }


def bnp_uppgifter(bnpfil: dict, bnp: dict) -> dict:
    return {"bnpKalla": bnpfil.get("kalla"), "bnpKallaUrl": bnpfil.get("kallaUrl"),
            "bnpHamtad": bnpfil.get("hamtad"), "andelAvBnp": bnp}


def bygg(kolada: dict, scb: dict, bnpfil: dict) -> dict:
    """Hela utdatan som en ren funktion av indatafilerna, så att den går
    att kontrollräkna i testerna utan att skriva någon fil.

    Stegen: en serie per nyckeltal och område (resurser_serier.py), och
    jämförelserna med befolkningen, referenskostnaden och BNP
    (resurser_jamforelser.py).
    """
    serier = [bygg_post(p) for p in kolada["nyckeltal"]]
    per_nyckel = {s["nyckel"]: s for s in serier}
    befolkning = skolalderns_andel(scb)
    return {
        "kommun": "Kungsbacka",
        "kommunkod": KUNGSBACKA,
        "serie": "Grundskolans resurser jämförda med referenskostnaden och "
                 "med kommunens övriga verksamhet",
        "matt": kolada["matt"],
        "prisomrakning": "Ingen. Varje mått är en jämförelse inom samma år, "
                         "så inflationen finns i båda leden och tar ut sig själv.",
        **kalluppgifter(kolada, scb),
        "omraden": kolada["omraden"],
        "reformer": REFORMER,
        "ar": alla_ar(serier, befolkning),
        "serier": serier,
        "befolkning": befolkning,
        "jamforelse": jamforelse(per_nyckel, befolkning),
        "referensJamforelse": referensaren(per_nyckel),
        **bnp_uppgifter(bnpfil, andel_av_bnp(per_nyckel, bnpfil)),
    }


def skriv_serier(ut: dict) -> None:
    for s in ut["serier"]:
        for kod, o in s["omraden"].items():
            namn = next(x["namn"] for x in ut["omraden"] if x["kod"] == kod)
            print(f"  {s['nyckel']:17s} {namn:11s} {o['forstaAr']}–{o['sistaAr']}: "
                  f"{o['forsta']} → {o['sista']} ({s['enhet']})")


def skriv_jamforelser(ut: dict) -> None:
    b = ut["andelAvBnp"]
    if b:
        bar = sorted(b, key=int)
        print(f"  grundskolan i riket som andel av BNP: {bar[0]}–{bar[-1]}, "
              f"{b[bar[0]]['andel']} % → {b[bar[-1]]['andel']} %")
    r = ut["referensJamforelse"]
    print(f"  referensjämförelse: {len(r['ar'])} år hänger ihop"
          + (f", {len(r['utelamnade'])} utelämnade ({', '.join(map(str, r['utelamnade']))})"
             if r["utelamnade"] else ""))
    j = ut["jamforelse"]
    if j:
        sista = j["ar"][-1]
        print(f"  jämförelse (bas {j['basAr']}): budgetandel index "
              f"{j['budgetandel'][str(sista)]}, barnandel index "
              f"{j['barnandel'][str(sista)]} år {sista}")


def main() -> None:
    kolada = lasa_json(ROT / "data" / "kolada" / "resurser_grundskola.json")
    scb = lasa_json(ROT / "data" / "scb" / "folkmangd_kungsbacka.json")
    bnpfil = lasa_json(ROT / "data" / "scb" / "bnp.json")

    ut = json.loads(json.dumps(bygg(kolada, scb, bnpfil)))
    utfil = ROT / "docs" / "data-resurser.json"
    skriv_json(utfil, ut)

    ar = ut["ar"]
    print(f"Skrev {utfil.name}: {len(ar)} år ({ar[0]}–{ar[-1]})")
    skriv_serier(ut)
    skriv_jamforelser(ut)

if __name__ == "__main__":
    main()
