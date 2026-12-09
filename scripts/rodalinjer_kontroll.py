"""Kontrollerna i build_rodalinjer.py: partierna, frågorna och beskeden som
får förekomma, och allt som stoppar bygget.

Kontrollerna går i samma ordning som de står i build_rodalinjer.py:s
docstring, och det första felet stoppar bygget.
"""

import re

# Ordningen är riksdagens vanliga, från vänster till höger.
PARTIER = [
    ("v", "V", "Vänsterpartiet"),
    ("s", "S", "Socialdemokraterna"),
    ("mp", "MP", "Miljöpartiet"),
    ("c", "C", "Centerpartiet"),
    ("l", "L", "Liberalerna"),
    ("kd", "KD", "Kristdemokraterna"),
    ("m", "M", "Moderaterna"),
    ("sd", "SD", "Sverigedemokraterna"),
]
KODER = [p[0] for p in PARTIER]

FRAGOR = [
    ("regera", "I regering",
     "Kan partiet i raden sitta i samma regering som partiet i kolumnen?"),
    ("samarbeta", "Samarbeta",
     "Kan partiet i raden rösta ja till och stödja en regering som innehåller "
     "partiet i kolumnen?"),
]
FRAGEKODER = [f[0] for f in FRAGOR]
SVAR = ("ja", "nej", "oklart")
ISO = re.compile(r"^\d{4}-\d{2}-\d{2}$")


def kontrollera_kalla(k, kallor):
    if k["id"] in kallor:
        raise SystemExit(f"Källan {k['id']} finns två gånger")
    if not str(k.get("url", "")).startswith("https://"):
        raise SystemExit(f"Källan {k['id']} saknar https-adress")
    if k.get("datum") is not None and not ISO.match(k["datum"]):
        raise SystemExit(f"Källan {k['id']}: datum ska vara ÅÅÅÅ-MM-DD eller null")


def kallregister(indata):
    kallor = {}
    for k in indata["kallor"]:
        kontrollera_kalla(k, kallor)
        kallor[k["id"]] = k
    return kallor


def besked_fel(b):
    """Det första felet i ett enskilt besked, eller None."""
    if b["parti"] not in KODER or b["om"] not in KODER:
        return "okänt parti"
    if b["parti"] == b["om"]:
        return "ett parti kan inte svara om sig självt"
    if b["fraga"] not in FRAGEKODER:
        return "okänd fråga"
    if b["svar"] not in SVAR:
        return "svaret ska vara ja, nej eller oklart"
    return None


def kontrollera_besked(b, sedda, kallor):
    namn = f"{b.get('parti')}→{b.get('om')} ({b.get('fraga')})"
    fel = besked_fel(b)
    if fel:
        raise SystemExit(f"{namn}: {fel}")
    if (b["parti"], b["om"], b["fraga"]) in sedda:
        raise SystemExit(f"{namn}: två besked för samma ruta")
    if b["svar"] != "oklart" and not b["kallor"]:
        raise SystemExit(f"{namn}: ett {b['svar']} utan källa")
    saknade = [k for k in b["kallor"] if k not in kallor]
    if saknade:
        raise SystemExit(f"{namn}: källan {saknade[0]} finns inte")


def beskedregister(indata, kallor):
    sedda = {}
    for b in indata["besked"]:
        kontrollera_besked(b, sedda, kallor)
        sedda[(b["parti"], b["om"], b["fraga"])] = b
    return sedda


def kontrollera_anvanda(indata, kallor):
    anvanda = {k for b in indata["besked"] for k in b["kallor"]}
    for k in kallor:
        if k not in anvanda:
            raise SystemExit(f"Källan {k} används inte av något besked")


def kontrollera_motsagelser(sedda):
    for (p, om, f), b in sedda.items():
        if f != "regera" or b["svar"] != "ja":
            continue
        s = sedda.get((p, om, "samarbeta"))
        if s and s["svar"] == "nej":
            raise SystemExit(
                f"{p}→{om}: ja till att regera men nej till att samarbeta")


def kontrollera(indata):
    kallor = kallregister(indata)
    sedda = beskedregister(indata, kallor)
    kontrollera_anvanda(indata, kallor)
    kontrollera_motsagelser(sedda)
    return kallor, sedda
