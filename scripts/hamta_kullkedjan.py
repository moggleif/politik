#!/usr/bin/env python3
"""Hämtar kedjan nian → gymnasiestart → gymnasieexamen ur Skolverket.

Sidan "Från nian till gymnasiet" mäter samma årskull i tre punkter, och
varje punkt är en egen rapport i Skolverkets exporttjänst – samma tjänst
som slutbetygen och ämnesbetygen redan hämtas ur, men på kommunnivå:

  109  Grundskola – Slutbetyg årskurs 9, utan nyinvandrade och elever
       med okänd bakgrund. Ger meritvärdet och behörigheten till
       gymnasiet för dem som gick ut nian år X.
   91  Gymnasieskola – Genomströmning inom 3, 4 och 5 år, GY11. Ger hur
       det gick för dem som *började* gymnasiet hösten år X.
   89  Gymnasieskola – Avgångselever, nationella program. Ger betygen
       hos dem som *gick ut* gymnasiet år X, per program.
   61  Gymnasieskola – Pendling mellan hem- och skolkommun.
   60  Grundskola – Pendling mellan hem- och skolkommun.

  https://siris.skolverket.se/siris/reports/export_api/runexport/
      ?pFormat=csv&pExportID=<rapport>&pAr=<år>&pKommun=1384&pFlikar=0

**Skolkommun, inte hemkommun.** Alla fem rapporterna redovisar skolor
som *ligger i* Kungsbacka. Kontrollerat mot en kommun utan eget
gymnasium (Bollebygd), där rapport 91 bara har fyra rader trots 370
folkbokförda gymnasieelever. Det är hela poängen med att också hämta
pendlingen: den mäter hur stort glappet mellan de två är.

Filerna sparas ett år per fil:

  data/arskurs9/arskurs9_<år>.json           år = det år eleverna gick ut nian
  data/genomstromning/genomstromning_<år>.json  år = startläsårets höst
  data/avgangskommun/avgangskommun_<år>.json år = det år eleverna gick ut gymnasiet
  data/pendling/pendling_<år>.json           år = läsårets höst

Kolumnerna hittas i kullkedjan_kolumner.py och raderna läses i
kullkedjan_rader.py; här hämtas rapporterna och årsfilerna skrivs.

Körs:  python3 scripts/hamta_kullkedjan.py                  (allt)
       python3 scripts/hamta_kullkedjan.py --del arskurs9   (en del)
       python3 scripts/hamta_kullkedjan.py --ar 2025        (ett år)
"""

import argparse
import json
from datetime import date
from pathlib import Path

import skolverket
from hamtning import las_aren
from kullkedjan_kolumner import (AK9_FALT, GENOM_RUBRIKER, PENDEL_FALT, ak9_kolumner,
                                 avgang_kolumner, genom_kolumner)
from kullkedjan_rader import las_post, programrader, tal
from skolverket import (KOMMUN, KOMMUNNAMN, hamta_csv, kolumner, kommunens_rader,
                        lasar_ur, rader_i, rubrikrad)

ROT = Path(__file__).resolve().parent.parent

KODER = {
    "..": "Färre än tio elever – Skolverket dubbelprickar uppgiften",
    ".": "Uppgiften saknas",
    "~100": "Färre än fem elever saknade måttet – Skolverket skriver ~100",
}


def skriv(mapp: str, filnamn: str, data: dict) -> Path:
    ut = ROT / "data" / mapp
    ut.mkdir(parents=True, exist_ok=True)
    fil = ut / filnamn
    fil.write_text(json.dumps(data, ensure_ascii=False, indent=1) + "\n",
                   encoding="utf-8")
    return fil


def gemensamt(export: int, ar: int, titel: str, niva: str) -> dict:
    return {
        "kommun": KOMMUNNAMN,
        "kommunkod": KOMMUN,
        "niva": niva,
        "rapportTitel": titel,
        "kalla": "Skolverket, utbildningsstatistik",
        "kallaUrl": skolverket.export_url(export, ar),
        "statistikUrl": skolverket.STATISTIK_URL,
        "koder": KODER,
        "hamtad": date.today().isoformat(),
    }


def rapporten(export: int, ar: int) -> tuple:
    """(rader, rubrikradens nummer) för rapporten och året."""
    rader = rader_i(hamta_csv(export, ar))
    return rader, rubrikrad(rader, "Kommun")


# ------------------------------------------------- 109: slutbetyg årskurs 9

def arskurs9_rader(rader: list, kol: dict) -> tuple:
    ut, ungefarliga = [], []
    for rad in kommunens_rader(rader, 5):
        huvudman = rad[4].strip()
        post, anteckningar = las_post(rad, kol, list(AK9_FALT), huvudman)
        ut.append({"huvudman": huvudman, **post})
        ungefarliga += anteckningar
    return ut, ungefarliga


def las_arskurs9(ar: int) -> dict | None:
    rader, rubrik_i = rapporten(109, ar)
    kol, urval, meritamnen = ak9_kolumner(rader, rubrik_i)
    ut, ungefarliga = arskurs9_rader(rader[rubrik_i + 1:], kol)
    if not ut:
        return None
    d = gemensamt(109, ar, "Grundskola – Slutbetyg årskurs 9, utan "
                           "nyinvandrade och elever med okänd bakgrund",
                  "Skolkommun, samtliga skolor i kommunen")
    d.update({"ar": ar, "lasar": lasar_ur(rader, "Valt läsår"), "urval": urval,
              "meritamnen": meritamnen, "ungefarliga": ungefarliga, "rader": ut})
    return d


# ---------------------------------------------------- 91: genomströmning

def las_genomstromning(ar: int) -> dict | None:
    rader, rubrik_i = rapporten(91, ar)
    kol = genom_kolumner(rader, rubrik_i)
    ut, ungefarliga = programrader(rader[rubrik_i + 1:], kol,
                                   ["antal", *GENOM_RUBRIKER.values()])
    if not ut:
        return None
    d = gemensamt(91, ar, "Gymnasieskola – Genomströmning inom 3, 4 och 5 år, GY11",
                  "Skolkommun, samtliga gymnasieskolor i kommunen")
    d.update({"startAr": ar, "startLasar": lasar_ur(rader, "Valt startläsår"),
              "ungefarliga": ungefarliga, "rader": ut})
    return d


# ------------------------------------------------- 89: avgångselever, kommun

def las_avgang(ar: int) -> dict | None:
    rader, rubrik_i = rapporten(89, ar)
    kol = avgang_kolumner(rader[rubrik_i])
    ut, ungefarliga = programrader(rader[rubrik_i + 1:], kol,
                                   [f for f in kol if f not in ("program", "huvudman")])
    if not ut:
        return None
    d = gemensamt(89, ar, "Gymnasieskola – Avgångselever, nationella program",
                  "Skolkommun, samtliga gymnasieskolor i kommunen")
    d.update({"ar": ar, "lasar": lasar_ur(rader, "Valt läsår"),
              "ungefarliga": ungefarliga, "rader": ut})
    return d


# ------------------------------------------------------ 60/61: pendlingen

def las_pendling_del(export: int, ar: int) -> tuple:
    rader, rubrik_i = rapporten(export, ar)
    kol = kolumner(rader[rubrik_i], PENDEL_FALT, export)
    egna = kommunens_rader(rader[rubrik_i + 1:], max(kol.values()) + 1)
    post = {f: tal(egna[0][kol[f]]) for f in PENDEL_FALT} if egna else None
    return post, lasar_ur(rader, "Valt läsår")


def las_pendling(ar: int) -> dict | None:
    gy, lasar = las_pendling_del(61, ar)
    gr, _ = las_pendling_del(60, ar)
    if gy is None and gr is None:
        return None
    d = gemensamt(61, ar, "Pendling mellan hem- och skolkommun per typ av huvudman",
                  "Hemkommun och skolkommun, Kungsbacka")
    d.update({"ar": ar, "lasar": lasar, "kallaUrlGrundskolan": skolverket.export_url(60, ar),
              "gymnasiet": gy, "grundskolan": gr})
    return d


# ------------------------------------------------------------------ körning

DELAR = {
    # namn: (mapp, filprefix, läsfunktion, första år)
    "arskurs9": ("arskurs9", "arskurs9", las_arskurs9, 2009),
    "genomstromning": ("genomstromning", "genomstromning", las_genomstromning, 2011),
    "avgangskommun": ("avgangskommun", "avgangskommun", las_avgang, 2014),
    "pendling": ("pendling", "pendling", las_pendling, 2010),
}


def kor(namn: str, ar_lista) -> int:
    mapp, prefix, las, forsta = DELAR[namn]
    print(f"{namn}:")
    aren = [ar for ar in ar_lista or range(forsta, date.today().year + 1) if ar >= forsta]
    skrivna = 0
    for ar, data in las_aren(aren, las):
        fil = skriv(mapp, f"{prefix}_{ar}.json", data)
        print(f"  {ar}: {fil.name}")
        skrivna += 1
    return skrivna


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--del", dest="delen", choices=sorted(DELAR),
                   help="hämta bara en av delarna")
    p.add_argument("--ar", type=int, help="hämta bara det här året")
    args = p.parse_args()
    ar_lista = [args.ar] if args.ar else None
    delar = [args.delen] if args.delen else list(DELAR)
    totalt = sum(kor(d, ar_lista) for d in delar)
    print(f"Skrev {totalt} årsfiler")


if __name__ == "__main__":
    main()
