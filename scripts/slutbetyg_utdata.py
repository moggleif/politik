"""Sammanfattningen per år, programgrupperna och källorna i data-slutbetyg.json.

Hör till build_slutbetyg.py.
"""

MATTNAMN = {
    "betygspoang": "Genomsnittlig betygspoäng, samtliga avgångselever",
    "betygspoangExamen": "Genomsnittlig betygspoäng, elever med examen",
    "andelExamen": "Andel (%) med gymnasieexamen",
    "andelGrundlBehorighet": "Andel (%) med grundläggande högskolebehörighet",
}

KALLFALT = ("ar", "lasar", "rapportTitel", "kalla", "kallaUrl",
            "statistikUrl", "lokalFil", "hamtad")


def med_examen(alla):
    """Antalet med examen, räknat ur andelen. Null när andelen saknas."""
    if alla["andelExamen"] is None:
        return None
    return round(alla["antal"] * alla["andelExamen"] / 100)


def arssumma(ar, alla, utbildningar):
    """Ett års rad ur rapportens summering för samtliga nationella program.

    Antalet elever utan examen räknas fram ur andelen, så att avsnittet kan
    visa hela årskullen som staplar.
    """
    redovisade = [u for u in utbildningar if str(ar) in u["varden"]]
    med_poang = [u for u in redovisade
                 if u["varden"][str(ar)]["betygspoang"] is not None]
    examen = med_examen(alla)
    return {
        "ar": ar,
        "antal": alla["antal"],
        **{matt: alla[matt] for matt in MATTNAMN},
        "medExamen": examen,
        "utanExamen": alla["antal"] - examen if examen is not None else None,
        "antalProgram": len(redovisade),
        "programMedPoang": len(med_poang),
    }


def sammanfattning(ar_lista, grupper, utbildningar):
    """Sammanfattning per år för hela kommunen; år utan elevtal hoppas över."""
    rader = []
    for ar in ar_lista:
        alla = grupper.get("alla", {}).get(str(ar))
        if alla and alla["antal"] is not None:
            rader.append(arssumma(ar, alla, utbildningar))
    return rader


def per_typ(grupper):
    """Yrkesprogram mot högskoleförberedande, per år, hela kommunen.

    Också ur rapportens egen summering – den räknar med de program som är
    för små för att redovisas var för sig.
    """
    ut = []
    for grupp in ("hogskoleforberedande", "yrkesprogram"):
        varden = {a: v for a, v in grupper.get(grupp, {}).items()
                  if v["betygspoang"] is not None}
        if varden:
            ut.append({"typ": grupp, "varden": varden})
    return ut


def kallor(argangar):
    return [{f: a[f] for f in KALLFALT}
            for a in sorted(argangar, key=lambda a: a["ar"])]
