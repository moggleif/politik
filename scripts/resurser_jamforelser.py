"""Jämförelserna på resurssidan: skolålderns andel av befolkningen,
budgetandelen mot barnandelen, referenskostnaden och andelen av BNP.

Hör till build_resurser.py.
"""

KUNGSBACKA = "1384"
RIKET = "0000"

# Grundskoleåldern: förskoleklass vid sex år till och med årskurs nio.
# Samma avgränsning som referenskostnaden avser (F–9).
SKOLALDER = range(6, 16)

# Nettokostnad delad med referenskostnad ska ge avvikelsen. Så är det
# från 2018, men för 2016 och 2017 går Koladas två serier isär med flera
# procentenheter – referenskostnaden per elev verkar räknad på en annan
# grund de åren. Att ändå rita dem bredvid varandra skulle sätta en synlig
# motsägelse på sidan: läsaren kan räkna kvoten ur tabellen och få ett
# annat tal än stapeln visar. Åren utelämnas därför ur just den bilden –
# men hårdkodas inte, utan prövas mot avvikelsen år för år, så att de
# kommer tillbaka av sig själva om källan rättas.
TOLERANS = 0.1          # procentenheter


def omradesvarden(per_nyckel: dict, nyckel: str, kod: str) -> dict | None:
    """Ett nyckeltals serie för ett område, eller None när den saknas."""
    return per_nyckel.get(nyckel, {}).get("omraden", {}).get(kod)


def skolalderns_andel(scb: dict) -> dict:
    """Antalet 6–15-åringar och deras andel av folkmängden, per år.

    SCB:s enskilda åldrar summeras här; åldersgruppen 0–15 i samma fil
    duger inte, eftersom den innehåller förskolebarnen. Ett ofullständigt
    år räknas inte."""
    folk = scb.get("folkmangd", {})
    ut = {}
    for ar, rad in scb.get("perAlder", {}).items():
        if ar in folk and all(str(a) in rad for a in SKOLALDER):
            antal = sum(int(rad[str(a)]) for a in SKOLALDER)
            ut[int(ar)] = {"antal": antal, "andel": round(100.0 * antal / int(folk[ar]), 2)}
    return dict(sorted(ut.items()))


def indexerad(varden: dict, bas: int) -> dict:
    """Serien med basåret som 100. Används bara för att jämföra *rörelsen*
    hos två andelar som mäter olika saker och därför inte får dela axel."""
    basvarde = varden.get(bas)
    if not basvarde:
        return {}
    return {a: round(100.0 * v / basvarde, 1) for a, v in varden.items()}


def jamforelse(per_nyckel: dict, befolkning: dict) -> dict | None:
    """Budgetandelen mot barnandelen, som index med ett gemensamt basår.

    Gemensamt basår är det första år båda finns. Utan ett gemensamt basår
    mäter indexen inte samma period, och då är jämförelsen meningslös.
    """
    andel = omradesvarden(per_nyckel, "andelDrift", KUNGSBACKA)
    gemensamma = sorted(set(andel["varden"]) & set(befolkning)) if andel else []
    if not gemensamma:
        return None
    bas = gemensamma[0]
    return {
        "basAr": bas,
        "ar": gemensamma,
        "budgetandel": indexerad({a: andel["varden"][a] for a in gemensamma}, bas),
        "barnandel": indexerad({a: befolkning[a]["andel"] for a in gemensamma}, bas),
    }


def stammer(netto: float, referens: float, avvikelse: float) -> bool:
    return abs(100.0 * (netto / referens - 1) - avvikelse) <= TOLERANS


def referensaren(per_nyckel: dict) -> dict:
    """Vilka år nettokostnad, referenskostnad och avvikelse hänger ihop."""
    def varden(nyckel):
        s = omradesvarden(per_nyckel, nyckel, KUNGSBACKA)
        return s["varden"] if s else {}

    netto, referens, avvikelse = varden("faktisk"), varden("referens"), varden("avvikelseProcent")
    ar = [a for a in sorted(referens) if a in netto and a in avvikelse and referens[a]]
    return {"ar": [a for a in ar if stammer(netto[a], referens[a], avvikelse[a])],
            "utelamnade": [a for a in ar if not stammer(netto[a], referens[a], avvikelse[a])],
            "tolerans": TOLERANS}


def bnp_ar(per_inv: float, folkmangd: str, bnp: str) -> dict:
    total_mnkr = per_inv * int(folkmangd) / 1_000_000
    return {"perInvanare": round(per_inv), "totalMnkr": round(total_mnkr),
            "andel": round(100.0 * total_mnkr / float(bnp), 2)}


def andel_av_bnp(per_nyckel: dict, bnpfil: dict) -> dict:
    """Grundskolans kostnad i riket som andel av BNP, per år.

    Koladas tal är kronor per invånare, BNP är miljoner kronor, så
    folkmängden behövs för att få dem i samma enhet. Ett år utan alla tre
    talen utelämnas – serien har luckor i källan, och de ska synas som
    luckor och inte överbryggas."""
    serie = omradesvarden(per_nyckel, "perInvanare", RIKET)
    bnp = bnpfil.get("bnpLopandePriser", {})
    folk = bnpfil.get("folkmangd", {})
    ut = {int(ar): bnp_ar(per_inv, folk[str(ar)], bnp[str(ar)])
          for ar, per_inv in (serie["varden"].items() if serie else [])
          if str(ar) in folk and bnp.get(str(ar))}
    return dict(sorted(ut.items()))
