"""En serie per gymnasieprogram, med starten och examen var för sig.

Hör till build_nian_gymnasiet.py.
"""

import program
from nian_rader import EXAMEN_FALT, HUVUDMAN, START_FALT, SUMMARADER, TOTALT_PREFIX, plocka
from program import FORSKJUTNING


def programrader(d: dict):
    """(namn, rad) för rapportens program, utan summeringsrader.

    Programnamnen normaliseras med samma alias som slutbetygssidan, så
    att ett program som bytt namn blir en serie och inte två.
    """
    for rad in d["rader"]:
        if rad["huvudman"] != HUVUDMAN:
            continue
        namn = program.programnamn(rad["program"])
        if namn not in SUMMARADER and not namn.startswith(TOTALT_PREFIX):
            yield namn, rad


def nytt_program(namn: str) -> dict:
    return {"namn": namn, "typ": program.typ_av(namn), "start": {}, "examen": {}}


def samla(per_program: dict, filer: dict, del_: str, falt: tuple) -> None:
    """Lägger årets värden under programmets `start` eller `examen`."""
    for ar, d in filer.items():
        for namn, rad in programrader(d):
            per_program.setdefault(namn, nytt_program(namn))[del_][str(ar)] = plocka(rad, falt)


def kohorter(p: dict) -> list:
    """Starten år X mot examen år X+3, kull för kull."""
    return [{"startAr": int(a), "examensar": int(a) + FORSKJUTNING,
             "start": p["start"][a],
             "examen": p["examen"].get(str(int(a) + FORSKJUTNING))}
            for a in sorted(p["start"])]


def programserie(p: dict) -> dict:
    """Programmets kohorter; uppslagen behövdes bara för att para ihop kullarna."""
    k = kohorter(p)
    return {"namn": p["namn"], "typ": p["typ"], "kohorter": k,
            "antalMedVarde": sum(1 for x in k if x["start"].get("examen3") is not None)}


def bygg_program(start: dict, examen: dict) -> list:
    """En serie per gymnasieprogram, med starten och examen var för sig.

    Högskoleförberedande först, som på de andra sidorna, och inom gruppen
    i bokstavsordning.
    """
    per_program = {}
    samla(per_program, start, "start", START_FALT)
    samla(per_program, examen, "examen", EXAMEN_FALT)
    ut = [programserie(per_program[namn]) for namn in sorted(per_program)]
    ut.sort(key=lambda p: (p["typ"] != "hogskoleforberedande",
                           p["typ"] == "okant", p["namn"]))
    return ut
