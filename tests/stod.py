"""Det testerna av beräkningarna delar: sökvägen till skripten och hjälparna.

Skripten importerar varandra som vanliga moduler (import program) och
räknar med att scripts/ ligger på sökvägen – det gör den när de körs
som `python3 scripts/<skript>.py`, och här ordnas samma sak för testerna.
"""

import importlib
import sys
from pathlib import Path

ROT = Path(__file__).resolve().parent.parent

sys.path.insert(0, str(ROT / "scripts"))


def ladda(namn: str):
    """Importera ett byggskript från scripts/ som modul."""
    return importlib.import_module(namn)


def sidans_skript(sida: str) -> str:
    """Sidans skript i docs/, också när det är delat i en fil per avsnitt."""
    return "".join(v.read_text(encoding="utf-8")
                   for v in sorted((ROT / "docs").glob(f"{sida}*.js")))


def valdistrikt(kod, namn, roster, giltiga, **extra):
    """Ett valdistrikt; uppsamling, rostberattigade och rostande som nyckelord."""
    distrikt = {"kod": kod, "namn": namn, "uppsamling": False,
                "rostberattigade": 0, "rostande": 0,
                "giltiga": giltiga, "blanka": 0, "ogiltiga": 0, "ejAnmalt": 0,
                "roster": roster}
    distrikt.update(extra)
    return distrikt


def valkalla(ar, distrikt, **extra):
    return dict({"ar": ar, "kalla": f"Källa {ar}", "kallaUrl": f"http://x/{ar}",
                 "sidaUrl": "http://x", "hamtad": f"20{ar % 100:02d}-01-01",
                 "raderIKallan": len(distrikt), "distrikt": distrikt}, **extra)


class PlatserStod:
    """Påhittade rader och årgångar för båda klasserna om platserna."""

    def rad(self, skola, utbildning, platser, **extra):
        rad = {"skola": skola, "utbildning": utbildning, "platser": platser,
               "varavPrograminriktatVal": None, "varavYrkesintroduktion": None,
               "elever": None}
        rad.update(extra)
        return rad

    def argang(self, ar, rader, **extra):
        argang = {
            "lasar": f"{ar}/{ar + 1}", "antagningsar": ar, "status": "beslutad",
            "form": "tabell-2025", "kolumn": "planerad", "kolumnINamnden": None,
            "namnd": "Nämnden", "mote": f"{ar - 1}-10-01", "paragraf": "1",
            "diarienummer": "GA-1", "arendenamn": "Utbud", "beslut": None,
            "not": None, "handlingUrl": None, "protokollUrl": None,
            "lokalPdf": "rapporter/x.pdf", "hamtad": "2026-09-15",
            "utbildningar": rader,
        }
        argang.update(extra)
        return argang


class GrundskolorStod:
    """En påhittad skolenhet för båda klasserna om grundskolorna."""

    @staticmethod
    def enhet(kod, namn, antal, merit, **falt):
        """En skolenhet; yrkes, markor och antal_beh som nyckelord."""
        yrkes = falt.get("yrkes")
        return {
            "kod": kod, "namn": namn, "huvudman": "Kommunal", "huvudmanNamn": "K",
            "antal": antal, "meritvarde": merit, "alleAmnen": None,
            "behorigYrkes": yrkes, "antalBehorighet": falt.get("antal_beh") or antal,
            "behorigEstetiskt": yrkes, "behorigEkoHumSam": yrkes,
            "behorigNaturTeknik": yrkes, "markor": falt.get("markor") or {},
        }

    @staticmethod
    def snittrad(antal, merit):
        return {"antal": antal, "meritvarde": merit, "markor": {}}


def csvtext(*rader):
    """Skolverkets CSV-format: semikolon mellan fälten, en rad per lista."""
    return "\n".join(";".join(str(f) for f in rad) for rad in rader) + "\n"
