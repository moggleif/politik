"""build_befolkning: seriernas ordning ur SCB-filen och grenarna som dagens
data inte går igenom – en åldersgrupp som saknas och år utan folkmängd."""

import contextlib
import io
import unittest

from stod import ladda

befolkning = ladda("build_befolkning")


class TestSerierFor(unittest.TestCase):
    def test_noll_till_femton_gymnasiealdern_och_sist_totalen(self):
        scb = {"aldersgrupper": {"16-18": {}, "0-15": {}}}
        self.assertEqual(befolkning.serier_for(scb),
                         [("0-15", "0–15 år", "aldersgrupper"), ("16-18", "16–18 år", "aldersgrupper"),
                          ("total", "Hela folkmängden", None)])

    def test_utan_aldersgrupper_finns_noll_till_femton_och_totalen_anda(self):
        self.assertEqual([s[0] for s in befolkning.serier_for({})], ["0-15", "total"])


class TestBygg(unittest.TestCase):
    def setUp(self):
        scb = {"folkmangd": {"2020": "1000", "2021": "1100"},
               "aldersgrupper": {"0-15": {"2019": "150", "2020": "200", "2021": "180"}}}
        utskrift = io.StringIO()
        with contextlib.redirect_stdout(utskrift):
            self.ut = befolkning.bygg(scb)
        self.utskrift = utskrift.getvalue()

    def test_bara_grupperna_i_filen_och_totalen(self):
        self.assertEqual([s["nyckel"] for s in self.ut["serier"]], ["0-15", "total"])
        self.assertEqual(self.utskrift, "")

    def test_ar_utan_folkmangd_far_ingen_andel(self):
        rader = self.ut["serier"][0]["varden"]
        self.assertEqual(rader[2019], {"antal": 150, "andel": None, "forandring": None, "index": 100.0})
        self.assertEqual(rader[2021], {"antal": 180, "andel": 16.36, "forandring": -20, "index": 120.0})

    def test_ytterlagen_och_standardvarden(self):
        s = self.ut["serier"][0]
        self.assertEqual((s["hogstaAr"], s["lagstaAr"], s["arGrupp"]), (2020, 2019, True))
        self.assertEqual((self.ut["kommun"], self.ut["ar"]), ("Kungsbacka", [2020, 2021]))
        self.assertFalse(self.ut["serier"][1]["arGrupp"])

    def test_grupp_som_saknas_i_filen_skrivs_ut(self):
        utskrift = io.StringIO()
        with contextlib.redirect_stdout(utskrift):
            ut = befolkning.bygg({"folkmangd": {"2020": "1"}, "aldersgrupper": {"16-19": {}}})
        self.assertEqual([s["nyckel"] for s in ut["serier"]], ["total"])
        self.assertIn("Hoppar över 0-15", utskrift.getvalue())


if __name__ == "__main__":
    unittest.main()
