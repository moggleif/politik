"""Raderna i rapporterna som hamta_kullkedjan.py läser: Skolverkets
prickning, '~100' och kommunens programrader."""

import skolverket


def tal(text: str):
    """Skolverkets prickning, med '~100' läst som 100,0 – markören
    antecknas separat av `las_post`."""
    return skolverket.tal(text, tilde_ar_100=True)


def las_post(rad: list, kol: dict, falt: list, radnamn: str) -> tuple:
    """({fält: tal}, anteckningar) för radens fält. Ett fält utan kolumn
    blir None, och varje '~100' antecknas som "radnamn: fält"."""
    texter = {f: (rad[kol[f]] or "").strip() if f in kol else None for f in falt}
    post = {f: tal(t) if t is not None else None for f, t in texter.items()}
    return post, [f"{radnamn}: {f}" for f, t in texter.items() if t == "~100"]


def programrader(rader: list, kol: dict, falt: list) -> tuple:
    """(programrader, anteckningar) för kommunen i rapport 91 och 89,
    deduplicerade. Exporten upprepar sina rader, så första förekomsten per
    (huvudman, program) vinner."""
    ut, ungefarliga, sedda = [], [], set()
    for rad in skolverket.kommunens_rader(rader, max(kol.values()) + 1):
        nyckel = (rad[kol["huvudman"]].strip(), rad[kol["program"]].strip())
        if nyckel in sedda:
            continue
        sedda.add(nyckel)
        post, anteckningar = las_post(rad, kol, falt, "/".join(nyckel))
        ut.append({"huvudman": nyckel[0], "program": nyckel[1], **post})
        ungefarliga += anteckningar
    return ut, ungefarliga
