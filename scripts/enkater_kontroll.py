"""Skolenkätens kommunrad räknad om ur de kommunala skolornas enheter.

Hör till build_enkater.py, vars docstring beskriver kontrollen.
"""

from enkater_grupper import GRUPP_AV

# Viktat medelindex över kommunala enheter mot kommunraden, i indexpoäng.
# Skolinspektionen avrundar till en decimal och prickar enheter med färre än
# fem svar ur enhetslistan men inte ur kommunraden, så en liten skillnad är
# väntad.
TOLERANS = 0.35


def nyckel(r):
    return (GRUPP_AV[(r["respondentgrupp"], r["årskurs"])], int(r["år"]),
            r["serie"], r["omgång"])


def kommunala_enheter(rader):
    """Skolenkätens kommunala enhetsrader med antal svar, per nyckel."""
    komm = {}
    for r in rader:
        if (r["källa"] == "Skolenkäten" and r["nivå"] == "skola"
                and r["huvudman"] == "Kungsbacka kommun" and r["antal_svar"] != ""):
            komm.setdefault(nyckel(r), []).append(r)
    return komm


def kommunrader(rader):
    return {nyckel(r): r for r in rader
            if r["källa"] == "Skolenkäten" and r["nivå"] == "kommun"}


def gar_att_rakna_om(enheter, k):
    """Något värde är dolt: då går kommunens inte att räkna om."""
    med_svar = [e for e in enheter if int(e["antal_svar"]) > 0]
    return bool(med_svar) and k["index_0_10"] != "" and all(
        e["index_0_10"] != "" for e in med_svar)


def viktat_index(enheter):
    med_vard = [(float(e["index_0_10"]), int(e["antal_svar"]))
                for e in enheter if int(e["antal_svar"]) > 0]
    return sum(v * n for v, n in med_vard) / sum(n for _, n in med_vard)


def kontrollera_raden(nyckel, enheter, k):
    """Enheter med färre än fem svar prickas ur värdet men räknas i
    kommunens summa, och en enhet som saknas i registret syns inte här
    alls: antalet får därför inte överstiga kommunens, men får vara lägre."""
    n_enh = sum(int(e["antal_svar"]) for e in enheter)
    n_kom = int(k["antal_svar"])
    if n_enh > n_kom:
        raise SystemExit(f"{nyckel}: enheterna har {n_enh} svar, kommunen {n_kom}")
    vikt = viktat_index(enheter)
    if abs(vikt - float(k["index_0_10"])) > TOLERANS and n_enh >= 0.95 * n_kom:
        raise SystemExit(
            f"{nyckel}: viktat index {vikt:.2f} mot kommunens {k['index_0_10']}")


def kontrollera_kommunraden(rader):
    """Se modulens docstring i build_enkater.py, avsnittet Kontroll."""
    kommunrad = kommunrader(rader)
    for n, enheter in kommunala_enheter(rader).items():
        k = kommunrad.get(n)
        if k is not None and gar_att_rakna_om(enheter, k):
            kontrollera_raden(n, enheter, k)
