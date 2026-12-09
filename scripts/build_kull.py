#!/usr/bin/env python3
"""Bygger docs/data-kull.json: antagningen ställd mot examen tre år senare.

Läser de två färdigbyggda datafilerna docs/data-meritvarden.json (från
build_meritvarden.py) och docs/data-slutbetyg.json (från
build_slutbetyg.py), så att sammanslagning av namnbyten, skolbyten och
skolenheter bara görs på ett ställe. Kör därför de två skripten först.

En kull är antagningen år X ställd mot avgångseleverna år X+3 — de som
följde programmets normala studiegång. Måtten har olika skalor och får
aldrig jämföras med varandra som tal:

  meritvärdet     summan av grundskolebetygen hos de antagna, max 340
  betygspoängen   genomsnittet av gymnasiebetygen hos avgångarna, max 20

Sidan visar dem därför i skilda paneler med var sin skala. Vad som går
att säga är hur samma program och ungefär samma årskull utvecklats genom
systemet — inte varför.

Parningen görs per program och skola. Båda datafilerna omfattar
Aranäsgymnasiet och Elof Lindälvs gymnasium, och ett meritvärdesprogram
paras med den slutbetygsserie som redovisats på samma skola. Program som
bara finns på den ena sidan listas i utdatan under "oparade", med orsak,
så att sidan kan visa det i klartext.

Parningen ligger i kull_par.py och kullarnas statusar i kull_kohorter.py.

Körs:  python3 scripts/build_kull.py
"""

from pathlib import Path

from filer import lasa_json, skriv_json
from kull_kohorter import kohorter_for
from kull_par import para_program
from program import FORSKJUTNING, MERIT_MAX, POANG_MAX

ROT = Path(__file__).resolve().parent.parent


def programpost(mp: dict, su: dict, merit: dict, slut: dict) -> dict:
    """Ett programpar med sina kullar.

    Ett par utan en enda komplett kull (t.ex. genomgående sekretess de år
    som skulle kunna jämföras) behålls ändå: sidan visar då tabellen och
    förklarar varför inget diagram går att rita.
    """
    rader = kohorter_for(mp, su, merit, slut)
    kompletta = [r for r in rader
                 if r["antagning"]["status"] == "ok"
                 and r["examen"]["status"] == "ok"]
    return {"namn": mp["namn"], "etikett": mp["etikett"], "typ": mp["typ"],
            "skolaKort": mp["hem"], "slutserie": su["namn"],
            "kohorter": rader, "antalKompletta": len(kompletta)}


def kalluppgift(data: dict) -> dict:
    kallor = data["kallor"]
    return {"antal": len(kallor),
            "forsta": min(k["ar"] for k in kallor),
            "sista": max(k["ar"] for k in kallor),
            "hamtad": max(k["hamtad"] for k in kallor)}


def bygg(merit: dict, slut: dict) -> dict:
    par, merit_utan, slut_utan = para_program(merit, slut)
    program = [programpost(mp, su, merit, slut) for mp, su in par]
    program.sort(key=lambda p: (-p["antalKompletta"], p["etikett"]))
    return {
        "kommun": merit["kommun"],
        "forskjutning": FORSKJUTNING,
        "meritMax": MERIT_MAX,
        "poangMax": slut.get("maxPoang", POANG_MAX),
        "program": program,
        "oparade": {
            "antagningUtanSlutbetyg": sorted(
                {mp["etikett"] for mp in merit_utan}),
            "slutbetygUtanAntagning": sorted(
                {u["namn"] for u in slut_utan}),
        },
        "meritKallor": kalluppgift(merit),
        "slutKallor": kalluppgift(slut),
    }


def main() -> None:
    merit = lasa_json(ROT / "docs" / "data-meritvarden.json")
    slut = lasa_json(ROT / "docs" / "data-slutbetyg.json")

    ut = bygg(merit, slut)

    utfil = ROT / "docs" / "data-kull.json"
    skriv_json(utfil, ut)
    n_kohorter = sum(p["antalKompletta"] for p in ut["program"])
    print(f"Skrev {utfil.name}: {len(ut['program'])} program, "
          f"{n_kohorter} kompletta kullar")
    for etikett in ut["oparade"]["antagningUtanSlutbetyg"]:
        print(f"  utan slutbetygsserie: {etikett}")
    for namn in ut["oparade"]["slutbetygUtanAntagning"]:
        print(f"  utan antagningsserie: {namn}")


if __name__ == "__main__":
    main()
