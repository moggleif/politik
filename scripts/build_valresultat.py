#!/usr/bin/env python3
"""Bygger docs/data-<valets mapp>.json: ett av de tre valen per
valdistrikt i Kungsbacka 2010–2026, parti för parti.

Samma valdistrikt röstar i tre val samma dag, och sidan visar ett i taget:
kommunfullmäktige, regionfullmäktige eller riksdagen. De tre datafilerna
är byggda likadant och av samma kod; det enda som skiljer dem är vilken
mapp rösterna lästs ur och vad valet heter.

Läser:
  data/<valets mapp>/<år>.json        (från hamta_valresultat.py,
                                       Kungsbackas rader ur
                                       Valmyndighetens filer)
  data/valdistrikt/jamforbarhet.json  (Valmyndighetens egen bedömning av
                                       vilka valdistrikt som går att
                                       jämföra mellan två val, med vilket
                                       distrikt varje distrikt kommer ur)
  data/valdistrikt/harkomst.json      (frivillig; från hamta_harkomst.py,
                                       ursprunget uträknat ur kartorna för
                                       de distrikt Valmyndigheten inte
                                       anger något ursprung för)

De två sista ligger under data/valdistrikt/ och inte i valens mappar: de
handlar om hur distrikten ritats om, vilket är detsamma i alla tre valen.

Skriver:
  docs/data-kommunval.json, docs/data-regionval.json,
  docs/data-riksdagsval.json

Filen innehåller **antal röster**, aldrig andelar. Andelarna räknas i
webbläsaren, och skälet är sidans viktigaste reglage: användaren kryssar
i en fritt vald grupp distrikt, och då måste rösterna summeras först och
andelen räknas på summan. Ett medelvärde av distriktens procenttal hade
vägt ett distrikt med 400 röster lika tungt som ett med 1 400. Ligger
bara rösterna i filen kan sidan inte råka göra fel.

Ett distrikt identifieras med sin valdistriktskod, som visar sig vara
stabil i Kungsbacka: alla 41 distrikt 2010 finns kvar med samma kod 2014,
41 av dem 2018, och koderna 2022 och 2026 är identiska. Att koden lever
vidare betyder däremot inte att gränserna är desamma – det avgör
Valmyndigheten, och deras bedömning följer med som `jamforbart` per
övergång. Sidan ritar de åren med bruten linje.

Distrikt som inte finns ett visst år får `null`, aldrig 0. Skillnaden
mellan "fanns inte" och "fick inga röster" är hela poängen när
indelningen ändrats.

För de åren räknas i stället en **härkomst** fram: siffrorna från det
distrikt området låg i då. Kolla Norra fanns inte 2010, men marken
gjorde det, och den låg i Västra Villastaden/Kolla. Kedjan följs val för
val bakåt – Kolla Norra kom ur Kolla, som kom ur Västra Villastaden/
Kolla – och vikterna multipliceras på vägen. Rösterna skalas med hur
stor del av det gamla distriktet som blev det nya, så att andelen blir
det gamla distriktets andel.

Härkomsten ligger i ett eget fält och aldrig i `roster`: den är en
indikator för området, inte ett valresultat för distriktet, och sidan
ritar den med streckad linje. Tabellen och förändringstalen rör den
inte.

Körs:  python3 scripts/build_valresultat.py               (alla tre valen)
       python3 scripts/build_valresultat.py --val region  (ett val)
"""

import argparse
from dataclasses import dataclass
from pathlib import Path

from filer import lasa_json, skriv_json
from hamta_valresultat import VALEN
from valresultat_distrikt import (Indelning, distrikt_i_senaste_valet,
                                  distriktsrad, nedlagda)
from valresultat_harkomst import lagg_pa_harkomst
from valresultat_utdata import partilista, utdata
from valresultat_troskel import (TROSKEL_PROCENT, partier_over_troskeln, per_kod,
                                 stora_partier, summera_kommunen, utan_valsedel,
                                 vik_till_ovriga)

ROT = Path(__file__).resolve().parent.parent
DELAT = ROT / "data" / "valdistrikt"

AR = [2010, 2014, 2018, 2022, 2026]


def las_kallor(valnyckel: str) -> dict:
    """Ett vals alla år: {år: innehållet i data/<valets mapp>/<år>.json}."""
    mapp = ROT / "data" / VALEN[valnyckel]["mapp"]
    return {a: lasa_json(mapp / f"{a}.json")
            for a in AR if (mapp / f"{a}.json").exists()}


def stora_over_valen(kallor_per_val: dict) -> set:
    """Partierna som nått tröskeln i något av valen. Se TROSKEL_PROCENT i
    valresultat_troskel.py: tröskeln gäller de tre valen tillsammans, så att
    ett tomrum i kurvan över de tre valen betyder en enda sak."""
    stora = set()
    for kallor in kallor_per_val.values():
        ar = [a for a in AR if a in kallor]
        distrikt_per_ar = {a: per_kod(kallor[a]) for a in ar}
        stora |= stora_partier(summera_kommunen(distrikt_per_ar, ar), ar)
    return stora


@dataclass
class Valindata:
    """Det ett val byggs av.

    kallor: {år: innehållet i data/<valets mapp>/<år>.json}. `stora` är
    partierna som ska redovisas för sig, normalt unionen över de tre valen
    (se stora_over_valen). Utelämnas den räknas tröskeln på det här valet
    ensamt."""

    kallor: dict
    jamforbarhet: dict
    harkomst: dict = None
    valnyckel: str = "kommun"
    stora: set = None


def indelningen(indata: Valindata) -> Indelning:
    ar = [a for a in AR if a in indata.kallor]
    return Indelning(ar, {a: per_kod(indata.kallor[a]) for a in ar},
                     indata.jamforbarhet, indata.harkomst or {})


def bygg(indata: Valindata) -> dict:
    ind = indelningen(indata)
    vik_till_ovriga(ind.distrikt_per_ar,
                    partier_over_troskeln(ind.distrikt_per_ar, ind.ar, indata.stora))
    aktuella = distrikt_i_senaste_valet(ind)
    rader = [distriktsrad(ind, k) for k in aktuella]
    lagg_pa_harkomst(ind, rader, aktuella)
    totalt = summera_kommunen(ind.distrikt_per_ar, ind.ar)
    utan_valsedel(totalt, rader, ind.ar)
    return utdata(indata, ind, {
        "partier": partilista(totalt, ind.senaste),
        "troskelProcent": TROSKEL_PROCENT,
        "distrikt": rader,
        "kommunTotalt": totalt,
        "nedlagda": nedlagda(ind, aktuella),
    })


def las_delat() -> tuple:
    """Jämförbarheten och härkomsten. Härkomsten är frivillig: utan den
    ritas inga indikatorer för de distrikt Valmyndigheten inte anger något
    ursprung för, och resten av sidan är sig lik."""
    harkomstfil = DELAT / "harkomst.json"
    harkomst = lasa_json(harkomstfil) if harkomstfil.exists() else {}
    return lasa_json(DELAT / "jamforbarhet.json"), harkomst


def las_alla_val() -> dict:
    """Alla tre valen läses även när bara ett ska byggas: tröskeln gäller
    dem tillsammans, och en fil byggd på egen hand skulle få en annan
    partilista än en full körning ger."""
    kallor_per_val = {v: las_kallor(v) for v in sorted(VALEN)}
    saknas = [VALEN[v]["mapp"] for v, k in kallor_per_val.items() if not k]
    if saknas:
        raise SystemExit("Inga källfiler i data/" + "/, data/".join(saknas)
                         + "/ – kör scripts/hamta_valresultat.py först")
    return kallor_per_val


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--val", choices=sorted(VALEN),
                   help="bygg bara det här valet")
    args = p.parse_args()
    jamforbarhet, harkomst = las_delat()
    kallor_per_val = las_alla_val()
    stora = stora_over_valen(kallor_per_val)
    for valnyckel in ([args.val] if args.val else sorted(VALEN)):
        data = bygg(Valindata(kallor_per_val[valnyckel], jamforbarhet, harkomst,
                              valnyckel, stora))
        ut = ROT / "docs" / f"data-{VALEN[valnyckel]['mapp']}.json"
        skriv_json(ut, data, 2)
        rapportera(ut.relative_to(ROT), data, stora)


def rapportera(fil, data: dict, stora: set) -> None:
    print(f"Skrev {fil}: {len(data['distrikt'])} "
          f"valdistrikt, {len(data['partier'])} partier, "
          f"{len(data['ar'])} val")
    print("  redovisade partier: " + ", ".join(p["kod"] for p in data["partier"]))
    utan = [p for p in sorted(stora) if p not in {q["kod"] for q in data["partier"]}]
    if utan:
        print("  utan röster i det här valet: " + ", ".join(utan))
    for o in data["overgangar"]:
        ja = sum(1 for d in data["distrikt"] if d["jamforbart"][o])
        print(f"  {o}: {ja} av {len(data['distrikt'])} distrikt jämförbara")
    med = [d["namn"] for d in data["distrikt"] if d.get("harkomst")]
    if med:
        print("  indikator bakåt för: " + ", ".join(med))
    if data["nedlagda"]:
        print("  nedlagda distrikt: "
              + ", ".join(f"{d['namn']} (t.o.m. {d['sistaVal']})"
                          for d in data["nedlagda"]))


if __name__ == "__main__":
    main()
