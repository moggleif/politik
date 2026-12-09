"""Kullarna i build_kull.py: antagningen år X mot avgången år X+3, med status.

Varje rad får en status per sida, så att sidan kan skilja på riktiga
värden, sekretess (dubbelprickning), år utan rapport och år som ännu
inte hunnit inträffa.
"""

from program import FORSKJUTNING

EXAMENSFALT = ("betygspoangExamen", "andelExamen", "andelGrundlBehorighet",
               "antal", "skola")


def antagningsstatus(mp: dict, merit: dict, antagning: int) -> dict:
    if antagning not in merit["ar"]:
        return {"status": "rapport_saknas"}
    mv = mp["varden"].get(str(antagning))
    if mv is None:
        return {"status": "ingen_antagning"}
    return {"status": "ok", "medel": mv["medel"],
            "inriktningar": mv["antal"], "skola": mv["skola"]}


def examensstatus(su: dict, slut: dict, examen: int) -> dict:
    if examen > max(slut["ar"]):
        return {"status": "framtid"}
    if examen not in slut["ar"]:
        return {"status": "rapport_saknas"}
    sv = su["varden"].get(str(examen))
    if sv is None:
        return {"status": "ej_redovisad"}
    if sv.get("betygspoang") is None:
        # Raden finns men är dubbelprickad: färre än tio elever
        return {"status": "sekretess", "antal": sv.get("antal")}
    return {"status": "ok", "betygspoang": sv["betygspoang"],
            **{falt: sv.get(falt) for falt in EXAMENSFALT}}


def mitt_i_serien(mp: dict, antagning: int) -> bool:
    merit_ar = sorted(int(a) for a in mp["varden"])
    return bool(merit_ar) and merit_ar[0] < antagning < merit_ar[-1]


def behall(m: dict, s: dict, mitt_i: bool) -> bool:
    """Rader där båda sidorna är tomma därför att utbildningen inte fanns
    säger ingenting och hoppas över. En saknad rapport mitt i en i övrigt
    obruten serie ska synas som en lucka, inte försvinna: den raden behålls.
    """
    if m["status"] == "ok" or s["status"] in ("ok", "sekretess"):
        return True
    return m["status"] == "rapport_saknas" and mitt_i


def kohorter_for(mp: dict, su: dict, merit: dict, slut: dict) -> list:
    """Kullarna för ett programpar: antagningen år X mot avgången år X+3."""
    rader = []
    for antagning in range(min(merit["ar"]), max(merit["ar"]) + 1):
        examen = antagning + FORSKJUTNING
        m = antagningsstatus(mp, merit, antagning)
        s = examensstatus(su, slut, examen)
        if behall(m, s, mitt_i_serien(mp, antagning)):
            rader.append({"antagningsar": antagning, "examensar": examen,
                          "antagning": m, "examen": s})
    return rader
