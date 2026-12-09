"""Stegen i hamta_gymnasieelever.py och hamta_slutbetyg.py var för sig."""

import unittest

from stod import ladda

elever = ladda("hamta_gymnasieelever")
slutbetyg = ladda("hamta_slutbetyg")
KOMMUN = ["Kungsbacka", "1384"]


class TestGymnasieelever(unittest.TestCase):
    KOL = {namn: i for i, namn in enumerate(elever.KOLUMNER)}

    def rad(self, program="NA", ak=("10", "10", "10"), antal="30"):
        return KOMMUN + ["Hallands län", "13", "Kommunal", program, antal,
                         "50,0", "..", ".", *ak]

    def test_dubbelprick_i_antal_stoppar_med_platsen(self):
        with self.assertRaisesRegex(SystemExit, "2025: NA, Antal elever är dubbelprickad"):
            elever.heltal("..", "2025: NA, Antal elever")
        self.assertEqual(elever.heltal(" . ", "x"), 0)

    def test_summan_av_skolaren_ska_bli_totalen(self):
        with self.assertRaisesRegex(SystemExit, "summerar till 25"):
            elever.programpost(self.rad(ak=("10", "10", "5")), self.KOL, 2025)

    def test_programraderna_tar_forsta_forekomsten(self):
        rader = [self.rad(), self.rad(antal="31", ak=("11", "10", "10")), ["Not"]]
        [post] = elever.programrader(rader, self.KOL, 2025)
        self.assertEqual((post["antal"], post["andelKvinnor"], post["andelUtlBakgrund"]),
                         (30, 50.0, None))

    def test_andrade_kolumner_stoppar(self):
        rader = [["Kommun", "Kommun-kod", "Annat"]]
        with self.assertRaisesRegex(SystemExit, "kolumnerna har ändrats"):
            elever.kolumnerna(rader, 2025)


class TestSlutbetyg(unittest.TestCase):
    def test_utan_rubrik_stoppar(self):
        with self.assertRaisesRegex(SystemExit, "ingen tabellrubrik"):
            slutbetyg.rubrikens_rad([["Gymnasieskola"]], 2025)

    def test_titeln_utan_parentesen(self):
        rader = [["Gymnasieskola - Avgångselever (fr.o.m. 2013/14)"]]
        self.assertEqual(slutbetyg.rapportens_titel(rader), "Gymnasieskola – Avgångselever")

    def test_bara_rader_med_skolenhetskod(self):
        lang = ["Skola", "123"] + [""] * 13
        self.assertTrue(slutbetyg.ar_data(lang))
        self.assertFalse(slutbetyg.ar_data(["Definition", "Text"] + [""] * 13))
        self.assertFalse(slutbetyg.ar_data(["Skola", "123"]))

    def test_enhetspost_med_dolt_antal(self):
        rad = ["Skola", "1", "", "", "Kommunal", "Hm", "", "NA", "..",
               "90,0", ".", "80,0", "", "14,5", "15,0"]
        post = slutbetyg.enhetspost(rad)
        self.assertEqual((post["antal"], post["dolt"], post["andelStudiebevis"],
                          post["betygspoangExamen"]), (None, "..", None, 15.0))


if __name__ == "__main__":
    unittest.main()
