"""Skolorna, grupperna, områdena och källorna i data-enkater.json.

Hör till build_enkater.py.
"""

from enkater_grupper import GRUPPER, OMRADEN, OVRIGT, UTESLUTNA


def skolpost(id_, sd, skolnamn):
    if len(sd["huvudman"]) != 1:
        raise SystemExit(f"{id_}: blandad huvudman {sd['huvudman']}")
    return {
        "id": id_, "namn": skolnamn[id_], "huvudman": next(iter(sd["huvudman"])),
        "skolform": sorted({g[4] for g in GRUPPER if g[0] in sd["grupper"]}),
        "namnVidTillfallet": [[n, min(a), max(a)] for n, a in sorted(sd["namn"].items())],
        "enheter": [[k, a[0], a[1]] for k, a in sorted(sd["enheter"].items())],
    }


def skolor(skoldata, skolnamn):
    """Skolorna i namnordning, med en huvudman var."""
    return [skolpost(id_, skoldata[id_], skolnamn)
            for id_ in sorted(skoldata, key=lambda i: skolnamn[i])]


def grupper():
    return [{"id": g[0], "respondentgrupp": g[1], "arskurs": g[2], "namn": g[3],
             "skolform": g[4], "svagare": g[1] == "Vårdnadshavare"} for g in GRUPPER]


def omraden():
    omr = [{"id": i, "namn": n} for i, n in OMRADEN]
    omr.append({"id": OVRIGT, "namn": "Övriga områden (inte harmoniserade)"})
    return omr


def kallor(anvanda_filer, kallfiler):
    """De källfiler som användes och står i manifestet."""
    if kallfiler is None:
        return []
    return [{"fil": fil, "kalla": k["kalla"], "omgang": k["omgang"],
             "url": k["url"], "hamtad": k["hamtad"]}
            for fil in sorted(anvanda_filer) if (k := kallfiler.get(fil))]


def uteslutna():
    return [{"kalla": k[0], "ar": k[1], "arskurs": k[2], "orsak": o}
            for k, o in sorted(UTESLUTNA.items())]


def hamtad(kallfiler):
    return max((k["hamtad"] for k in (kallfiler or {}).values() if k["hamtad"]),
               default="")
