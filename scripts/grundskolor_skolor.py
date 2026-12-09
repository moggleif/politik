"""Skolenheterna förda till skolorna i program.GRUNDSKOLOR, en serie per skola.

Hör till build_grundskolor.py.
"""

from grundskolor_matt import matten
from program import GRUNDSKOLOR


def kopplingar() -> dict:
    """enhetskod -> skol-id, med kontroll att ingen enhet ligger i två."""
    ut = {}
    for s in GRUNDSKOLOR:
        for kod in s["enheter"]:
            if kod in ut:
                raise SystemExit(f"Enhet {kod} ligger i både {ut[kod]} och {s['id']}")
            ut[kod] = s["id"]
    return ut


def skolan(skol_av: dict, e: dict, ar: int) -> str:
    skola = skol_av.get(e["kod"])
    if skola is None:
        raise SystemExit(
            f"Skolenheten {e['namn']} ({e['kod']}, {ar}) finns inte i "
            "program.GRUNDSKOLOR – lägg till den, annars ritas den inte.")
    return skola


def fordela(arsfiler: list):
    """Enheterna per skola och år, och enheternas namn per år.

    Ger (per_skola, enhetsnamn): skol-id -> år -> [enhet] och
    (skol-id, enhetskod) -> år -> namn.
    """
    skol_av = kopplingar()
    per_skola = {s["id"]: {} for s in GRUNDSKOLOR}
    enhetsnamn = {}
    for d in arsfiler:
        for e in d["enheter"]:
            skola = skolan(skol_av, e, d["ar"])
            per_skola[skola].setdefault(d["ar"], []).append(e)
            enhetsnamn.setdefault((skola, e["kod"]), {})[d["ar"]] = e["namn"]
    return per_skola, enhetsnamn


def arsvarde(rader: list) -> dict:
    """Skolans år: antalet enheter, eleverna (null om någon är dold) och måtten."""
    antal = [e["antal"] for e in rader]
    return {"enheter": len(rader),
            "antal": sum(antal) if all(x is not None for x in antal) else None,
            **matten(rader)}


def huvudmannen(s: dict, per_ar: dict) -> str:
    huvudman = {e["huvudman"] for rader in per_ar.values() for e in rader}
    if len(huvudman) != 1:
        raise SystemExit(f"{s['namn']}: blandad huvudmannatyp {sorted(huvudman)}")
    return huvudman.pop()


def enhetslista(skol_id: str, enhetsnamn: dict) -> list:
    """Skolans enheter med det senaste namnet och åren, i den ordning de kom."""
    koder = []
    for (skola, kod), namn_ar in sorted(enhetsnamn.items()):
        if skola == skol_id:
            fa, sa = min(namn_ar), max(namn_ar)
            koder.append({"kod": kod, "namn": namn_ar[sa], "forstaAr": fa, "sistaAr": sa})
    return sorted(koder, key=lambda k: (k["forstaAr"], k["namn"]))


def skolpost(s: dict, per_ar: dict, enhetsnamn: dict, sista_ar: int) -> dict:
    ar_med = sorted(per_ar)
    return {
        "id": s["id"],
        "namn": s["namn"],
        "huvudman": huvudmannen(s, per_ar),
        "forstaAr": ar_med[0],
        "sistaAr": ar_med[-1],
        "aktuell": ar_med[-1] == sista_ar,
        "enheter": enhetslista(s["id"], enhetsnamn),
        "foregangare": [{"kalla": None, **f} for f in s.get("foregangare", [])],
        "anm": s.get("anm"),
        "kalla": s.get("kalla"),
        "varden": {str(a): arsvarde(per_ar[a]) for a in ar_med},
    }


def kontrollera_foregangare(skolor: list) -> None:
    ids = {s["id"] for s in skolor}
    for s in skolor:
        for f in s["foregangare"]:
            if f["id"] not in ids:
                raise SystemExit(f"{s['namn']}: föregångaren {f['id']} saknar data")


def skolor(arsfiler: list, sista_ar: int) -> list:
    """En post per skola med minst ett år i fönstret, i namnordning."""
    per_skola, enhetsnamn = fordela(arsfiler)
    ut = [skolpost(s, per_skola[s["id"]], enhetsnamn, sista_ar)
          for s in GRUNDSKOLOR if per_skola[s["id"]]]
    kontrollera_foregangare(ut)
    return sorted(ut, key=lambda s: s["namn"])
