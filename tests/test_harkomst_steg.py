"""Stegen i hamta_harkomst och dess moduler, ett i taget, med påhittade
rutor och distrikt där facit går att räkna för hand."""

import struct
import unittest

from stod import ladda

harkomst = ladda("hamta_harkomst")
geometri = ladda("harkomst_geometri")
rakning = ladda("harkomst_rakning")
shapefil = ladda("harkomst_shapefil")

KVADRAT = [[(0, 0), (2, 0), (2, 2), (0, 2)]]


class TestShapefil(unittest.TestCase):
    def test_annan_form_an_polygon_ar_tom(self):
        self.assertEqual(shapefil.polygon(struct.pack("<I", 1) + bytes(40)), [])

    def test_dbf_post_delar_raden_efter_falten(self):
        self.assertEqual(shapefil.dbf_post(b" ab  cd ", [("A", 3), ("B", 4)]), {"A": "ab", "B": "cd"})


class TestGeometri(unittest.TestCase):
    def test_overlappar(self):
        self.assertTrue(geometri.overlappar((1, 1, 3, 3), (0, 0, 2, 2)))
        self.assertFalse(geometri.overlappar((3, 3, 4, 4), (0, 0, 2, 2)))

    def test_punkterna_ar_rutornas_mitt(self):
        self.assertEqual(list(geometri.punkter((0, 0, 2, 2), 1.0)),
                         [(0.5, 0.5), (1.5, 0.5), (0.5, 1.5), (1.5, 1.5)])

    def test_forsta_gamla_distriktet_som_punkten_ligger_i(self):
        gamla = [{"kod": "A", "bbox": (0, 0, 2, 2), "ringar": KVADRAT},
                 {"kod": "B", "bbox": (0, 0, 2, 2), "ringar": KVADRAT}]
        self.assertEqual(geometri.gammal_kod(1, 1, gamla), "A")
        self.assertIsNone(geometri.gammal_kod(5, 5, gamla))


class TestRakning(unittest.TestCase):
    def test_andelar_utan_kantbrus_storst_forst(self):
        gamla = {"A": {"namn": "Ett", "yta": 100.0}, "B": {"namn": "Två", "yta": 50.0},
                 "C": {"namn": "Tre", "yta": 1.0}}
        ut = rakning.andelar({"A": 10, "B": 30, "C": 0}, 40, 1.0, gamla)
        self.assertEqual(ut, [
            {"kod": "B", "namn": "Två", "andelAvNytt": 75.0, "andelAvGammalt": 60.0},
            {"kod": "A", "namn": "Ett", "andelAvNytt": 25.0, "andelAvGammalt": 10.0}])


class TestUtdata(unittest.TestCase):
    def test_bara_distrikt_utan_officiellt_ursprung(self):
        jamforbarhet = {"overgangar": {rakning.OVERGANG: {"1": {"foregaende": ["x"]}, "2": None}}}
        alla = {"1": {}, "2": {}, "3": {}}
        self.assertEqual(list(harkomst.utan_officiellt_ursprung(alla, jamforbarhet)), ["2", "3"])


if __name__ == "__main__":
    unittest.main()
