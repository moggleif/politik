"""Läsaren för Skolenkäten: Skolinspektionens Excelblad, ett per fil.

Del av scripts/extrahera_enkater.py, som beskriver formatet. Var i bladet
kolumnerna står avgör enkat_layout.py.
"""

import re
from pathlib import Path

from enkat_gemensam import (KOMMUN_RAD, RAW, RIKET_NAMN, SKOLENKATEN, fmt, frasatsmarke,
                            kod_text, normalisera, omgang_av, omrade_utan_nummer, tal)
from enkat_layout import las_layout
from program import KOMMUN_ORGNR, skola_av_enhet


def elevgrupp(t: str):
    if "elever" not in t:
        return None
    m = re.search(r"(?:åk|årskurs)\s*(\d)", t)
    if m:
        return "Elever", f"åk {m.group(1)}"
    if re.search(r"år\s*2", t):
        return "Elever", "gymnasiet år 2"
    return None


def lararegrupp(t: str):
    if "lärare" not in t and "pedagogisk personal" not in t:
        return None
    if re.search(r"gymn|gysk", t):
        return "Undervisande lärare", "gymnasieskola"
    if "grund" in t:
        return "Undervisande lärare", "grundskola"
    return None


def vardnadshavargrupp(t: str):
    if "vårdnadshavare" not in t and not re.search(r"\bvh\b", t):
        return None
    if re.search(r"förskoleklass|fklass", t):
        return "Vårdnadshavare", "förskoleklass"
    if re.search(r"anp|särskola|grundsär", t):
        return "Vårdnadshavare", "anpassad grundskola"
    if "grundskola" in t:
        return "Vårdnadshavare", "grundskola"
    return None


def respondentgrupp(titel):
    """(respondentgrupp, årskurs) ur bladets och rubrikcellens text."""
    t = normalisera(titel).lower()
    for grupp in (elevgrupp, lararegrupp, vardnadshavargrupp):
        svar = grupp(t)
        if svar:
            return svar
    raise ValueError(f"kan inte avgöra respondentgrupp ur: {titel!r}")


def ar_enhetskod(k):
    return bool(re.fullmatch(r"\d{7,8}", k))


def radtyp(celler, register):
    """Vad en rad är: ('riket'|'kommun'|'enhet'|'omatchad'|None, kod)."""
    text = [normalisera(c) for c in celler if isinstance(c, str)]
    if RIKET_NAMN in text:
        return "riket", ""
    koder = [kod_text(c) for c in celler if kod_text(c)]
    kod = next((k for k in koder if k in register), None)
    if kod:
        return "enhet", kod
    kandidat = [k for k in koder if ar_enhetskod(k)]
    if kandidat and ("Kungsbacka" in text or KOMMUN_RAD in text):
        # Kungsbacka som lägeskommun eller huvudman men en enhetskod som
        # registret inte känner till: loggas, inte tyst med eller bort.
        return "omatchad", kandidat[0]
    return ("kommun", "") if KOMMUN_RAD in text else (None, "")


def huvudman_och_orgnr(celler: list, namn: str) -> tuple:
    """Första texten som varken är skolans namn, Kungsbacka eller ett tal,
    och organisationsnumret (tio siffror)."""
    texter = [normalisera(c) for c in celler if isinstance(c, str)]
    huvudman = next((t for t in texter
                     if t not in ("", "Kungsbacka") and not t.isdigit() and t != namn), "")
    orgnr = [k for k in (kod_text(c) for c in celler) if re.fullmatch(r"\d{10}", k)]
    return huvudman, orgnr[-1] if orgnr else ""


def skolans_huvudman(huvudman: str, orgnr: str) -> str:
    if orgnr == KOMMUN_ORGNR:
        return KOMMUN_RAD
    return huvudman or ("orgnr " + orgnr if orgnr else "")


def radens_enhet(r: list, n: int, register: dict) -> dict:
    """Vad raden är och vem den gäller: typ, kod, namn, huvudman, orgnr
    och nivå."""
    celler = r[:n]
    typ, kod = radtyp(celler, register)
    namn = normalisera(r[n - 1]) if n >= 1 else ""
    huvudman, orgnr = huvudman_och_orgnr(celler[:n - 1], namn)
    rad = {"typ": typ, "kod": kod, "namn": namn, "huvudman": huvudman,
           "orgnr": orgnr, "niva": "skola"}
    if typ == "kommun":
        rad.update(namn=KOMMUN_RAD, huvudman=KOMMUN_RAD, niva="kommun", kod="")
    elif typ == "riket":
        rad.update(namn=RIKET_NAMN, huvudman="", niva="riket", kod="")
    elif typ == "enhet":
        rad["huvudman"] = skolans_huvudman(huvudman, orgnr)
    return rad


def cellvarde(r: list, c):
    return tal(r[c]) if c is not None and c < len(r) else None


def kommentar_for(v, antal) -> str:
    if v is not None:
        return ""
    return "inga svar" if antal == 0 else "ej redovisat (färre än fem svar eller prickat)"


def omradesposter(r: list, lay, grund: tuple) -> list:
    """En post per frågeområde med index på raden. Nöjdhetsfrågor m.fl.
    som saknar index ("bildar ej index") hoppas över. grund är fälten
    före och efter frågeområdets, ur grundpost()."""
    fore, efter = grund
    antal = cellvarde(r, lay.c_svar)
    frekvens = cellvarde(r, lay.c_frek)
    poster = []
    for c, omrade, fragor in lay.omraden:
        if "bildar ej index" in omrade:
            continue
        v = cellvarde(r, c)
        poster.append({
            **fore, "frågeområde_original": omrade_utan_nummer(omrade),
            "frågeområde_harmoniserat": "", "serie": "",
            "index_0_10": fmt(v), "index_original": fmt(v), "skala_original": "0-10",
            "antal_svar": "" if antal is None else str(int(antal)),
            "svarsfrekvens": fmt(frekvens), "frågesats": frasatsmarke(fragor),
            "kommentar": kommentar_for(v, antal), **efter,
        })
    return poster


def grundpost(rad: dict, blad: dict) -> tuple:
    """Fälten som är lika för radens alla frågeområden, de som står före
    frågeområdets och de som står efter."""
    return {
        "källa": SKOLENKATEN, "år": blad["ar"], "omgång": blad["omgang"],
        "nivå": rad["niva"], "skolenhetskod": rad["kod"],
        "skola_id": skola_av_enhet(rad["kod"]) if rad["kod"] else "",
        "skolnamn_vid_tillfället": rad["namn"], "huvudman": rad["huvudman"],
        "respondentgrupp": blad["grupp"], "årskurs": blad["arskurs"],
    }, {"källfil": blad["kallfil"], "orgnr": rad["orgnr"]}


def omatchad(rad: dict, blad: dict) -> dict:
    return {"omgång": blad["omgang"], "kod": rad["kod"], "namn": rad["namn"],
            "huvudman": rad["huvudman"], "källfil": blad["kallfil"]}


def bladet(rader: list, titel: str, kallfil: str) -> dict:
    """Omgången och respondentgruppen, ur mappen och bladets rubrik."""
    ar, omgang = omgang_av(Path(kallfil).parent.name)
    rubrikcell = next((normalisera(r[0]) for r in rader[:4]
                       if r and isinstance(r[0], str) and r[0].startswith("Skolenkäten")), "")
    grupp, arskurs = respondentgrupp(rubrikcell or titel)
    return {"ar": ar, "omgang": omgang, "grupp": grupp, "arskurs": arskurs,
            "kallfil": kallfil}


def med_index(poster: list) -> list:
    """Ett frågeområde utan index på någon rad i filen (VT 2015 redovisar
    bara medelvärden) har inget att visa; det tas bort i stället för att
    fylla CSV:en med tomma rader."""
    harindex = {p["frågeområde_original"] for p in poster if p["index_0_10"] != ""}
    return [p for p in poster if p["frågeområde_original"] in harindex]


def tolka_blad(rader, titel, register, kallfil):
    """Tolkar ett Excelblad. `rader` är bladets alla rader som tuplar och
    kallfil dess sökväg under data/enkater/raw/, vars mapp är omgången.
    Returnerar (poster, omatchade) där poster är dictar med KOLUMNER utom
    frågeområde_harmoniserat, som sätts senare ur mappningstabellen."""
    rader = list(rader)
    lay = las_layout(rader[:8])
    blad = bladet(rader, titel, kallfil)
    poster, omatchade = [], []
    for r in rader[lay.databorjan:]:
        if not r or all(c is None for c in r):
            continue
        rad = radens_enhet(r, lay.n, register)
        if rad["typ"] == "omatchad":
            omatchade.append(omatchad(rad, blad))
        elif rad["typ"]:
            poster += omradesposter(r, lay, grundpost(rad, blad))
    return med_index(poster), omatchade


def las_excel(sokvag, register):
    import openpyxl
    wb = openpyxl.load_workbook(sokvag, read_only=True)
    ws = wb.worksheets[0]
    rel = str(Path(sokvag).relative_to(RAW))
    try:
        return tolka_blad(ws.iter_rows(values_only=True), ws.title, register, rel)
    except ValueError as fel:
        raise ValueError(f"{rel}: {fel}") from fel
