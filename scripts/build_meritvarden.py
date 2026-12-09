#!/usr/bin/env python3
"""Bygger docs/data-meritvarden.json av data/antagning/antagning_*.json.

Varje inläst rapport är en årgång av GR:s slutantagning. Här sätts
årgångarna ihop till tidsserier per utbildning, vilket kräver att samma
utbildning känns igen från år till år trots att rapporterna skrivit
namnen olika. Tre saker skiljer sig åt:

  programkoden   "Barn- och fritidsprogrammet BF" (2017–2024) mot
                 "Barn- och fritidsprogrammet" (2025–)
  ordföljden     "Särskild variant inom det estetiska området, bild" mot
                 "Bild, Särskild variant inom det estetiska området"
  stavningen     "lärling" mot "Lärling", "anställd lärling" mot "Anställd
                 lärling", och inriktningar som upprepar programnamnet

Ett program eller en inriktning som bytt namn normaliseras till samma
serie. Handels- och administrationsprogrammet ersattes 2021 av
Försäljnings- och serviceprogrammet, och reformerna 2021 och 2025 döpte om
flera inriktningar. Raderna förs ihop under det namn som gäller i dag så
att serien går att följa över tid – det är en räkneregel, inte ett
påstående om att utbildningen är densamma före och efter. Vilket namn som
gällde vilket år följer med i utdatan, så att sidan kan skriva ut det.

Där två skilda inriktningar förs ihop till en serie är det inte ens en
normalisering utan en analyskonvention; se INRIKTNING_BYTT_NAMN nedan.

Körs:  python3 scripts/build_meritvarden.py
"""

import re
import unicodedata
from pathlib import Path

from filer import lasa_json, skriv_json
from meritvarden_ar import forandring, per_typ, sammanfattning_per_ar, utdata
from meritvarden_program import normalisera_program
from program import PROGRAM_BYTT_NAMN, typ_av  # noqa: F401 – delade listor

ROT = Path(__file__).resolve().parent.parent

# Programnamn som behöver städas innan de matchar de delade listorna i
# program.py.
PROGRAM_ALIAS = {
    # 2017 skrev in hela lärlingsupplägget i programnamnet
    "Industritekniska programmet (Svensk Gymnasial lärlingsutbildning "
    "med anställning, GLA)": "Industritekniska programmet",
    # 2025 och 2026 skriver introduktionsprogrammets del som en del av namnet
    "Introduktionsprogram, Programinriktat val": "Introduktionsprogram",
    "Introduktionsprogram Programinriktat val": "Introduktionsprogram",
    "Introduktionsprogram Yrkesintroduktion": "Introduktionsprogram",
}

# Inriktningsnamn som betyder samma sak men skrivits olika mellan åren.
# Nyckeln är normaliserad (gemener, utan skiljetecken) – se nyckla().
INRIKTNING_ALIAS = {
    "larling": "Lärling",
    "anstalld larling": "Anställd lärling",
    "svensk gymnasial larlingsutbildning med anstallning gla": "Anställd lärling",
    "hotell och turism": "",
    "forsaljnings och service": "",
    "vard och omsorg": "",
}


# Inriktningar som förs till samma serie. Nyckeln är programmet och
# inriktningens namn som det stod förr (normaliserat); värdet är namnet som
# gäller i dag.
#
# Två rader kan peka på samma nya namn, och då är det inte längre en
# normalisering utan en ANALYSKONVENTION: 2021 års reform slog ihop
# pedagogiskt och socialt arbete till en inriktning, och på samma sätt
# hotell- och turismprogrammets och försäljnings- och serviceprogrammets
# lärlingsspår. Före reformen var det två utbildningar med var sin
# antagning och var sin antagningspoäng. Att räkna dem som en serie gör
# serien följbar över tid – det säger inte att utbildningarna var
# desamma. Konventionen står utskriven på metodsidan, och ett test kräver
# att varje sådan sammanslagning finns dokumenterad där.
#
# Till skillnad från programnamnen förs de gamla raderna INTE ihop till en
# rad i utbildningslistan. Där ska varje rad stå kvar som rapporten skrev
# den, med sin egen antagningspoäng – 2017 gick det att söka till
# pedagogiskt och till socialt arbete var för sig, och de hade olika
# antagning. Namnet används i stället när inriktningarna vägs ihop till
# serier, precis som flera inriktningar under samma program vägs ihop.
INRIKTNING_BYTT_NAMN = {
    ("Barn- och fritidsprogrammet", "pedagogiskt arbete larling"):
        "Pedagogiskt och socialt arbete, Lärling",
    ("Barn- och fritidsprogrammet", "socialt arbete larling"):
        "Pedagogiskt och socialt arbete, Lärling",
    ("Bygg- och anläggningsprogrammet", "platslageri larling"):
        "Byggnadsplåtslageri, Lärling",
    ("Fordons- och transportprogrammet", "karosseri och lackering larling"):
        "Fordonsskadeteknik och lackering, Lärling",
    # Programmets lärlingsspår hette efter sina inriktningar så länge det var
    # Handels- och administrationsprogrammet; sedan 2022 finns bara ett spår.
    ("Försäljnings- och serviceprogrammet", "handel och service larling"): "Lärling",
    ("Försäljnings- och serviceprogrammet", "administrativ service larling"): "Lärling",
    ("Hotell- och turismprogrammet", "hotell och konferens larling"): "Lärling",
    ("Hotell- och turismprogrammet", "turism och resor larling"): "Lärling",
    ("Naturbruksprogrammet", "hasthallning"): "Hästhållning, Lärling",
}


def nyckla(text: str) -> str:
    """Jämförbar form: gemener, utan accenter och skiljetecken."""
    t = unicodedata.normalize("NFKD", text.lower())
    t = "".join(c for c in t if not unicodedata.combining(c))
    t = re.sub(r"[^a-z0-9 ]+", " ", t)
    return " ".join(t.split())


def dela_utbildning(text: str):
    """Delar "Program KOD - Inriktning" i program, inriktning och årets namn.

    Tredje värdet är det programnamn rapporten använde, om det skiljer sig
    från det namn programmet går under i dag.
    """
    text = text.strip()
    m = re.match(r"^(.*?)\s([A-ZÅÄÖ]{2})(?:\s*-\s*(.*))?$", text)
    if m:
        program, inriktning = m.group(1).strip(), (m.group(3) or "").strip()
    elif " - " in text:
        program, inriktning = (d.strip() for d in text.split(" - ", 1))
    else:
        program, inriktning = text, ""

    program = PROGRAM_ALIAS.get(program, program)
    aretsnamn = program
    program = PROGRAM_BYTT_NAMN.get(program, program)

    # En inriktning som bara upprepar programnamnet är ingen inriktning –
    # varken hela inriktningen ("Vård- och omsorgsprogrammet") eller en del
    # av den ("Försäljnings- och serviceprogrammet, lärling").
    delar = [d.strip() for d in inriktning.split(",") if d.strip()]
    delar = [d for d in delar if nyckla(d) != nyckla(aretsnamn)]
    inriktning = ", ".join(delar)
    inriktning = INRIKTNING_ALIAS.get(nyckla(inriktning), inriktning)
    return program, inriktning, (aretsnamn if aretsnamn != program else None)


# "Anställd lärling" och "lärling" hölls tidigare ihop av ett alias här,
# med motiveringen att rapporterna bara skrivit om samma sak. Det stämmer
# inte: Vård- och omsorgsprogrammet står som "Anställd lärling" också i
# 2025 och 2026 års rapporter, samtidigt som de industritekniska
# lärlingsutbildningarna på Elof bytte från "anställd lärling" (2019–2024)
# till "Lärling" (2025–). GR skiljer alltså på formerna, och gymnasial
# lärlingsanställning är en egen utbildningsform med anställningsavtal.
# Serierna hålls därför isär och bryts där formen byts.


def inriktningsnyckel(inriktning: str) -> str:
    """Samma inriktning oavsett i vilken ordning delarna skrivits.

    "Särskild variant inom det estetiska området, bild" och "Bild, Särskild
    variant inom det estetiska området" är samma rad hos GR, skriven i
    olika ordning olika år. Ren normalisering av stavning.
    """
    return " | ".join(sorted(nyckla(d) for d in inriktning.split(",") if d.strip()))


def arsvarde(rad: dict, aretsnamn) -> dict:
    return {
        # Namnet rapporten använde, när programmet sedan bytt namn
        "namn": aretsnamn,
        "medel": rad["medelmeritvarde"],
        "poang": rad["antagningspoang"],
        "kod": rad["antagningspoangKod"],
        "utanPlatser": rad["utanLedigaPlatser"],
    }


def las_rad(serier: dict, rad: dict, ar: str) -> str:
    """Lägger radens år i sin serie och ger programmets namn."""
    program, inriktning, aretsnamn = dela_utbildning(rad["utbildning"])
    nyckel = (rad["skola"], program, inriktningsnyckel(inriktning))
    serie = serier.setdefault(nyckel, {
        "skola": rad["skola"],
        "program": program,
        "inriktning": inriktning,
        "typ": typ_av(program),
        "varden": {},
    })
    # Senaste årets stavning vinner – den är den som gäller i dag.
    serie["inriktning"] = inriktning
    # Namnet inriktningen går under i dag, som serierna grupperas på
    serie["inriktningNu"] = INRIKTNING_BYTT_NAMN.get(
        (program, nyckla(inriktning)), inriktning)
    serie["varden"][ar] = arsvarde(rad, aretsnamn)
    return program


def samla_serier(argangar: list) -> tuple:
    """En serie per (skola, program, inriktningsnyckel), och okända program."""
    serier, okanda = {}, set()
    for argang in argangar:
        for rad in argang["utbildningar"]:
            program = las_rad(serier, rad, str(argang["ar"]))
            if typ_av(program) == "okant":
                okanda.add(program)
    return serier, okanda


def bygg(argangar: list) -> tuple:
    ar_lista = sorted(a["ar"] for a in argangar)
    serier, okanda = samla_serier(argangar)
    utbildningar = forandring(serier)
    return utdata({
        "ar": ar_lista,
        "program": normalisera_program(utbildningar),
        "utbildningar": utbildningar,
        "sammanfattning": sammanfattning_per_ar(utbildningar, ar_lista),
        "perTyp": per_typ(utbildningar, ar_lista),
    }, argangar), okanda


def main() -> None:
    filer = sorted((ROT / "data" / "antagning").glob("antagning_*.json"))
    if not filer:
        raise SystemExit("Hittar inga filer i data/antagning/")
    argangar = [lasa_json(f) for f in filer]

    ut, okanda = bygg(argangar)
    for program in sorted(okanda):
        print(f"VARNING: okänt program {program!r} – kontrollera inläsningen")

    utfil = ROT / "docs" / "data-meritvarden.json"
    skriv_json(utfil, ut)

    med_serie = sum(1 for u in ut["utbildningar"] if u["antalArMedMedel"] >= 2)
    print(f"Skrev {utfil.name}: {len(ut['ar'])} år ({ut['ar'][0]}–{ut['ar'][-1]}), "
          f"{len(ut['utbildningar'])} utbildningar, "
          f"{med_serie} med mätvärden för minst två år")


if __name__ == "__main__":
    main()
