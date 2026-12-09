"""2026 års resultatfiler: vilken räkning som finns, och läsaren för JSON.

Del av scripts/hamta_valresultat.py.
"""

import json
import sys
import zipfile
from io import BytesIO

from hamtning import hamta
from val import KOMMUN, OVRIGA
from valhamtning_form import lagg_till, nytt_distrikt, tolka_parti
from valhamtning_kallor import FIL_2026, INDEX_2026


def rostfordelningen(raa: bytes) -> dict:
    """JSON-filen med röstfördelningen ur 2026 års zip."""
    z = zipfile.ZipFile(BytesIO(raa))
    namn = [n for n in z.namelist()
            if "rostfordelning" in n and n.endswith(".json")]
    if not namn:
        sys.exit("Röstfördelningsfilen saknas i 2026 års zip")
    return json.loads(z.read(namn[0]))


def kungsbackas_distrikt(data: dict) -> list:
    """Kungsbackas rader ur 2026 års fil. Kommunvalets fil innehåller
    bara Kungsbacka, regionvalets hela länet och riksdagsvalets hela
    riket – kommunkoden avgör, inte filen."""
    return [v for v in data["valdistrikt"]
            if str(v.get("kommunkod") or "") == KOMMUN]


def antal(post: dict, nyckel: str) -> int:
    """Antalet röster i en underpost, 0 när den saknas."""
    return (post.get(nyckel) or {}).get("antalRoster") or 0


def lagg_till_partierna(d: dict, pm: dict, okanda: dict) -> None:
    for p in pm.get("partiRoster") or []:
        # Den slutliga räkningen tar med småpartier som saknar
        # förkortning; då får partibeteckningen tala för dem.
        rubrik = p.get("partiforkortning") or p.get("partibeteckning")
        lagg_till(d, tolka_parti(rubrik, p["antalRoster"], okanda), p["antalRoster"])
    lagg_till(d, OVRIGA, antal(pm, "rosterOvrigaPartier"))


def distrikt_2026(v: dict, okanda: dict) -> dict:
    d = nytt_distrikt(v["valdistriktskod"], v["namn"])
    d["uppsamling"] = v.get("valdistriktstyp") == "uppsamlingsdistrikt"
    d["rostberattigade"] = v.get("antalRostberattigade") or 0
    d["rostande"] = v.get("totaltAntalRoster") or 0
    rf = v.get("rostfordelning") or {}
    pm = rf.get("rosterPaverkaMandat") or {}
    d["giltiga"] = pm.get("antalRoster") or 0
    lagg_till_partierna(d, pm, okanda)
    ej = rf.get("rosterEjPaverkaMandat") or {}
    d["blanka"] = antal(ej, "blankaRoster")
    d["ogiltiga"] = antal(ej, "ovrigaOgiltiga")
    d["ejAnmalt"] = antal(ej, "rosterEjAnmaltDeltagande")
    return d


def las_2026(raa: bytes, _kalla: dict):
    data = rostfordelningen(raa)
    okanda = {}
    distrikt = [distrikt_2026(v, okanda) for v in kungsbackas_distrikt(data)]
    return distrikt, okanda, len(data["valdistrikt"])


def url_2026(gren: str, rakning: str, val: dict) -> str:
    return FIL_2026.format(gren=gren, rakning=rakning,
                           valtyp=val["valtyp"].lower(),
                           VALTYP=val["valtyp"], omrade=val["omrade2026"])


def raknad(raa: bytes) -> bool:
    """Är Kungsbacka färdigräknat i den här filen? Den slutliga räkningen
    publiceras så fort det första distriktet i landet är klart, och en fil
    där Kungsbackas distrikt ännu saknar röstfördelning säger mindre än
    den preliminära räkningen gör."""
    fysiska = [v for v in kungsbackas_distrikt(rostfordelningen(raa))
               if v.get("valdistriktstyp") != "uppsamlingsdistrikt"]
    return bool(fysiska) and all(v.get("rostfordelning") for v in fysiska)


def hamta_2026(val: dict):
    """Slutlig räkning om den är klar för Kungsbacka, annars preliminär.
    Returnerar (rådata, url, räkningstillfälle)."""
    index = hamta(INDEX_2026).decode("utf-8", "replace")
    for gren, rakning in (("s", "slutlig"), ("p", "preliminar")):
        stig = (f"./{gren}/{val['valtyp'].lower()}/"
                f"Val_2026_{rakning}_{val['omrade2026']}_{val['valtyp']}.zip")
        if stig not in index:
            continue
        url = url_2026(gren, rakning, val)
        raa = hamta(url)
        if gren == "p" or raknad(raa):
            return raa, url, "slutlig" if gren == "s" else "preliminär"
        print("  den slutliga räkningen har ännu inte nått Kungsbacka "
              "– tar den preliminära")
    sys.exit(f"Ingen resultatfil för {val['kort']} i Kungsbacka finns i "
             f"{INDEX_2026} – valet är kanske inte räknat än")
