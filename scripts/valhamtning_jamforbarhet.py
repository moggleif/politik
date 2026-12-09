"""Jämförbarheten mellan valdistriktsindelningarna, en övergång i taget.

Del av scripts/hamta_valresultat.py, vars docstring beskriver källan för
varje övergång. Skrivs till data/valdistrikt/jamforbarhet.json.
"""

import sys
import zipfile
from datetime import date
from io import BytesIO

from hamtning import hamta
from val import KOMMUN, kolumn
from xlsx_lasare import las_blad
from valen import VALEN
from valhamtning_2026 import kungsbackas_distrikt
from valhamtning_bred import las_skv
from valhamtning_form import skriv
from valhamtning_kallor import INDEX_2026, JAMFORBARHET, RADATA_2002_2022, RADATA_2026


def jamforbarhet_2014_2018(raa: bytes) -> dict:
    z = zipfile.ZipFile(BytesIO(raa))
    indelning = {rad[0]: rad[1].strip() for rad in las_skv(z.read("vd-indelning-2018.skv"))
                 if rad[0].startswith(KOMMUN)}
    ut = {}
    for rad in las_skv(z.read("vd-mappning-2014-2018.skv")):
        if not rad[0].startswith(KOMMUN):
            continue
        fore, efter, andel = rad[0], rad[1], float(rad[2])
        post = ut.setdefault(efter, {"foregaende": [], "indelning": ""})
        post["foregaende"].append({"kod": fore, "andel": andel})
        post["indelning"] = indelning.get(efter, "")
    # O = oförändrat är det enda som får räknas som jämförbart; M, S och N
    # betyder att distriktet ritats om, slagits ihop eller är nytt.
    for post in ut.values():
        post["jamforbart"] = post["indelning"] == "O"
    return ut


def tidigare_koder(rad: list, k_gamla: list) -> list:
    koder = ((rad[i] or "").strip() for i in k_gamla)
    return [{"kod": kod, "andel": None} for kod in koder if kod and kod != "None"]


def jamforbarhet_2018_2022(raa: bytes, blad: str) -> dict:
    rader = las_blad(raa, blad)
    rub = rader[0]
    k_ny, k_jmf = kolumn(rub, "Kod_2022"), kolumn(rub, "Jämförbart")
    k_gamla = [kolumn(rub, "Valdistriktskod2018"), kolumn(rub, "Kod 2 2018"),
               kolumn(rub, "Kod 3 2018")]
    ut = {}
    for rad in rader[1:]:
        kod = (rad[k_ny] or "").strip()
        if kod.startswith(KOMMUN):
            ut[kod] = {"foregaende": tidigare_koder(rad, k_gamla),
                       "jamforbart": (rad[k_jmf] or "").strip().casefold() == "ja",
                       "indelning": ""}
    return ut


def jamforbarhet_2022_2026(distrikt_2026_raa: dict) -> dict:
    """Ligger inbyggd i 2026 års JSON."""
    return {v["valdistriktskod"]: {
        "foregaende": [{"kod": k, "andel": None}
                       for k in (v.get("valdistriktskodForegaendeVal") or [])],
        "jamforbart": v.get("statusJamforelse") == "Kan jämföras",
        "indelning": v.get("statusJamforelse") or "",
    } for v in kungsbackas_distrikt(distrikt_2026_raa)}


def jamforbarhet_2010_2014(distrikt: dict) -> dict:
    """Ingen mappningsfil finns. Skriptet kontrollerar i stället att varje
    distrikt 2014 har samma kod *och* samma namn 2010; stämmer det är
    indelningen oförändrad. Går det inte ihop avbryts hämtningen hellre än
    att jämförbarheten antas."""
    d10 = {d["kod"]: d["namn"] for d in distrikt[2010] if not d["uppsamling"]}
    d14 = {d["kod"]: d["namn"] for d in distrikt[2014] if not d["uppsamling"]}
    ut = {}
    for kod, namn in d14.items():
        lika = kod in d10 and d10[kod] == namn
        ut[kod] = {"foregaende": [{"kod": kod, "andel": 100.0}] if lika else [],
                   "jamforbart": lika,
                   "indelning": "O" if lika else "N"}
    saknas = sorted(set(d10) - set(d14))
    if saknas:
        print(f"  2010 har distrikt som saknas 2014: {saknas}")
    return ut


def ur_resultatfilerna(hamtat: dict) -> dict:
    """De två övergångar som räknas fram ur valens egna resultatfiler,
    ett val i taget: {valnyckel: {övergång: bedömning}}."""
    return {valnyckel: {
        "2010-2014": jamforbarhet_2010_2014(distrikt_per_ar),
        "2022-2026": jamforbarhet_2022_2026(raa_2026),
    } for valnyckel, (distrikt_per_ar, raa_2026) in hamtat.items()}


def kontrollera_delad(per_val: dict) -> dict:
    """Valdistriktens jämförbarhet hör till distrikten och inte till
    valet: samma distrikt röstar i alla tre valen, och ritas ett distrikt
    om gäller det alla tre. Filen är därför gemensam. Att de två
    övergångar som räknas fram ur resultatfilerna verkligen säger samma
    sak i de tre valen kontrolleras hellre än antas."""
    forst, *andra = sorted(per_val)
    for annat in andra:
        for nyckel, bedomning in per_val[forst].items():
            if per_val[annat][nyckel] != bedomning:
                sys.exit(f"Valdistriktens jämförbarhet {nyckel} ser "
                         f"annorlunda ut i {VALEN[annat]['kort']} än i "
                         f"{VALEN[forst]['kort']}. Indelningen ska vara "
                         f"densamma i alla tre valen – kontrollera källorna.")
    return per_val[forst]


def valmyndighetens_filer(ut: dict) -> None:
    """2014–2018 och 2018–2022, ur Valmyndighetens egna filer."""
    for nyckel, k in JAMFORBARHET.items():
        raa = hamta(k["url"])
        ut["overgangar"][nyckel] = (jamforbarhet_2014_2018(raa) if nyckel == "2014-2018"
                                    else jamforbarhet_2018_2022(raa, k["blad"]))
        ut["kalla"][nyckel] = {"kalla": k["kalla"], "kallaUrl": k["url"],
                               "sidaUrl": k["sidaUrl"]}


def jamforbarheten(egna: dict) -> dict:
    ut = {"kalla": {}, "overgangar": {"2010-2014": egna["2010-2014"]}}
    ut["kalla"]["2010-2014"] = {
        "kalla": ("Ingen mappningsfil finns. Kontrollerat i hämtskriptet: "
                  "samma valdistriktskod och samma namn båda åren."),
        "kallaUrl": None, "sidaUrl": RADATA_2002_2022}
    valmyndighetens_filer(ut)
    ut["overgangar"]["2022-2026"] = egna["2022-2026"]
    ut["kalla"]["2022-2026"] = {
        "kalla": ("Valmyndigheten, resultatfilerna för 2026 "
                  "(valdistriktskodForegaendeVal och statusJamforelse)"),
        "kallaUrl": INDEX_2026, "sidaUrl": RADATA_2026}
    ut["hamtad"] = date.today().isoformat()
    return ut


def hamta_jamforbarhet(hamtat: dict, utfil) -> None:
    print("Hämtar jämförbarheten mellan valen …")
    ut = jamforbarheten(kontrollera_delad(ur_resultatfilerna(hamtat)))
    skriv(utfil, ut)
    print("  kontrollerad mot " + ", ".join(VALEN[v]["kort"] for v in sorted(hamtat)))
    for nyckel, overgang in sorted(ut["overgangar"].items()):
        ja = sum(1 for v in overgang.values() if v["jamforbart"])
        print(f"  {nyckel}: {ja} av {len(overgang)} distrikt jämförbara")
