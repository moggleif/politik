"""Uträkningen åt hamta_harkomst.py: varifrån varje nytt valdistrikts
yta kom, och kontrollen att de jämförbara distrikten hamnar på sig själva.
"""

from harkomst_geometri import rastrera

OVERGANG = "2018-2022"

# Andelar under så här mycket av det nya distriktet är kantbrus: två
# kartor ritade vid olika tillfällen följs inte åt på metern, och en
# gräns som glider några meter ger en handfull punkter i grannen.
MINSTA_ANDEL = 1.0

# Ett distrikt som Valmyndigheten anser jämförbart ska hamna på sig
# självt. Lägsta egenträffen bland Kungsbackas jämförbara distrikt är
# 92,6 % (Frillesås Kust), så 85 % är en gräns som fångar ett verkligt
# fel utan att larma för kartornas egen ritnoggrannhet.
KRAV_EGENTRAFF = 85.0


def andelar(traff: dict, inne: int, steg: float, gamla: dict) -> list:
    """Varifrån distriktets punkter kom, störst först. Andelar under
    MINSTA_ANDEL är kantbrus och tas bort."""
    behallna = {k: n for k, n in traff.items() if 100.0 * n / inne >= MINSTA_ANDEL}
    summa = sum(behallna.values())
    return [{
        "kod": kod,
        "namn": gamla[kod]["namn"],
        # Andelen av det *nya* distriktet, normaliserad över de
        # andelar som behållits, så att de summerar till 100.
        "andelAvNytt": round(100.0 * antal / summa, 1),
        # Andelen av det *gamla* distriktet: rutornas yta delad
        # med det gamla distriktets yta. Det är den vikt som
        # röstetal ska skalas med.
        "andelAvGammalt": round(100.0 * antal * steg * steg / gamla[kod]["yta"], 1),
    } for kod, antal in sorted(behallna.items(), key=lambda kv: -kv[1])]


def rakna(nya: list, gamla: list) -> dict:
    """{ny kod: {"namn": …, "fran": [{"kod", "namn", "andelAvNytt",
    "andelAvGammalt"}]}} för alla distrikt i den nya indelningen."""
    per_kod = {g["kod"]: g for g in gamla}
    ut = {}
    for nytt in sorted(nya, key=lambda d: d["kod"]):
        inne, traff, steg = rastrera(nytt, gamla)
        if not inne:
            raise SystemExit(f"{nytt['kod']} {nytt['namn']}: ingen punkt "
                             "hamnade i distriktet – rastreringen fungerar inte")
        ut[nytt["kod"]] = {"namn": nytt["namn"], "fran": andelar(traff, inne, steg, per_kod)}
    return ut


def kontrollera(harkomst: dict, jamforbarhet: dict) -> dict:
    """Distrikt som Valmyndigheten anser jämförbara ska hamna på sig
    själva. Annars är det något fel på kartorna eller på uträkningen, och
    då ska ingen fil skrivas."""
    officiellt = jamforbarhet.get("overgangar", {}).get(OVERGANG, {})
    egentraffar = []
    for kod, post in harkomst.items():
        if not (officiellt.get(kod) or {}).get("jamforbart"):
            continue
        egen = next((f["andelAvNytt"] for f in post["fran"] if f["kod"] == kod), 0.0)
        egentraffar.append((egen, kod, post["namn"]))
        if egen < KRAV_EGENTRAFF:
            raise SystemExit(
                f"{kod} {post['namn']} är jämförbart enligt Valmyndigheten, "
                f"men bara {egen} % av ytan låg i samma distrikt 2018. "
                "Kartorna, koderna eller rastreringen stämmer inte.")
    if not egentraffar:
        raise SystemExit("Inget jämförbart distrikt att kontrollera metoden "
                         "mot – kör hamta_valresultat.py först.")
    egentraffar.sort()
    return {
        "jamforbaraDistrikt": len(egentraffar),
        "lagstaEgentraff": egentraffar[0][0],
        "lagstaEgentraffDistrikt": egentraffar[0][2],
        "kravEgentraff": KRAV_EGENTRAFF,
    }
