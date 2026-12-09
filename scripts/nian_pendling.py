"""Pendlingen till och från kommunens gymnasie- och grundskolor.

Hör till build_nian_gymnasiet.py.
"""


def summa(r: dict, a: str, b: str):
    """Kommunal plus enskild huvudman; null bara när båda saknas."""
    x, y = r.get(a), r.get(b)
    if x is None and y is None:
        return None
    return (x or 0) + (y or 0)


def andel(taljare, namnare):
    if taljare is None or not namnare:
        return None
    return round(100 * taljare / namnare, 1)


def stammer(hemma, ut, folkbokforda) -> bool:
    """Går folkbokförda ungefär ihop som (studerar här) + (utpendling)?

    Skolverket avrundar elevantalen till närmaste tiotal, så summan går
    sällan ihop på eleven när – därför "ungefär".
    """
    return hemma is not None and ut is not None and abs(hemma + ut - folkbokforda) <= 20


def pendeltal(d: dict, del_: str) -> dict | None:
    """Summerar kommunal och enskild huvudman och räknar ut andelarna.

    `folkbokforda` ska gå ihop som (folkbokförda som studerar här) +
    (utpendling); stämmer det inte är något fel i inläsningen, och
    kontrollen görs därför här i stället för att tigas ihjäl."""
    r = d.get(del_)
    if not r or r.get("folkbokforda") is None:
        return None
    studerar_har = summa(r, "studerandeKom", "studerandeEnsk")
    hemma = summa(r, "folkbokfordaStuderandeKom", "folkbokfordaStuderandeEnsk")
    in_ = summa(r, "inpendlingKom", "inpendlingEnsk")
    ut = summa(r, "utpendlingKom", "utpendlingEnsk")
    folkbokforda = r["folkbokforda"]
    return {
        "folkbokforda": folkbokforda,
        "studerarHar": studerar_har,
        "folkbokfordaSomStuderarHar": hemma,
        "inpendling": in_,
        "utpendling": ut,
        "netto": None if in_ is None or ut is None else in_ - ut,
        "andelUt": andel(ut, folkbokforda),
        "andelInAvEleverna": andel(in_, studerar_har),
        "stammer": stammer(hemma, ut, folkbokforda),
    }


def pendling(pendel_filer: list) -> list:
    return [{"ar": d["ar"], "lasar": d["lasar"],
             "gymnasiet": pendeltal(d, "gymnasiet"),
             "grundskolan": pendeltal(d, "grundskolan")}
            for d in sorted(pendel_filer, key=lambda x: x["ar"])]
