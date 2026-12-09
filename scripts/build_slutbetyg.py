#!/usr/bin/env python3
"""Bygger docs/data-slutbetyg.json av data/slutbetyg/slutbetyg_*.json.

Varje inläst årgång är ett läsår ur Skolverkets statistik över
avgångseleverna. Här sätts årgångarna ihop till tidsserier – en serie per
utbildning, inte per skola, eftersom kommunen flyttar program mellan sina
gymnasieskolor och en linje som bryts vid varje flytt döljer just det som
är intressant. Tre saker måste hanteras på vägen:

  skolenheterna   Skolverket redovisar per skolenhet, inte per skola.
                  Aranäsgymnasiet har haft upp till sex enheter samtidigt
                  och Elof Lindälv sex – och ett program kan ligga på två
                  enheter samma år. Enheterna vägs därför ihop till skola
                  med antalet avgångselever som vikt. Det är en riktig
                  vikt, till skillnad från meritvärdessidans ovägda snitt:
                  den här rapporten redovisar antalet elever.

  skolnamnen      Rapporterna skriver samma skola olika mellan åren:
                  "Elof Lindälvs gymn" mot "Elof Lindälvs Gymnasium".
                  Namnbyten som bara är namnbyten slås ihop.

  flytt mot       Redovisas ett program på två skolor samma år är det två
  parallell       utbildningar som konkurrerar, och båda behåller sin egen
  utbildning      serie med skolan i namnet. Redovisas det bara på en skola
                  i taget blir det en enda serie som tar de gamla åren med
                  sig, oavsett vilken skola de kommer från. Vilken skola
                  varje enskilt år hör till följer med i utdatan, så att
                  sidan kan skriva ut det.

Sidan visar Aranäsgymnasiet och Elof Lindälvs gymnasium. Skolverkets
statistik gäller skolkommun och omfattar därför samtliga skolenheter i
Kungsbacka – också de fristående skolorna och Beda Hallbergs gymnasium.
Deras rader läses in men sorteras bort här, summeringsraderna med, så att
sammanfattningen räknar på samma elever som programmen.

Program som bytt namn slås ihop till en serie under det namn de har i
dag – Handels- och administrationsprogrammet heter sedan 2021
Försäljnings- och serviceprogrammet. Samma regel som på
meritvärdessidan, så att de två sidorna går att läsa mot varandra.

Stegen ligger i egna moduler: skolnamnen i slutbetyg_skolor.py,
sorteringen av raderna i slutbetyg_rader.py, ihopvägningen och serien i
slutbetyg_serie.py, valet mellan en och två serier per program i
slutbetyg_utbildningar.py och sammanfattningen och källorna i
slutbetyg_utdata.py.

Körs:  python3 scripts/build_slutbetyg.py
"""

from pathlib import Path

from filer import lasa_json, skriv_json
from program import POANG_MAX
from slutbetyg_rader import sortera
from slutbetyg_skolor import skollista
from slutbetyg_utbildningar import utbildningar
from slutbetyg_utdata import MATTNAMN, kallor, per_typ, sammanfattning

ROT = Path(__file__).resolve().parent.parent


def bygg(argangar: list):
    """Hela data-slutbetyg.json, och det bygget ska varna för.

    Stegen: raderna sorteras och vägs ihop per skola och år, programmen
    blir serier, och till sist sammanfattningen per år, programgrupperna
    och källorna. Ger (utdata, avvikelser).
    """
    ar_lista = sorted(a["ar"] for a in argangar)
    per_skola, grupper, avvikelser = sortera(argangar)
    serier = utbildningar(per_skola, ar_lista)
    return {
        "kommun": "Kungsbacka",
        "serie": "Slutbetyg från gymnasiet",
        "matt": MATTNAMN,
        "maxPoang": POANG_MAX,
        "ar": ar_lista,
        "skolor": skollista(serier),
        "utbildningar": serier,
        "sammanfattning": sammanfattning(ar_lista, grupper, serier),
        "perTyp": per_typ(grupper),
        "kallor": kallor(argangar),
    }, avvikelser


def main() -> None:
    filer = sorted((ROT / "data" / "slutbetyg").glob("slutbetyg_*.json"))
    if not filer:
        raise SystemExit("Hittar inga filer i data/slutbetyg/ – kör "
                         "scripts/hamta_slutbetyg.py först")
    argangar = [lasa_json(f) for f in filer]

    ut, avvikelser = bygg(argangar)
    for skola in sorted(avvikelser.okanda_skolor):
        print(f"VARNING: okänd skola {skola!r} – lägg till den i "
              "SKOLNAMN i slutbetyg_skolor.py")
    for namn in sorted(avvikelser.okanda_program):
        print(f"VARNING: okänt program {namn!r} – kontrollera inläsningen")

    utfil = ROT / "docs" / "data-slutbetyg.json"
    skriv_json(utfil, ut)

    med_serie = sum(1 for u in ut["utbildningar"] if u["antalArMedPoang"] >= 2)
    print(f"Skrev {utfil.name}: {len(ut['ar'])} år ({ut['ar'][0]}–{ut['ar'][-1]}), "
          f"{len(ut['skolor'])} skolor, {len(ut['utbildningar'])} program, "
          f"{med_serie} med betygspoäng för minst två år "
          f"({avvikelser.bortsorterade} rader från övriga skolor bortsorterade)")


if __name__ == "__main__":
    main()
