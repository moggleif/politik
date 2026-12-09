"""Valresultatens gemensamma form, granskningen och skrivningen.

Del av scripts/hamta_valresultat.py. Läsarna för de tre filformaten
skriver alla om källans rader till den här formen, och granska() prövar
varje år mot källans egna summor innan något sparas.
"""

import json
import sys
from pathlib import Path

from val import BLANKA, EJ_ANMALT, OGILTIGA, OVRIGA, normalisera_parti, okand_ar_forsumbar

FALT = {BLANKA: "blanka", OGILTIGA: "ogiltiga", EJ_ANMALT: "ejAnmalt"}


def nytt_distrikt(kod: str, namn: str) -> dict:
    return {"kod": kod, "namn": (namn or "").strip(),
            "uppsamling": False, "rostberattigade": 0, "rostande": 0,
            "giltiga": 0, "blanka": 0, "ogiltiga": 0, "ejAnmalt": 0,
            "roster": {}}


def lagg_till(distrikt: dict, parti: str, antal: int) -> None:
    """Lägger en post på rätt plats: partiröster i roster, blanka och
    ogiltiga för sig. Okända partier hamnar i ÖVR, men bara om de är
    försumbara – ett stort parti som slutat gå att tolka ska larma."""
    if antal == 0:
        return
    if parti in FALT:
        distrikt[FALT[parti]] += antal
    else:
        distrikt["roster"][parti] = distrikt["roster"].get(parti, 0) + antal


def tolka_parti(rubrik: str, antal: int, okanda: dict):
    """Källans skrivning -> kod. Otolkat blir ÖVR och antecknas."""
    kod = normalisera_parti(rubrik)
    if kod is None and antal:
        okanda[rubrik.strip()] = okanda.get(rubrik.strip(), 0) + antal
        return OVRIGA
    return kod


def kontrollera_okanda(ar: int, giltiga_totalt: int, okanda: dict) -> None:
    for namn, antal in okanda.items():
        if not okand_ar_forsumbar(antal, giltiga_totalt):
            sys.exit(f"{ar}: partiet {namn!r} fick {antal} röster men går "
                     f"inte att tolka – layouten eller partitabellen i "
                     f"scripts/val.py har blivit fel")


def kontrollera_summor(ar: int, d: dict) -> None:
    """Partierna ska bli källans giltiga röster, och giltiga, blanka och
    ogiltiga ska bli antalet röstande."""
    summa = sum(d["roster"].values())
    if d["giltiga"] and summa != d["giltiga"]:
        sys.exit(f"{ar}: {d['namn']} har {summa} partiröster men "
                 f"{d['giltiga']} giltiga enligt källan")
    rostande = d["giltiga"] + d["blanka"] + d["ogiltiga"] + d["ejAnmalt"]
    if d["rostande"] and rostande != d["rostande"]:
        sys.exit(f"{ar}: {d['namn']} summerar till {rostande} röstande "
                 f"men källan säger {d['rostande']}")


def granska(ar: int, distrikt: list, okanda: dict) -> None:
    """Kontrollerar varje distrikt mot sig självt och avbryter vid fel."""
    kontrollera_okanda(ar, sum(d["giltiga"] for d in distrikt), okanda)
    for d in distrikt:
        kontrollera_summor(ar, d)
    if okanda:
        print("  otolkade partier (lagda i ÖVR): "
              + ", ".join(f"{k} {v}" for k, v in sorted(okanda.items())))


def skriv(sokvag: Path, data: dict) -> bool:
    """Skriver bara när innehållet ändrats, så att hämtdatum inte skapar
    en diff av sig självt."""
    text = json.dumps(data, ensure_ascii=False, indent=2) + "\n"
    if sokvag.exists():
        gammalt = json.loads(sokvag.read_text(encoding="utf-8"))
        nytt = json.loads(text)
        gammalt.pop("hamtad", None)
        nytt.pop("hamtad", None)
        if gammalt == nytt:
            return False
    sokvag.parent.mkdir(parents=True, exist_ok=True)
    sokvag.write_text(text, encoding="utf-8")
    return True
