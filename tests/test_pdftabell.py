"""pdftabell: linjerna blir ett rutnät och orden hamnar i sina celler."""

import unittest

from pdfsida import Sida
from stod import ladda

pdftabell = ladda("pdftabell")
FET = pdftabell.FET


def linje(riktning, lage):
    """En vågrät linje på höjden lage, eller en lodrät vid x = lage."""
    return {"orientation": riktning, "top": lage, "x0": lage, "x1": lage + 100}


def ord_(text, x0, top, typsnitt="Arial"):
    return {"text": text, "x0": x0, "x1": x0 + 10, "top": top, "fontname": typsnitt}


class TestLinjer(unittest.TestCase):
    def test_lagen_som_ligger_nara_varandra_ar_samma_linje(self):
        self.assertEqual(pdftabell.slaihop([30, 10, 11, 22.5, 20]), [10, 20, 30])
        self.assertEqual(pdftabell.slaihop([10, 14]), [10, 14])
        self.assertEqual(pdftabell.slaihop([10, 14], tol=4), [10])

    def test_raderna_ur_de_vagrata_och_kolumnerna_ur_de_lodrata(self):
        sida = Sida(edges=[linje("h", 10), linje("h", 11.5), linje("h", 30),
                           linje("v", 0), linje("v", 2), linje("v", 50)])
        self.assertEqual(pdftabell.radlinjer(sida), [10, 30])
        self.assertEqual(pdftabell.kolumnlinjer(sida), [0, 50])


class TestCeller(unittest.TestCase):
    def test_orden_hamnar_i_sin_rad_och_kolumn(self):
        sida = Sida(words=[ord_("Program", 5, 5), ord_("26", 60, 5),
                           ord_("A", 5, 25), ord_("B", 20, 25)])
        self.assertEqual(pdftabell.celler(sida, [0, 50, 100], [0, 20, 40]),
                         [["Program", "26"], ["A B", ""]])

    def test_tomma_rader_och_ord_utanfor_rutnatet_faller_bort(self):
        sida = Sida(words=[ord_("1", 60, 5), ord_("utanför", 200, 5),
                           ord_("sidfot", 5, 70)])
        self.assertEqual(pdftabell.celler(sida, [0, 50, 100], [0, 20, 40, 60]),
                         [["", "1"]])

    def test_ett_ord_tatt_ovanfor_linjen_hor_till_raden_under(self):
        # Ordets överkant får ligga en punkt ovanför radlinjen.
        sida = Sida(words=[ord_("ovan", 5, 19.5), ord_("under", 5, 39)])
        self.assertEqual(pdftabell.celler(sida, [0, 50], [0, 20, 40, 60]),
                         [["ovan"], ["under"]])

    def test_fetstilen_bars_med_och_kan_tas_bort(self):
        sida = Sida(words=[ord_("12", 5, 5, "Arial-BoldMT")])
        cell = pdftabell.celler(sida, [0, 50], [0, 20])[0][0]
        self.assertEqual(cell, FET + "12")
        self.assertTrue(pdftabell.fet(cell))
        self.assertEqual(pdftabell.ren(cell), "12")
        self.assertFalse(pdftabell.fet("12"))


if __name__ == "__main__":
    unittest.main()
