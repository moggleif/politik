"""Delarna av data-feriejobb.json: talen per år, noterna, enkäten,
sommarjobben, förvaltningarna och källorna.

Hör till build_feriejobb.py. Källorna numreras i den ordning de först
används, så delarna byggs i sidans läsordning.
"""

MATT = [
    ("sokande", "Sökande",
     "Ungdomar som sökte feriejobb – i källorna omväxlande de som "
     "fullföljde sin ansökan, ansökte eller sökte."),
    ("tillsatta", "Tillsatta feriejobb",
     "Ungdomar som fick ett feriejobb – i källorna tillsattes, anställdes, "
     "matchades eller placerades."),
    ("platser", "Anmälda platser",
     "Platser som kommunens verksamheter erbjöd inför sommaren."),
]
MATTKODER = [m[0] for m in MATT]


class Numrering:
    """Källornas nummer i den ordning de först används, så att sidans
    fotnoter går 1, 2, 3 …"""

    def __init__(self):
        self.nummer = {}

    def nr(self, kalla):
        return self.nummer.setdefault(kalla, len(self.nummer) + 1)


def arsspann(rader) -> list:
    """Alla år från det första till det sista som raderna nämner."""
    ar = sorted({u["ar"] for u in rader})
    return list(range(ar[0], ar[-1] + 1))


def arets_tal(us, nr):
    """Ett års tal för ett mått: lägsta och högsta, och vilka källor som säger vad."""
    if not us:
        return None
    tal = sorted({u["varde"] for u in us})
    return {
        "lag": tal[0], "hog": tal[-1], "olika": len(tal) > 1,
        "uppgifter": [
            {"varde": t, "kallor": sorted(nr(u["kalla"]) for u in us if u["varde"] == t)}
            for t in tal
        ],
    }


def varden(uppgifter, ar, nr) -> dict:
    """Talen per mått och år, numrerade år för år och mått för mått."""
    ut = {m: {} for m in MATTKODER}
    for a in ar:
        for m in MATTKODER:
            us = [u for u in uppgifter if u["ar"] == a and u["matt"] == m]
            ut[m][str(a)] = arets_tal(us, nr)
    return ut


class Noter:
    """Noterna per mått och år, numrerade när de läggs till."""

    def __init__(self, alla, nr):
        self.alla, self.nr = alla, nr
        self.per_matt = {m: {} for m in MATTKODER + ["enkat"]}

    def lagg_till(self, m, a):
        ns = [{"text": n["text"], "kalla": self.nr(n["kalla"])}
              for n in self.alla if n["ar"] == a and n["matt"] == m]
        if ns:
            self.per_matt[m][str(a)] = ns


def enkat(enkaten, noter, nr) -> dict:
    """Enkätens år, med årets noter numrerade direkt efter året."""
    ut = {
        "fragor": enkaten["fragor"],
        "ar": [{"ar": a["ar"], "kalla": nr(a["kalla"]), "medel": a["medel"]}
               for a in sorted(enkaten["ar"], key=lambda a: a["ar"])],
    }
    for a in ut["ar"]:
        noter.lagg_till("enkat", a["ar"])
    return ut


def sommarpost(u, nr):
    return u and {
        "varde": u["varde"], "behov": u.get("behov"),
        "tillganglighet": u.get("tillganglighet"),
        "anmarkning": u.get("anmarkning"), "kalla": nr(u["kalla"]),
    }


def sommarjobb(sj, nr) -> dict:
    """Tabellen läses grupp för grupp, så numreras källorna också så."""
    sj_ar = arsspann(sj["uppgifter"])
    sj_varden = {g["id"]: {str(a): sommarpost(next(
        (u for u in sj["uppgifter"] if u["grupp"] == g["id"] and u["ar"] == a), None), nr)
        for a in sj_ar} for g in sj["grupper"]}
    grupper = [
        {"id": g["id"], "namn": g["namn"], "forklaring": g["forklaring"], "alder": g["alder"],
         "alder_kalla": nr(g["alder_kalla"]) if g["alder_kalla"] else None}
        for g in sj["grupper"]
    ]
    return {"ar": sj_ar, "grupper": grupper, "varden": sj_varden}


def bygg_forvaltningar(rader, nr):
    """Förvaltningen med flest feriearbetare först."""
    ar = arsspann(rader)
    namn = sorted({u["forvaltning"] for u in rader},
                  key=lambda f: (-sum(u["varde"] for u in rader if u["forvaltning"] == f), f))
    ut = []
    for f in namn:
        varden_f = {}
        for a in ar:
            u = next((u for u in rader if u["forvaltning"] == f and u["ar"] == a), None)
            varden_f[str(a)] = u and {"varde": u["varde"], "ungefar": u.get("ungefar", False),
                                      "kalla": nr(u["kalla"])}
        ut.append({"namn": f, "varden": varden_f})
    return {"ar": ar, "rader": ut}


def kallista(nummer, kallor) -> list:
    return [
        {"nr": nummer[k], "namnd": kallor[k]["namnd"], "rubrik": kallor[k]["rubrik"],
         "mote": kallor[k]["mote"],
         "sida": kallor[k]["sida"], "url": kallor[k]["url"],
         "original": kallor[k]["original"]}
        for k in sorted(nummer, key=nummer.get)
    ]
