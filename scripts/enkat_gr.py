"""Läsaren för den regiongemensamma elevenkäten: GR:s PDF-rapporter.

Del av scripts/extrahera_enkater.py, som beskriver formatet och skalorna.
"""

import re
from collections import defaultdict
from pathlib import Path

from enkat_gemensam import GR, KOMMUN_RAD, RAW, fmt, normalisera, tal

# Skalan per år, såsom rapporten själv anger den. "Index" och "Medelvärde"
# är rapportens egna ord för samma 0–100-tal; 2023 redovisades i stället
# på 0–10 "likt i Skolinspektionens enkät".
SKALOR = {
    2022: ("0-100", "Indexvärde"),
    2023: ("0-10", "Indexvärde"),
    2024: ("0-100", "Medelvärde"),
    2025: ("0-100", "Medelvärde"),
    2026: ("0-100", "Medelvärde"),
}


def gr_arskurs(filnamn):
    """Årskursen ur rapportens filnamn, eller None för de rapporter som
    inte ingår (anpassad grund- och gymnasieskola). Filnamnen har gjorts
    ASCII-säkra vid nedladdningen: "Grundskola åk 5" blir
    "Grundskola_a_k_5" (å blir "a" plus ett blanksteg) och 2023 års
    "årskurs" blir "_rskurs" (å försvinner)."""
    n = re.sub(r"[_\s]+", " ", filnamn.lower())
    if re.search(r"anpassad|s rskola|s rskolan|sa rskola|sa rskolan", n):
        return None
    m = re.search(r"(?:\ba k|\ba? ?rskurs) (\d)\b", n)
    if m and m.group(1) in "258":
        return f"åk {m.group(1)}"
    if re.search(r"gymnasieskolan? (?:a )?r 2", n):
        return "gymnasiet år 2"
    return None


def rubrikord(ord_, y_rad, x_forsta):
    """De ord som är rubrik till talkolumnerna: raderna närmast ovanför
    dataraden, uppåt så länge ingen ord på raden börjar till vänster om
    första talkolumnen. Rapportens inledningsmening ("Medelvärde per enhet
    för respektive frågeområde …") börjar vid vänstermarginalen och stoppar
    därför uppgången, hur många rader den än bryts över – rubrikerna är
    centrerade över talen och börjar aldrig så långt åt vänster."""
    ovan = [o for o in ord_ if o["top"] < y_rad]
    rader = defaultdict(list)
    for o in ovan:
        rader[round(o["top"] / 2)].append(o)
    ut = []
    for nyckel in sorted(rader, reverse=True):
        if any(o["x0"] < x_forsta - 80 for o in rader[nyckel]):
            break
        ut += rader[nyckel]
    return ut


def rubrikkolumner(ord_, x_tal):
    """Rubrikerna för en tabell med talkolumner på x-lägena `x_tal`.
    Varje rubrikord hör till den kolumn vars mittpunkt ligger närmast;
    orden i en kolumn läses uppifrån och ned."""
    kol = defaultdict(list)
    for o in ord_:
        mitt = (o["x0"] + o["x1"]) / 2
        i = min(range(len(x_tal)), key=lambda k: abs(x_tal[k] - mitt))
        kol[i].append(o)
    ut = []
    for i in range(len(x_tal)):
        ordlista = sorted(kol[i], key=lambda o: (round(o["top"] / 3), o["x0"]))
        ut.append(normalisera(" ".join(o["text"] for o in ordlista)))
    return ut


# Raden för regionen heter "GR" i de flesta rapporter och "Göteborgsregionen"
# i 2022 års.
REGIONENS_NAMN = {"GR": "GR", "Göteborgsregionen": "GR", "Kungsbacka": "Kungsbacka"}

# Rubriker som PDF:en bryter mitt i ordet ("Argumentati" / "on").
RUBRIKFEL = {"Argumentati on": "Argumentation"}


def rensa_rubrik(text):
    for fel, ratt in RUBRIKFEL.items():
        text = text.replace(fel, ratt)
    return text


def raderna(ord_: list) -> dict:
    """Orden grupperade per rad, på halva punkter."""
    rader = defaultdict(list)
    for o in ord_:
        rader[round(o["top"] / 2)].append(o)
    return rader


def enheternas_rader(ord_: list) -> dict:
    """{GR|Kungsbacka: radens ord från vänster} för rader som börjar med
    enhetens namn följt av ett tal."""
    rader = raderna(ord_)
    ut = {}
    for nyckel in sorted(rader):
        orden = sorted(rader[nyckel], key=lambda o: o["x0"])
        forst = REGIONENS_NAMN.get(orden[0]["text"])
        if forst and len(orden) > 1 and tal(orden[1]["text"]) is not None:
            ut[forst] = orden
    return ut


def talen(orden: list) -> list:
    return [o for o in orden[1:] if tal(o["text"]) is not None]


def tolka_enhetssida(ord_):
    """Ur ett sidas ord: rubrikerna och värdena för raderna i `enhet_namn`
    i tabellen "Frågeområde per enhet". Returnerar (rubriker, {enhet: [tal]})
    eller None om sidan inte har tabellen. Orden är pdfplumbers
    (x0, x1, top, bottom, text)."""
    if not any(o["text"] == "Frågeområde" for o in ord_):
        return None
    rad_per_enhet = enheternas_rader(ord_)
    if "GR" not in rad_per_enhet:
        return None
    gr = rad_per_enhet["GR"]
    x_tal = [(o["x0"] + o["x1"]) / 2 for o in talen(gr)]
    rubr = [rensa_rubrik(r) for r in
            rubrikkolumner(rubrikord(ord_, gr[0]["top"] - 1, x_tal[0]), x_tal)]
    varden = {}
    for namn, orden in rad_per_enhet.items():
        tal_ord = talen(orden)
        varden[namn] = [tal(o["text"]) for o in tal_ord]
        if len(tal_ord) != len(x_tal):
            raise ValueError(f"{namn}: {len(tal_ord)} tal men {len(x_tal)} kolumner")
    return rubr, varden


def enhetstabeller(sidor) -> list:
    """(rubriker, värden) för varje sida med tabellen "Frågeområde per
    enhet". sidor ger (sidans text, sidans ord) – orden hämtas bara för
    sidor vars text börjar med tabellens rubrik."""
    tabeller = []
    for text, hamta_ord in sidor:
        if "per enhet" not in text.split("\n")[0] and "per enhet" not in text[:200]:
            continue
        res = tolka_enhetssida(hamta_ord())
        if res is not None:
            tabeller.append(res)
    return tabeller


def omradena(tabeller: list, sokvag) -> list:
    """Alla (frågeområde, {GR: v, Kungsbacka: v}). En tabell utan
    Kungsbacka betyder att kommunen inte deltog i den här rapporten
    (årskurs och år då Skolinspektionen mäter i stället)."""
    if not tabeller:
        raise ValueError(f"{sokvag}: hittade ingen tabell 'Frågeområde per enhet'")
    ut = []
    for rubr, varden in (t for t in tabeller if "Kungsbacka" in t[1]):
        for i, r in enumerate(rubr):
            if not r:
                raise ValueError(f"{sokvag}: kolumn {i} utan rubrik")
            ut.append((r, {k: v[i] for k, v in varden.items()}))
    return ut


def las_gr_pdf(sokvag):
    """Alla (frågeområde, {GR: v, Kungsbacka: v}) i en GR-rapport. Tal som
    inte går att tolka eller kolumner utan rubrik stoppar inläsningen."""
    import pdfplumber
    with pdfplumber.open(sokvag) as pdf:
        sidor = (((s.extract_text() or ""),
                  lambda s=s: s.extract_words(keep_blank_chars=False, use_text_flow=False))
                 for s in pdf.pages)
        return omradena(enhetstabeller(sidor), sokvag)


def skalkommentar(skala: str, ordet: str) -> str:
    if skala == "0-100":
        return f"skalbyte: {ordet.lower()} 0–100 delat med 10"
    return "skala 0–10 endast detta år"


def gr_post(rapport: dict, omrade: str, enhet: str, varde: float) -> dict:
    skala, ordet = rapport["skala"]
    delare = 10.0 if skala == "0-100" else 1.0
    kommunen = enhet == "Kungsbacka"
    return {
        "källa": GR, "år": rapport["ar"], "omgång": str(rapport["ar"]),
        "nivå": "kommun" if kommunen else "region",
        "skolenhetskod": "", "skola_id": "",
        "skolnamn_vid_tillfället": KOMMUN_RAD if kommunen else "GR (13 kommuner)",
        "huvudman": "inkl. fristående skolor i kommunen",
        "respondentgrupp": "Elever", "årskurs": rapport["arskurs"],
        "frågeområde_original": omrade, "frågeområde_harmoniserat": "",
        "serie": "", "index_0_10": fmt(varde / delare), "index_original": fmt(varde),
        "skala_original": skala, "antal_svar": "", "svarsfrekvens": "",
        "frågesats": f"gr-{skala}-{ordet.lower()}", "kommentar": skalkommentar(skala, ordet),
        "källfil": rapport["kallfil"],
    }


def gr_poster(sokvag):
    """Poster för Kungsbacka och GR ur en rapport."""
    ar = int(Path(sokvag).parent.name)
    arskurs = gr_arskurs(Path(sokvag).name)
    if arskurs is None:
        return []
    rapport = {"ar": ar, "arskurs": arskurs, "skala": SKALOR[ar],
               "kallfil": str(Path(sokvag).relative_to(RAW))}
    return [gr_post(rapport, omrade, enhet, v[enhet])
            for omrade, v in las_gr_pdf(sokvag) for enhet in ("Kungsbacka", "GR")
            if v.get(enhet) is not None]
