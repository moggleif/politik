"""Det gemensamma för Skolverkets rapporter och kullkedjans steg var för sig:
kolumnerna på rubrik, kommunens rader, slingan över år och '~100'."""

import io
import unittest
from contextlib import redirect_stdout
from unittest import mock

from stod import ladda

skolverket = ladda("skolverket")
hamtning = ladda("hamtning")
kolumner = ladda("kullkedjan_kolumner")
radlasning = ladda("kullkedjan_rader")
amnesbetyg = ladda("hamta_amnesbetyg")
kostnader = ladda("hamta_kostnader")
KOMMUN = ["Kungsbacka", "1384"]


class TestGemensamt(unittest.TestCase):
    def test_kolumner_pa_rubrik(self):
        self.assertEqual(skolverket.kolumner(["Kommun", "A", "B"], {"b": "B", "a": "A"}, 1),
                         {"b": 2, "a": 1})

    def test_saknad_rubrik_stoppar_med_rapporten(self):
        with self.assertRaisesRegex(SystemExit, "Rapport 61 saknar kolumnen 'C'"):
            skolverket.kolumner(["A"], {"a": "A", "c": "C"}, 61)

    def test_kommunens_rader_med_langd(self):
        rader = [KOMMUN + ["x"], KOMMUN, ["Varberg", "1383", "x"]]
        self.assertEqual(skolverket.kommunens_rader(rader, 3), [KOMMUN + ["x"]])

    def test_las_aren_hoppar_over_tomma_ar(self):
        with redirect_stdout(io.StringIO()) as ut:
            par = list(hamtning.las_aren([2024, 2025], lambda ar: ar if ar == 2024 else None))
        self.assertEqual(par, [(2024, 2024)])
        self.assertIn("2025: inga rader", ut.getvalue())

    def test_kolumnen_med_nytt_och_gammalt_namn(self):
        namn = ["Kommun", "Elevvård per elev"]
        self.assertEqual(skolverket.kolumnen(namn, ("Elevhälsa per elev", "Elevvård per elev")), 1)
        self.assertIsNone(skolverket.kolumnen(namn, "Totalt"))

    def test_arsval(self):
        with mock.patch("sys.argv", ["x", "--ar", "2020"]):
            self.assertEqual(skolverket.arsval("d", 2010), [2020])
        with mock.patch("sys.argv", ["x", "--tom", "2012"]):
            self.assertEqual(list(skolverket.arsval("d", 2010)), [2010, 2011, 2012])


class TestAmnesbetygOchKostnader(unittest.TestCase):
    def test_amnespost_behaller_markoren(self):
        rad = KOMMUN + ["", "", "Samtliga", "Engelska"] + [".."] * 9
        self.assertTrue(amnesbetyg.ar_kommunens(rad))
        post = amnesbetyg.amnespost(rad)
        self.assertEqual((post["amne"], post["markor"], post["betygspoang"]),
                         ("Engelska", "..", None))

    def test_bara_kommunala_rader(self):
        index = {"kommunkod": 1, "huvudman": 2}
        self.assertTrue(kostnader.ar_kommunal(["", "1384", "Kommunal"], index))
        self.assertFalse(kostnader.ar_kommunal(["", "1384", "Enskild"], index))


class TestKullkedjan(unittest.TestCase):
    def test_ak9_urval_kraver_bade_nyinvandrade_och_exkl(self):
        self.assertEqual(kolumner.ak9_urval(["", "Samtliga", "Utan nyinvandrade", None]),
                         "Utan nyinvandrade")

    def test_ak9_falt_ur_alias(self):
        self.assertEqual(kolumner.ak9_falt("Genomsnittligt meritvärde (16 ämnen)"),
                         "meritvarde")
        self.assertIsNone(kolumner.ak9_falt("Annat"))

    def test_cell_utanfor_raden_ar_tom(self):
        self.assertEqual(kolumner.cell([" a "], 0), "a")
        self.assertEqual(kolumner.cell([], 3), "")

    def test_las_post_antecknar_tilde_och_saknad_kolumn_blir_none(self):
        post, anteckningar = radlasning.las_post(["~100", ".."], {"a": 0, "b": 1},
                                                 ["a", "b", "c"], "rad")
        self.assertEqual(post, {"a": 100.0, "b": None, "c": None})
        self.assertEqual(anteckningar, ["rad: a"])


if __name__ == "__main__":
    unittest.main()
