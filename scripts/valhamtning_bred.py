"""Läsaren för bred form: en kolumn per parti (2010, 2014 och 2018).

Del av scripts/hamta_valresultat.py. Var kolumnerna står ligger i KALLOR
i valhamtning_kallor.py.
"""

from val import KOMMUN, tal
from xlsx_lasare import las_blad
from valhamtning_form import lagg_till, nytt_distrikt, tolka_parti


def las_skv(raa: bytes):
    """Valmyndighetens .skv: Latin-1, semikolon, CR eller CRLF."""
    text = raa.decode("latin-1").replace("\r\n", "\n").replace("\r", "\n")
    return [rad.split(";") for rad in text.split("\n") if rad.strip()]


def kod_ur_delar(lan: str, kom: str, dist: str) -> str:
    """Länskod, kommunkod och distriktsnummer -> åttasiffrig kod. De
    äldre filerna nollutfyller olika: 2010 skriver "0301", 2014 "201"."""
    return f"{int(lan):02d}{int(kom):02d}{int(dist):04d}"


def kolumnerna(rubriker: list, kalla: dict) -> dict:
    """Vilken kolumn som är vilket parti och vilken summa.

    Partikolumnerna löper från första datakolumnen till och med den som
    heter ÖVR (OVR i riksdagsvalets äldre filer); efter den kommer
    blanka, ogiltiga och summorna. Alla nio filerna är byggda så."""
    rub = [(c or "").strip() for c in rubriker]
    # Filerna med både antal och procent per parti skriver "M tal" och
    # "M proc"; bara antalet läses, och rubriken är då partiets namn.
    if kalla["steg"] == 2:
        rub = [c[:-4] if c.endswith(" tal") else c for c in rub]
    slut = rub.index(kalla["parti_slut"])
    return {
        "partier": [(i, rub[i]) for i in range(kalla["etiketter"], slut + 1, kalla["steg"])],
        "falt": {nyckel: rub.index(rubrik) for nyckel, rubrik in kalla["falt"].items()},
    }


def i_kungsbacka(rad: list, kalla: dict) -> bool:
    kol = kalla["kommun_kol"]
    return len(rad) > kol and (rad[kol] or "").strip() == "Kungsbacka"


def distriktet(rad: list, kalla: dict) -> dict:
    """Ett nytt distrikt med koden och namnet ur raden.

    Uppsamlingsdistriktet skrivs olika: eget nummer 2014, koden …0000
    2018, en bokstavskod 2010. Ingen av dem är ett valdistrikt."""
    lan, kom, dist = kalla["kod_delar"]
    dist_kod = (rad[dist] or "").strip()
    namn = (rad[kalla["distrikt_kol"]] or "").strip()
    uppsamling = not dist_kod.isdigit()
    kod = KOMMUN + dist_kod if uppsamling else kod_ur_delar(rad[lan], rad[kom], dist_kod)
    d = nytt_distrikt(kod, namn)
    d["uppsamling"] = (uppsamling
                       or namn in ("Uppsamlingsdistrikt", "Onsdagsdistrikt")
                       or (dist_kod.isdigit() and int(dist_kod) == 0))
    return d


def tolka_bred(rader: list, kalla: dict) -> tuple:
    """Kungsbackas rader ur bladet: (distrikten, otolkade partier)."""
    kol = kolumnerna(rader[0], kalla)
    ut, okanda = [], {}
    for rad in (r for r in rader[1:] if i_kungsbacka(r, kalla)):
        d = distriktet(rad, kalla)
        for i, rubrik in kol["partier"]:
            lagg_till(d, tolka_parti(rubrik, tal(rad[i]), okanda), tal(rad[i]))
        for nyckel, i in kol["falt"].items():
            d[nyckel] = tal(rad[i])
        ut.append(d)
    return ut, okanda


def las_bred(raa: bytes, kalla: dict):
    rader = las_blad(raa, kalla["blad"]) if kalla.get("blad") else las_skv(raa)
    return (*tolka_bred(rader, kalla), len(rader) - 1)
