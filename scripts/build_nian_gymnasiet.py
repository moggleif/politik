#!/usr/bin/env python3
"""Bygger docs/data-nian-gymnasiet.json: nian år X mot gymnasiet år X…X+3.

Sidan ställer tre mätpunkter på samma årskull bredvid varandra:

  nian år X        slutbetyget i årskurs 9 (rapport 109)
  starten år X     de som började gymnasiet hösten samma år, och hur
                   stor andel som var klara efter 3, 4 och 5 år
                   (genomströmningen, rapport 91)
  examen år X+3    avgångseleverna tre år senare (rapport 89)

Måtten har olika skalor och blandas aldrig i samma diagram:

  meritvärde      summan av grundskolebetygen, max 340
  andelar         procent, 0–100
  betygspoäng     genomsnittet av gymnasiebetygen, max 20

**Mätpunkterna följer inte samma individer.** Alla tre rapporterna
redovisar skolor som ligger i Kungsbacka. Ungefär tre av tio
gymnasieelever som är folkbokförda i kommunen läser någon annanstans,
och ungefär var femte elev i kommunens gymnasieskolor är folkbokförd i
en annan kommun. Därför byggs pendlingen in i samma datafil
(rapport 60 och 61): den mäter hur stort glappet är, år för år.

Programindelningen (yrkesprogram/högskoleförberedande) och namnbyten
kommer ur program.py, så att de bara underhålls på ett ställe.

Körs:  python3 scripts/build_nian_gymnasiet.py
"""

from pathlib import Path

from filer import lasa_json, skriv_json
from nian_pendling import pendling
from nian_program import bygg_program
from nian_serier import brottsar, kompletta, kullar, serie_examen, serie_nian, serie_start
from program import FORSKJUTNING, MERIT_MAX, POANG_MAX

ROT = Path(__file__).resolve().parent.parent


def bygg(nian_filer: list, start_filer: list, examen_filer: list,
         pendel_filer: list) -> dict:
    """Hela utdatan som en ren funktion av årsfilerna.

    Stegen: de tre tidsserierna var för sig (nian_serier.py), kullkedjan
    mellan dem, programmen (nian_program.py) och pendlingen
    (nian_pendling.py).
    """
    start = {d["startAr"]: d for d in start_filer}
    examen = {d["ar"]: d for d in examen_filer}
    nian = serie_nian({d["ar"]: d for d in nian_filer})
    starten, examina = serie_start(start), serie_examen(examen)
    kedja = kullar(nian, starten, examina)
    return {
        "kommun": nian_filer[0]["kommun"] if nian_filer else "",
        "forskjutning": FORSKJUTNING,
        "meritMax": MERIT_MAX,
        "poangMax": POANG_MAX,
        "meritamnenBrott": brottsar(nian),
        "nian": nian,
        "start": starten,
        "examen": examina,
        "kullar": kedja,
        "antalKompletta": kompletta(kedja),
        "program": bygg_program(start, examen),
        "pendling": pendling(pendel_filer),
        "kallor": kallor(nian_filer, start_filer, examen_filer, pendel_filer),
    }


def kallor(*grupper) -> list:
    ut = []
    for filer in grupper:
        for d in sorted(filer, key=lambda x: x.get("ar", x.get("startAr"))):
            ut.append({
                "ar": d.get("ar", d.get("startAr")),
                "lasar": d.get("lasar", d.get("startLasar")),
                "rapportTitel": d["rapportTitel"],
                "kalla": d["kalla"],
                "kallaUrl": d["kallaUrl"],
                "hamtad": d["hamtad"],
            })
    return ut


def las_mapp(mapp: str, prefix: str) -> list:
    return [lasa_json(f)
            for f in sorted((ROT / "data" / mapp).glob(f"{prefix}_*.json"))]


def varna(ut: dict) -> None:
    """Okända program och pendlingsår där talen inte går ihop."""
    for p in ut["program"]:
        if p["typ"] == "okant":
            print(f"  okänt program: {p['namn']} – kontrollera indelningen "
                  "i program.py")
    for rad in ut["pendling"]:
        for del_ in ("gymnasiet", "grundskolan"):
            if rad[del_] and not rad[del_]["stammer"]:
                print(f"  {rad['ar']} {del_}: folkbokförda går inte ihop med "
                      "utpendling + folkbokförda som studerar här")


def main() -> None:
    nian = las_mapp("arskurs9", "arskurs9")
    start = las_mapp("genomstromning", "genomstromning")
    examen = las_mapp("avgangskommun", "avgangskommun")
    pendel = las_mapp("pendling", "pendling")

    if not (nian and start and examen and pendel):
        raise SystemExit("Saknar årsfiler – kör scripts/hamta_kullkedjan.py först.")

    ut = bygg(nian, start, examen, pendel)

    varna(ut)

    utfil = ROT / "docs" / "data-nian-gymnasiet.json"
    skriv_json(utfil, ut)
    print(f"Skrev {utfil.name}: {len(ut['kullar'])} årskullar "
          f"({ut['antalKompletta']} med alla tre mätpunkterna), "
          f"{len(ut['program'])} program, {len(ut['pendling'])} pendlingsår")


if __name__ == "__main__":
    main()
