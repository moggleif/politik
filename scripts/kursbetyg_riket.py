"""Rikets andel med minst E per kurs och program, summerad ur kommunerna.

Hör till hamta_kursbetyg.py. Skolverkets rapport 89 har ingen rad för
riket, bara en rad per kommun, program och huvudmannatyp. Rikets tal
räknas därför fram här ur kommunernas rader för huvudmannatypen
Samtliga (så att ingen elev räknas två gånger):

  andel = summan av (kommunens andel × kommunens antal avgångselever)
          / summan av antalet avgångselever i samma kommuner

Nämnaren är avgångseleverna, samma som i Skolverkets egna andelar: i
Kungsbacka 2025/26 ger 59,5 % av 37 elever på Fordons- och
transportprogrammet exakt 22 elever. En kommun vars andel eller antal är
prickat (färre än tio elever, eller uppgift saknas) kan inte vägas in och
räknas i stället i `utanVarde` – rikets tal gäller alltså kommunerna med
redovisade värden, och sidan säger det.
"""

import math

from skolverket import tal

HUVUDMAN = "Samtliga"


def vagd_andel(par: list) -> dict:
    """{andel, elever, utanVarde} för en kurs ur (antal, andel)-par."""
    med = [(n, v) for n, v in par if n is not None and v is not None]
    elever = sum(n for n, _ in med)
    andel = math.fsum(n * v for n, v in med) / elever if elever else None
    return {"andel": None if andel is None else round(andel, 1),
            "elever": elever, "utanVarde": len(par) - len(med)}


def programmets_rader(rader: list, kol: dict, program: str) -> list:
    return [r for r in rader if r[kol["huvudman"]] == HUVUDMAN
            and r[kol["program"]] == program]


def summera_program(rader: list, kol: dict, kurser: dict, program: str) -> dict:
    """Rikets post för ett program: antal kommuner, elever och kursernas andel."""
    egna = programmets_rader(rader, kol, program)
    antal = [tal(r[kol["antal"]]) for r in egna]
    return {
        "program": program,
        "kommuner": len(egna),
        "antal": sum(n for n in antal if n is not None),
        "kurser": {k: vagd_andel([(n, tal(r[i])) for n, r in zip(antal, egna)])
                   for k, i in kurser.items()},
    }


def riket(rader: list, kol: dict, kurser: dict) -> list:
    """En post per program som någon kommun redovisar, i namnordning."""
    program = sorted({r[kol["program"]] for r in rader
                      if r[kol["huvudman"]] == HUVUDMAN})
    return [summera_program(rader, kol, kurser, p) for p in program]
