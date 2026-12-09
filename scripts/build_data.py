#!/usr/bin/env python3
"""Bygger sidornas datafiler av innehållet i data/.

Läser, för varje kommun i KOMMUNER:
  data/scb/folkmangd_<kommun>.json     (faktiskt utfall, från hamta_scb.py)
  data/prognoser[/<kommun>]/prognos_*.json   (en fil per prognosrapport)

Skriver en fil per serie och kommun:
  docs/data.json                 Kungsbacka, hela befolkningen
  docs/data-16-19.json           Kungsbacka, 16–19 år (gymnasieåldern)
  docs/data-varberg.json         Varberg, hela befolkningen
  docs/data-varberg-16-18.json   Varberg, 16–18 år (gymnasieåldern så som
                                 Varbergs prognoser delar in den)

För varje prognos beräknas avvikelsen mot utfallet per målår, samt
träffsäkerheten som funktion av hur många år i förväg prognosen gjordes.

För åldersgruppen 16–19 år byggs dessutom en **kohortframskrivning**: de
barn som redan bor i kommunen blir ett år äldre varje år, så antalet
16–19-åringar om k år är summan av dagens åldersklasser 16−k … 19−k.
Det är ren aritmetik på SCB:s åldersklasser, men inte antagandefri: att
bära varje kohort rakt fram förutsätter noll nettoflyttning och ingen
dödlighet. Hur mycket den historiskt avvikit från utfallet, och hur den
står sig mot kommunens egen modell vid samma horisont, räknas fram här
och redovisas på sidan.

Körs:  python3 scripts/build_data.py [--kommun kungsbacka|varberg]
"""

import argparse
from dataclasses import dataclass
from pathlib import Path

from filer import lasa_json, skriv_json
from kohortframskrivning import bygg_kohort
from prognosmatt import fel_per_prognos, skevhet, skevhet_per_argang, traffsakerhet_per_avstand

ROT = Path(__file__).resolve().parent.parent


@dataclass(frozen=True)
class Serie:
    """En prognosserie: etiketten på sidan, åldersgruppen i rapporterna
    och SCB:s utfall (None för hela befolkningen) och åldrarna för
    kohortframskrivningen (None där ingen görs)."""

    etikett: str
    grupp: str | None = None
    aldrar: tuple | None = None


# Per kommun: SCB-filen, mappen med prognosrapporterna och serierna,
# serienyckel -> (utfil, serie). Gymnasieåldern följer kommunens egna
# rapporter: Kungsbacka redovisar 16–19 år, Varberg 16–18 år (nästa grupp
# är 19–24), och prognoserna går bara att jämföra med utfallet i den
# indelning de själva använder.
KOMMUNER = {
    "kungsbacka": {
        "scb": "folkmangd_kungsbacka.json",
        "prognoser": "prognoser",
        "serier": {
            "total": ("data.json", Serie("Hela befolkningen")),
            "16-19": ("data-16-19.json", Serie("16–19 år", "16-19", (16, 19))),
        },
    },
    "varberg": {
        "scb": "folkmangd_varberg.json",
        "prognoser": "prognoser/varberg",
        "serier": {
            "total": ("data-varberg.json", Serie("Hela befolkningen")),
            "16-18": ("data-varberg-16-18.json", Serie("16–18 år", "16-18", (16, 18))),
        },
    },
}


def bygg(scb: dict, rapporter: list, utfall: dict, serie: Serie) -> dict:
    prognoser = fel_per_prognos(rapporter, utfall, serie.grupp)
    per_argang = skevhet_per_argang(prognoser)
    return {
        "kommun": scb["kommun"],
        "serie": serie.etikett,
        "utfall": {str(k): v for k, v in sorted(utfall.items())},
        "utfallMeta": {
            "matt": scb["matt"],
            "kalla": scb["kalla"],
            "kallaUrl": scb["kallaUrl"],
            "hamtad": scb["hamtad"],
        },
        "prognoser": prognoser,
        "perAvstand": traffsakerhet_per_avstand(prognoser),
        "perArgang": per_argang,
        "skevhet": skevhet(prognoser, per_argang),
        "kohort": bygg_kohort(scb, prognoser, utfall, serie.aldrar),
    }


def utfallet(scb: dict, grupp):
    """SCB:s utfall för serien: hela folkmängden eller åldersgruppen. None
    när SCB-filen saknar åldersgruppen."""
    rad = scb["folkmangd"] if grupp is None else scb.get("aldersgrupper", {}).get(grupp)
    if grupp is not None and not rad:
        return None
    return {int(a): v for a, v in rad.items()}


def rapportera(utfil: Path, ut: dict, utfall: dict) -> None:
    n_avv = sum(len(p["avvikelser"]) for p in ut["prognoser"])
    print(
        f"Skrev {utfil.name}: {len(ut['prognoser'])} prognoser, "
        f"{len(utfall)} utfallsår, {n_avv} jämförelsepunkter"
    )
    if ut["kohort"]:
        k = ut["kohort"]
        print(f"  kohortframskrivning: basår {k['basAr']}, "
              f"{len(k['framskrivning'])} år fram till {k['sistaAr']}; "
              f"{len(k['argangar'])} årgångar från {k['forstaBasAr']}")


def bygg_kommun(kommun: str) -> None:
    konf = KOMMUNER[kommun]
    scb = lasa_json(ROT / "data" / "scb" / konf["scb"])
    rapporter = [lasa_json(f) for f in
                 sorted((ROT / "data" / konf["prognoser"]).glob("prognos_*.json"))]
    for nyckel, (utnamn, serie) in konf["serier"].items():
        utfall = utfallet(scb, serie.grupp)
        if utfall is None:
            print(f"Hoppar över {nyckel}: SCB-utfall saknas")
            continue
        ut = bygg(scb, rapporter, utfall, serie)
        skriv_json(ROT / "docs" / utnamn, ut)
        rapportera(ROT / "docs" / utnamn, ut, utfall)


def main() -> None:
    arg = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    arg.add_argument("--kommun", choices=sorted(KOMMUNER),
                     help="bygg bara den här kommunen (annars alla)")
    val = arg.parse_args()
    for kommun in ([val.kommun] if val.kommun else sorted(KOMMUNER)):
        print(f"{KOMMUNER[kommun]['scb']}:")
        bygg_kommun(kommun)


if __name__ == "__main__":
    main()
