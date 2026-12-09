"""Ett områdes kostnadsserie: löpande priser, omräkningen till fasta
priser och indextalet.

Hör till build_kostnader.py, vars docstring förklarar omräkningen till
fasta priser – ett av repots två uttalade undantag från att sidorna inte
räknar fram egna tal – och det gemensamma indexbasåret.
"""

from dataclasses import dataclass


def procent(a: float, b: float) -> float:
    """Förändringen från b till a i procent, med en decimal."""
    return round(100.0 * (a / b - 1), 1)


@dataclass(frozen=True)
class Priser:
    """KPI-serien, prisnivååret och postens gemensamma indexbasår."""

    kpi: dict
    niva: int
    bas: int | None = None

    def fast(self, nominell: float, ar: int):
        """Nominellt tal omräknat till prisnivåårets prisnivå:

            fast pris = nominell kostnad × KPI(prisnivåår) / KPI(året)

        Saknar året sitt KPI-tal blir det inget fast pris alls, i stället
        för ett tal räknat på fel nivå."""
        index_ar = self.kpi.get(str(ar))
        index_niva = self.kpi.get(str(self.niva))
        if index_ar is None or index_niva is None or index_ar == 0:
            return None
        return nominell * index_niva / index_ar

    def basvarde(self, varden: dict):
        """Det fasta priset indexbasåret; utan det går inget index att räkna."""
        if self.bas is None or str(self.bas) not in varden:
            return None
        return self.fast(varden[str(self.bas)], self.bas)


def mot_riket(nominell: float, riket: dict | None, ar: int):
    """Kungsbacka mot riket samma år, i löpande priser."""
    if riket is None or not riket.get(str(ar)):
        return None
    return procent(nominell, riket[str(ar)])


def lopande(varden: dict, priser: Priser, riket: dict | None) -> dict:
    """År -> nominellt, fast pris, real förändring, jämförelsen mot riket och index.

    Allt avrundas först på vägen ut. Den reala förändringen räknas mot
    närmast föregående år som har ett fast pris.
    """
    basvarde = priser.basvarde(varden)
    rader, forra = {}, None
    for a in sorted(int(x) for x in varden):
        nominell = varden[str(a)]
        fast = priser.fast(nominell, a)
        rader[a] = {
            "nominell": round(nominell),
            "fast": None if fast is None else round(fast),
            "forandring": procent(fast, forra) if fast is not None and forra else None,
            "motRiket": mot_riket(nominell, riket, a),
            "index": round(100.0 * fast / basvarde, 1) if fast is not None and basvarde else None,
        }
        forra = fast if fast is not None else forra
    return rader


def ytterlagen(rader: dict) -> dict:
    """Första och sista året, och med fasta priser högsta, lägsta och den
    reala förändringen över hela serien."""
    ar = sorted(rader)
    ut = {"forstaAr": ar[0] if ar else None, "sistaAr": ar[-1] if ar else None,
          "forsta": rader[ar[0]]["nominell"] if ar else None,
          "sista": rader[ar[-1]]["nominell"] if ar else None}
    fasta = {a: r["fast"] for a, r in rader.items() if r["fast"] is not None}
    if fasta:
        forsta, sista = fasta[min(fasta)], fasta[max(fasta)]
        ut.update({
            "forstaFast": forsta, "sistaFast": sista,
            "hogsta": max(fasta.values()), "hogstaAr": max(fasta, key=fasta.get),
            "lagsta": min(fasta.values()), "lagstaAr": min(fasta, key=fasta.get),
            "realTotal": procent(sista, forsta) if forsta else None,
        })
    return ut


def bygg_omrade(varden: dict, priser: Priser, riket: dict | None = None) -> dict:
    """En serie för ett område: värdena per år och seriens ytterlägen."""
    rader = lopande(varden, priser, riket)
    return {"varden": rader, **ytterlagen(rader)}
