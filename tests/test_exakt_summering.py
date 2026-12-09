"""Medelvärdena är oberoende av summeringsordning och Python-version."""

import itertools
import unittest

from stod import ROT, ladda

prognosmatt = ladda("prognosmatt")


class TestExaktSummering(unittest.TestCase):
    """Medelvärdena ska vara oberoende av summeringsordning – och därmed
    av Python-version.

    Python 3.12 införde kompenserad summering i sum() för float. Ett snitt
    räknat med sum() kunde därför landa på 3,81 i 3.11 och 3,80 i 3.12,
    vilket gjorde de incheckade datafilerna versionsberoende. Byggskripten
    använder math.fsum, som summerar exakt: samma svar oavsett ordning och
    tolkversion. Testet permuterar indata, vilket fångar ett återfall till
    sum() på vilken version som helst.
    """

    # Verkliga avvikelser ur data.json vid horisonten fyra år; deras snitt
    # ligger precis på en avrundningsgräns (3,805).
    VARDEN = [-0.06, 1.67, 3.98, 5.14, 6.5, 5.48]

    def test_medelabs_ar_permutationsinvariant(self):
        svar = {prognosmatt.medelabs(list(p))
                for p in itertools.permutations(self.VARDEN)}
        self.assertEqual(svar, {3.8})

    def test_medelpct_ar_permutationsinvariant(self):
        svar = {prognosmatt.medelpct(list(p))
                for p in itertools.permutations(self.VARDEN)}
        self.assertEqual(len(svar), 1, svar)

    def test_byggskripten_summerar_floats_exakt(self):
        """Ingen ny round(sum(...)/len(...)) får smyga sig in."""
        for namn in ("build_data", "prognosmatt", "kohortframskrivning",
                     "build_amnesbetyg", "build_meritvarden",
                     "meritvarden_ar", "meritvarden_program",
                     "build_slutbetyg", "slutbetyg_serie", "slutbetyg_utdata",
                     "build_nian_gymnasiet", "nian_pendling",
                     "build_kostnader", "kostnader_omrade"):
            kod = (ROT / "scripts" / f"{namn}.py").read_text(encoding="utf-8")
            self.assertNotIn("round(sum(", kod, namn)
