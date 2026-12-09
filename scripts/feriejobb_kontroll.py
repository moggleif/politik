"""Kontrollerna av feriejobbens indata: varje tal ska stå i sitt citat.

Hör till build_feriejobb.py, vars docstring säger varför bygget hellre
stannar än sparar ett tal som inte går att belägga.
"""

import re

from feriejobb_delar import MATTKODER

ISO = re.compile(r"^\d{4}-\d{2}-\d{2}$")

# Handlingarna skriver små tal med bokstäver: "fyra feriearbetare".
TALORD = {1: "en", 2: "två", 3: "tre", 4: "fyra", 5: "fem", 6: "sex",
          7: "sju", 8: "åtta", 9: "nio", 10: "tio", 11: "elva", 12: "tolv"}


def star_i(tal, text):
    if re.search(r"(?<!\d)" + str(tal) + r"(?!\d)", text):
        return True
    return tal in TALORD and re.search(r"\b" + TALORD[tal] + r"\b", text, re.I) is not None


def stoppa_om(villkor, text):
    if villkor:
        raise SystemExit(text)


def unik(nyckel, sedda: set, text: str) -> None:
    """Stannar om nyckeln redan setts, och lägger annars till den."""
    stoppa_om(nyckel in sedda, text)
    sedda.add(nyckel)


def kontrollera_kalla(k):
    namn = f"Källan {k['id']}"
    stoppa_om(not str(k.get("url", "")).startswith("https://"), f"{namn} saknar https-adress")
    stoppa_om(k["original"] is not None and not k["original"].startswith("https://"),
              f"{namn}: originalet ska vara en https-adress eller null")
    stoppa_om(not k.get("namnd"), f"{namn} saknar nämnd")
    stoppa_om(not ISO.match(k["mote"]), f"{namn}: mötet ska vara ÅÅÅÅ-MM-DD")


def kontrollera_kallor(kallor):
    ut = {}
    for k in kallor:
        stoppa_om(k["id"] in ut, f"Källan {k['id']} finns två gånger")
        kontrollera_kalla(k)
        ut[k["id"]] = k
    return ut


def kontrollera_citat(namn, tal, citat):
    for d in tal:
        stoppa_om(not star_i(d, citat), f"{namn}: {d} står inte i citatet")


def kontrollera_uppgift(u, kallor):
    namn = f"{u.get('ar')} {u.get('matt')} ({u.get('kalla')})"
    stoppa_om(u["matt"] not in MATTKODER, f"{namn}: okänt mått")
    stoppa_om(u["kalla"] not in kallor, f"{namn}: källan finns inte")
    stoppa_om(not isinstance(u["varde"], int) or u["varde"] < 0,
              f"{namn}: talet ska vara ett heltal")
    delar = u.get("delar") or [u["varde"]]
    stoppa_om(sum(delar) != u["varde"], f"{namn}: delarna {delar} blir inte {u['varde']}")
    kontrollera_citat(namn, delar, u["citat"])


def kontrollera_uppgifter(uppgifter, kallor):
    sedda = set()
    for u in uppgifter:
        kontrollera_uppgift(u, kallor)
        unik((u["ar"], u["matt"], u["kalla"]), sedda,
             f"{u['ar']} {u['matt']}: källan {u['kalla']} ger två tal")


def kontrollera_enkatar(a, kallor, fragor):
    stoppa_om(a["kalla"] not in kallor, f"Enkäten {a['ar']}: källan finns inte")
    stoppa_om(sorted(a["medel"]) != sorted(fragor), f"Enkäten {a['ar']}: frågorna stämmer inte")
    for v in a["medel"].values():
        stoppa_om(not 1 <= v <= 5, f"Enkäten {a['ar']}: {v} ligger utanför skalan 1–5")


def kontrollera_enkat(enkat, kallor):
    fragor = [f["id"] for f in enkat["fragor"]]
    sedda = set()
    for a in enkat["ar"]:
        unik(a["ar"], sedda, f"Enkäten {a['ar']} finns två gånger")
        kontrollera_enkatar(a, kallor, fragor)


def kontrollera_noter(noter, kallor):
    for n in noter:
        namn = f"Noten {n.get('ar')} {n.get('matt')} ({n.get('kalla')})"
        stoppa_om(n["matt"] not in MATTKODER + ["enkat"], f"{namn}: okänt mått")
        stoppa_om(n["kalla"] not in kallor, f"{namn}: källan finns inte")
        for tal in re.findall(r"\d+", n["text"]):
            stoppa_om(not star_i(int(tal), n["citat"]), f"{namn}: {tal} står inte i citatet")


def kontrollera_forvaltningar(rader, kallor):
    sedda = set()
    for u in rader:
        namn = f"{u.get('forvaltning')} {u.get('ar')} ({u.get('kalla')})"
        stoppa_om(u["kalla"] not in kallor, f"{namn}: källan finns inte")
        unik((u["forvaltning"], u["ar"]), sedda,
             f"{namn}: förvaltningen har redan ett tal det året")
        stoppa_om(not isinstance(u["varde"], int) or not star_i(u["varde"], u["citat"]),
                  f"{namn}: {u['varde']} står inte i citatet")
