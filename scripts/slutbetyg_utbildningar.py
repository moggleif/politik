"""Programmen på skolorna förda till en eller flera serier var.

Hör till build_slutbetyg.py, vars docstring säger skillnaden mellan en
flytt och en parallell utbildning.
"""

from slutbetyg_serie import gor_serie, har_nagot
from slutbetyg_skolor import nyckel_skola


def ar_med_data(skolor_har: dict) -> dict:
    """Vilka år varje skola faktiskt redovisar programmet.

    Rader utan en enda siffra räknas inte – de flesta skolor har rader för
    program med så få avgångselever att allt är dubbelprickat, och de säger
    inget om var programmet legat. Har programmet aldrig redovisats räknas
    alla år.
    """
    med_data = {s: sorted(int(a) for a, v in varden.items() if har_nagot(v))
                for s, varden in skolor_har.items()}
    med_data = {s: ar for s, ar in med_data.items() if ar}
    if med_data:
        return med_data
    return {s: sorted(int(a) for a in varden) for s, varden in skolor_har.items()}


def ar_delad(med_data: dict, ar_lista: list) -> bool:
    """Låg programmet på två skolor samma år?"""
    return any(sum(1 for ar in med_data.values() if a in ar) > 1
               for a in ar_lista)


def programmets_serier(program, skolor_har, ar_lista):
    """Två utbildningar om programmet låg på två skolor samtidigt, annars en.

    Har det bara flyttat blir det en enda serie som tar de gamla åren med sig.
    """
    med_data = ar_med_data(skolor_har)
    if not ar_delad(med_data, ar_lista):
        return [gor_serie(program, skolor_har, med_data, delad=False)]
    return [gor_serie(program, {skola: skolor_har[skola]},
                      {skola: med_data[skola]}, delad=True)
            for skola in sorted(med_data, key=nyckel_skola)]


def utbildningar(per_skola: dict, ar_lista: list) -> list:
    """Alla serier, de högskoleförberedande först och i namnordning."""
    serier = []
    for program in sorted({p for p, _ in per_skola}):
        skolor_har = {s: v for (p, s), v in per_skola.items() if p == program}
        serier.extend(programmets_serier(program, skolor_har, ar_lista))
    serier.sort(key=lambda s: (s["typ"] != "hogskoleforberedande", s["namn"]))
    return serier
