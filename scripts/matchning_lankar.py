"""Steg 1 och 2 i matchningen: poäng för att två kandidaturer är samma
person, länkar mellan valen, spår över flera val och namnen på spåren.
Rena funktioner; se scripts/bygg_matchning.py för idén."""

from matchning_grund import ALLMANNA, PERIOD_AV_VAL, nyckel

ALDERSPOANG = {4: 3, 3: 1, 5: 1}


def alderspoang(a: dict, b: dict):
    """Poäng för åldern: +4 år ger 3, ±1 därifrån 1, annars är paret
    uteslutet (None). Saknas en ålder ger den 0."""
    if a["alder"] is None or b["alder"] is None:
        return 0
    return ALDERSPOANG.get(b["alder"] - a["alder"])


def poang(a: dict, b: dict):
    """Poäng för att b (nästa val) är samma person som a, eller None om det
    är uteslutet. Se modulens docstring."""
    bada_kon = bool(a["kon"] and b["kon"])
    if bada_kon and a["kon"] != b["kon"]:
        return None
    p_alder = alderspoang(a, b)
    gemensamma = a["ord"] & b["ord"]
    utan_alder = a["alder"] is None or b["alder"] is None
    if p_alder is None or (utan_alder and not gemensamma):
        return None   # utan ålder krävs minst ett gemensamt ord
    p = 0.0 + p_alder
    p += sum(0.5 if o in ALLMANNA else 2 for o in gemensamma)
    return p + 1 if bada_kon else p


def poangtabell(lista_a: list, lista_b: list):
    """Varje möjligt par: ({i: [(poäng, j)]}, {j: [(poäng, i)]})."""
    bast_a, bast_b = {}, {}
    for i, a in enumerate(lista_a):
        for j, b in enumerate(lista_b):
            p = poang(a, b)
            if p is not None:
                bast_a.setdefault(i, []).append((p, j))
                bast_b.setdefault(j, []).append((p, i))
    return bast_a, bast_b


def entydigt(i: int, kand: list, bast_b: dict):
    """(poäng, j) om i:s bästa j har i som sitt bästa, och båda med minst
    en poängs marginal till näst bästa; annars None."""
    kand.sort(reverse=True)
    p, j = kand[0]
    andra = kand[1][0] if len(kand) > 1 else -1
    rev = sorted(bast_b[j], reverse=True)
    if rev[0][1] != i or (len(rev) > 1 and rev[0][0] - rev[1][0] < 1) or p - andra < 1:
        return None
    return p, j


def grad_for(p: float, stark: float, mojlig: float):
    return "stark" if p >= stark else "möjlig" if p >= mojlig else None


def lanka(lista_a: list, lista_b: list, stark: float, mojlig: float) -> list:
    """Ömsesidigt bästa par med tydlig marginal. Returnerar [(a, b, poäng, grad)]."""
    bast_a, bast_b = poangtabell(lista_a, lista_b)
    ut = []
    for i, kand in bast_a.items():
        par = entydigt(i, kand, bast_b)
        grad = par and grad_for(par[0], stark, mojlig)
        if grad:
            ut.append((lista_a[i], lista_b[par[1]], par[0], grad))
    return ut


def utan_namn(lista: list) -> list:
    return [dict(k, namn=None) for k in lista]


def kalibrera_parti(a: list, b: list, rader: dict) -> int:
    """Räknar rätt och totalt per grad i rader; ger antalet namn som finns
    i båda valen."""
    facit = {k["plats"]: k["namn"] for k in a}
    facit_b = {k["plats"]: k["namn"] for k in b}
    for x, y, _p, grad in lanka(utan_namn(a), utan_namn(b), 5, 3):
        rader[grad][1] += 1
        rader[grad][0] += nyckel(facit[x["plats"]]) == nyckel(facit_b[y["plats"]])
    return len({nyckel(n) for n in facit.values()} & {nyckel(n) for n in facit_b.values()})


def kalibrera(kand: dict) -> dict:
    """Kör länkningen 2022→2026 utan namn och jämför med att namnet är detsamma."""
    rader = {"stark": [0, 0], "möjlig": [0, 0]}   # [rätt, totalt]
    mojliga = sum(kalibrera_parti(kand[2022][parti], kand[2026][parti], rader)
                  for parti in kand[2022] if parti in kand[2026])
    return {"par_med_samma_namn_i_bada_valen": mojliga,
            "stark": {"rätt": rader["stark"][0], "totalt": rader["stark"][1]},
            "möjlig": {"rätt": rader["möjlig"][0], "totalt": rader["möjlig"][1]},
            "tröskel_stark": 5, "tröskel_möjlig": 3}


def har_bada(kand: dict, parti: str, a_ar: int, b_ar: int) -> bool:
    return a_ar in kand and b_ar in kand and parti in kand[a_ar] and parti in kand[b_ar]


def nasta_lankar(kand: dict, parti: str) -> dict:
    """(val, plats) -> (val2, plats2, grad, poäng). 2022→2026 länkas på
    namn (säkert); övriga par med poängen i `lanka`."""
    nasta = {}
    for a_ar, b_ar in ((2010, 2014), (2014, 2018), (2018, 2022)):
        if har_bada(kand, parti, a_ar, b_ar):
            for a, b, p, grad in lanka(kand[a_ar][parti], kand[b_ar][parti], 5, 3):
                nasta[(a_ar, a["plats"])] = (b_ar, b["plats"], grad, p)
    if har_bada(kand, parti, 2022, 2026):
        per26 = {nyckel(k["namn"]): k for k in kand[2026][parti]}
        for k in kand[2022][parti]:
            m = per26.get(nyckel(k["namn"]))
            if m:
                nasta[(2022, k["plats"])] = (2026, m["plats"], "namn", None)
    return nasta


def kedja_fran(nod: tuple, nasta: dict, index: dict) -> dict:
    kedja, grader = [index[nod]], []
    while (kedja[-1]["val"], kedja[-1]["plats"]) in nasta:
        v2, pl2, grad, p = nasta[(kedja[-1]["val"], kedja[-1]["plats"])]
        kedja.append(index[(v2, pl2)])
        grader.append({"från": kedja[-2]["val"], "till": v2, "grad": grad, "poäng": p})
    return {"kedja": kedja, "lankar": grader}


def bygg_spar(kand: dict) -> dict:
    """Länkar kandidaturer mellan valen. Returnerar {parti: [spår]} där ett spår
    är {val: (kandidat, grad_in)} i tidsordning."""
    ut = {}
    for parti in sorted({p for per in kand.values() for p in per}):
        nasta = nasta_lankar(kand, parti)
        efter = {(v2, pl2) for (v2, pl2, _, _) in nasta.values()}
        index = {(ar, k["plats"]): k for ar, per in kand.items() for k in per.get(parti, [])}
        ut[parti] = [kedja_fran(nod, nasta, index) for nod in sorted(index) if nod not in efter]
    return ut


RANG = {"namn": 3, "stark": 2, "möjlig": 1}
GRAD_AV_RANG = {3: "säker", 2: "stark", 1: "möjlig"}


def plats_i_spar(k: dict, grad: str, kallor: list) -> dict:
    return {"val": k["val"], "plats": k["plats"], "alder": k["alder"], "kon": k["kon"],
            "sakerhet": "bestämd" if k.get("bestamt") else grad,
            "uppgift": k["uppgift"], "namn_i_kallan": k["namn"],
            "i_protokoll": bool(kallor), "protokollkallor": kallor[:3]}


def protokollkallor(pn: dict, parti: str, namn: str, ar: int) -> list:
    """Var namnet står för partiet i protokollen för valets mandatperiod."""
    return sorted(pn.get((parti, PERIOD_AV_VAL[ar]), {}).get(nyckel(namn), []))


def namngett_spar(parti: str, sp: dict, pn: dict):
    """Spåret med namn ur 2022/2026 (eller avgjort), kontrollerat mot
    protokollen; None om spåret inte har något namn."""
    namn = [k["namn"] for k in sp["kedja"] if k.get("namn")] + \
        [k["bestamt"] for k in sp["kedja"] if k.get("bestamt")]
    unika = {nyckel(n): n for n in namn}
    if not unika:
        return None
    grad = GRAD_AV_RANG[min((RANG[l["grad"]] for l in sp["lankar"]), default=3)]
    bestamt = any(k.get("bestamt") for k in sp["kedja"])
    return {"parti": parti, "namn": namn[-1] if bestamt else namn[0],
            "namnkonflikt": sorted(unika.values()) if len(unika) > 1 else None,
            "sakerhet_bakat": grad, "lankar": sp["lankar"],
            "platser": [plats_i_spar(k, grad, protokollkallor(pn, parti, namn[0], k["val"]))
                        for k in sp["kedja"]]}


def namnge(spar: dict, pn: dict) -> list:
    """Sätter namn på spåren (ur 2022/2026) och kontrollerar mot protokollen."""
    ut = [namngett_spar(parti, sp, pn) for parti, lista in spar.items() for sp in lista]
    return [sp for sp in ut if sp]
