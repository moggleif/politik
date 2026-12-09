"""Normalisering och analyskonvention hålls isär och står på metodsidan."""

import json
import re
import unittest
from pathlib import Path

from stod import ROT, ladda

build_meritvarden = ladda("build_meritvarden")

IDENTITETSSPRAK = ("är fortfarande samma utbildning", "är samma utbildning",
                   "är samma program", "samma utbildning som bytt hus")


def flytande(vag):
    """Radbrytningar borträknade – texten bryts mitt i en fras."""
    return " ".join(Path(vag).read_text(encoding="utf-8").split())


def repots_texter() -> list:
    """Hela repot, inte bara byggkoden: formuleringen satt kvar i
    källförteckningen sedan den städats ur skripten."""
    filer = [*(ROT / "scripts").glob("*.py"), *(ROT / "docs").glob("*.js"),
             *(ROT / "docs").glob("*.html"), *(ROT / "data").glob("*.md"), *ROT.glob("*.md")]
    return sorted(str(f) for f in filer if f.name != "chart.umd.js")


class TestAnalyskonventioner(unittest.TestCase):
    """Skiljer på transformation, normalisering och analyskonvention.

    En namnnormalisering byter stavning. En analyskonvention räknar två
    utbildningar som en serie. Det senare är ett beslut om hur datat
    bearbetas, inte ett påstående om att utbildningarna var desamma, och
    det ska stå utskrivet på metodsidan.
    """

    def las(self, vag):
        return (ROT / vag).read_text(encoding="utf-8")

    def metodtext(self):
        return build_meritvarden.nyckla(self.las("docs/metod.html"))

    def sammanslagningar(self):
        """Varje fall där två eller fler gamla namn pekar på samma nya."""
        per_nytt = {}
        for (program, gammal), ny in build_meritvarden.INRIKTNING_BYTT_NAMN.items():
            per_nytt.setdefault((program, ny), []).append(gammal)
        return {k: v for k, v in per_nytt.items() if len(v) > 1}

    def test_varje_sammanslagning_ar_dokumenterad_pa_metodsidan(self):
        """Läggs en fjärde sammanslagning till i koden ska testet falla.

        Nyckeln i INRIKTNING_BYTT_NAMN är inriktningens gamla namn i
        normaliserad form, ibland med utbildningsformen sist ("handel och
        service larling"). Formen räknas bort; själva inriktningsnamnet
        ska gå att hitta i metodsidans text.
        """
        text = self.metodtext()
        slagna = self.sammanslagningar()
        self.assertTrue(slagna, "inga sammanslagningar hittades i byggkoden")
        for (program, ny), gamla in sorted(slagna.items()):
            self.assertIn(build_meritvarden.nyckla(program), text,
                          f"{program} saknas på metodsidan")
            for gammal in gamla:
                namn = gammal.removesuffix(" larling").strip()
                self.assertIn(namn, text,
                              f"sammanslagningen {gammal!r} → {ny!r} i "
                              f"{program} står inte på metodsidan")

    def test_sammanslagningarna_kallas_konvention_inte_identitet(self):
        """Konventionen får inte återuppstå som historiskt påstående."""
        text = self.las("docs/metod.html")
        self.assertIn("analyskonvention", text.lower())
        self.assertIn("normaliserad programserie", text)
        for vag in ("docs/metod.html", "docs/meritvarden.html",
                    "docs/slutbetyg.html"):
            for forbjudet in ("samma utbildning i kommunens utbud",
                              "är samma program",
                              "men det är samma utbildning som förts vidare"):
                self.assertNotIn(forbjudet, self.las(vag), vag)

    def test_anstalld_larling_hålls_isar_fran_larling(self):
        """Aliaset motsades av repots eget data och är borttaget.

        Vård- och omsorgsprogrammet står som "Anställd lärling" också i
        2025 och 2026 års rapporter, samtidigt som de industritekniska
        lärlingsutbildningarna bytte till "Lärling" 2025. GR skiljer
        alltså på formerna.
        """
        for ar in (2025, 2026):
            rapport = json.loads(
                (ROT / "data" / "antagning" / f"antagning_{ar}.json")
                .read_text(encoding="utf-8"))
            namn = [r["utbildning"] for r in rapport["utbildningar"]]
            self.assertTrue(
                any("Vård- och omsorg" in n and "Anställd lärling" in n
                    for n in namn),
                f"{ar}: Vård- och omsorg står inte som anställd lärling")
        self.assertFalse(hasattr(build_meritvarden, "DELALIAS"))

    def test_nycklarna_skiljer_anstalld_larling_fran_larling(self):
        self.assertNotEqual(
            build_meritvarden.inriktningsnyckel("Svetsteknik, anställd lärling"),
            build_meritvarden.inriktningsnyckel("Svetsteknik, Lärling"))

    def test_serierna_bryts_vid_formbytet(self):
        """…och serierna ska därför brytas vid formbytet, inte spänna över det."""
        d = json.loads((ROT / "docs" / "data-meritvarden.json")
                       .read_text(encoding="utf-8"))
        for u in d["utbildningar"]:
            if "anställd lärling" not in (u["inriktning"] or "").lower():
                continue
            if not u["namn"].startswith("Industritekniska"):
                continue
            ar = [int(a) for a, v in u["varden"].items() if v["medel"] is not None]
            self.assertTrue(ar and max(ar) <= 2024,
                            f"{u['namn']}: anställd lärling spänner över 2025")

    def test_byggkoden_beskriver_normalisering_inte_identitet(self):
        """Kodkommentarerna lyder under samma regel som sidtexten.

        Byggskripten är den ärligaste beskrivningen av vad som händer med
        datat, och den som en granskare läser efter presentationen. Går
        identitetsspråket att hitta där spelar det ingen roll att det är
        borta ur HTML:en.
        """
        for vag in repots_texter():
            text = flytande(vag)
            for forbjudet in IDENTITETSSPRAK:
                # Ordgränser: "när samma program" innehåller "är samma
                # program" som ren delsträng, och är inget identitetspåstående.
                self.assertIsNone(
                    re.search(r"\b" + re.escape(forbjudet) + r"\b", text),
                    f"{Path(vag).name}: {forbjudet!r}")

    def test_konventionen_star_i_kallorna_och_byggkoden(self):
        self.assertIn("analyskonvention", flytande(ROT / "data" / "KALLOR.md"))
        bygg = flytande(ROT / "scripts" / "build_meritvarden.py")
        self.assertIn("normaliseras till samma serie", bygg)
        self.assertIn("ANALYSKONVENTION", bygg)
        flyttregel = flytande(ROT / "scripts" / "meritvarden_program.py")
        for ord_ in ("utan samtidighet", "dubblett", "analyskonvention"):
            self.assertIn(ord_, flyttregel)
        self.assertIn("analyskonvention", flytande(ROT / "scripts" / "program.py").lower()
                      + bygg)
