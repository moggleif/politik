"""Det som går över partierna: beslut om samma namn i flera partier, och
valbeslutens poster utan parti.

Del av scripts/build_personer.py.
"""

from personer_grund import nyckel


def personindex(utdata: dict) -> dict:
    """{(kortnamn, namnnyckel): personposten} över alla partier."""
    return {(kort, nyckel(p["namn"])): p
            for kort, ut in utdata.items() for p in ut["personer"]}


def kopplingen(k: dict, par: str, ovriga: list, beslut_av: str) -> dict:
    """Beslutet som det står på en av personerna: övriga är de andra
    posterna i beslutet. Noteringen, säkerheten och postens egen anmärkning
    följer med när de finns."""
    lista = "samma_som" if k["avgorande"] == "samma" else "skild_fran"
    koppling = {"id": k["id"], "avgorande": k["avgorande"], lista: ovriga, "kalla": beslut_av}
    for falt in ("notering", "sakerhet"):
        if k.get(falt):
            koppling[falt] = k[falt]
    for po in k["poster"]:
        if po["parti"] == par and po.get("anmarkning"):
            koppling["anmarkning"] = po["anmarkning"]
    return koppling


def tillampa_beslut(k: dict, index: dict, beslut_av: str) -> None:
    funna = [(po["parti"], index.get((po["parti"], nyckel(po["namn"])))) for po in k["poster"]]
    funna = [(par, p) for par, p in funna if p is not None]
    for par, p in funna:
        ovriga = [{"parti": par2, "id": p2["id"], "namn": p2["namn"]}
                  for par2, p2 in funna if p2 is not p]
        p["koppling"] = kopplingen(k, par, ovriga, beslut_av)


def oavgjorda(index: dict, avgjorda: set) -> list:
    """Namn som finns i flera partier utan något beslut."""
    per_namn = {}
    for kort, n in index:
        per_namn.setdefault(n, set()).add(kort)
    return sorted(index[(sorted(v)[0], n)]["namn"] for n, v in per_namn.items()
                  if len(v) > 1 and n not in avgjorda)


def tillampa_kopplingar(utdata: dict, kopplingar: dict) -> list:
    """Lägger uttryckliga beslut om samma namn i flera partier på personposterna.

    utdata: {kortnamn: partifilens innehåll}. En post får `koppling` med
    beslutet (`samma`: samma person som posterna i `samma_som`; `olika`:
    skild från posterna i `skild_fran`). Poster som saknas i utdata (partiet
    har ingen personfil) hoppas över. Returnerar namn som finns i flera
    partier utan något beslut (oavgjorda)."""
    index = personindex(utdata)
    for k in kopplingar["kopplingar"]:
        tillampa_beslut(k, index, kopplingar["beslut_av"])
    avgjorda = {nyckel(po["namn"]) for k in kopplingar["kopplingar"] for po in k["poster"]}
    return oavgjorda(index, avgjorda)


def utan_parti(valbeslut: dict) -> list:
    """Poster där protokollet inte anger något parti: de kan inte föras till
    ett parti utan tolkning och samlas här så att de inte försvinner."""
    return [{"kalla": "valbeslut", "protokoll": nyck, "paragraf": b["paragraf"],
             "rubrik": b["rubrik"], "roll": r["roll"], "namn": r["namn"]}
            for nyck, fil in sorted(valbeslut.items())
            for b in fil["beslut"] for r in b["poster"] if not r["parti"]]
