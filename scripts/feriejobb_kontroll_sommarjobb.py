"""Kontrollerna av sommarjobben: grupperna, åldrarna och talen i citaten.

Hör till build_feriejobb.py.
"""

from feriejobb_kontroll import star_i, stoppa_om, unik

SOMMARFALT = ("varde", "behov", "tillganglighet")


def kontrollera_grupp(g, kallor):
    stoppa_om((g["alder_kalla"] is None) != (g["alder_citat"] is None),
              f"Gruppen {g['id']}: åldern har källa utan citat eller tvärtom")
    stoppa_om(g["alder_kalla"] is not None and g["alder_kalla"] not in kallor,
              f"Gruppen {g['id']}: ålderskällan finns inte")


def kontrollera_grupper(grupper, kallor):
    ut = set()
    for g in grupper:
        unik(g["id"], ut, f"Gruppen {g['id']} finns två gånger")
        kontrollera_grupp(g, kallor)
    return ut


def kontrollera_falt(namn, u):
    for falt in SOMMARFALT:
        if falt in u:
            stoppa_om(not isinstance(u[falt], int) or u[falt] < 0,
                      f"{namn}: {falt} ska vara ett heltal")
            stoppa_om(not star_i(u[falt], u["citat"]), f"{namn}: {u[falt]} står inte i citatet")


def kontrollera_sommarjobb(sj, kallor):
    grupper = kontrollera_grupper(sj["grupper"], kallor)
    sedda = set()
    for u in sj["uppgifter"]:
        namn = f"{u.get('ar')} {u.get('grupp')} ({u.get('kalla')})"
        stoppa_om(u["grupp"] not in grupper, f"{namn}: okänd grupp")
        stoppa_om(u["kalla"] not in kallor, f"{namn}: källan finns inte")
        unik((u["ar"], u["grupp"]), sedda, f"{namn}: gruppen har redan en uppgift det året")
        kontrollera_falt(namn, u)
