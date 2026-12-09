"""hamta_grundskolor: ett läsår ur rapport 139, 5, 138 och 53, och
stoppvillkoren när rapporterna inte går ihop."""

import unittest
from unittest import mock

from stod import csvtext, ladda

hamta = ladda("hamta_grundskolor")
rubriker = ladda("grundskolor_rubriker")
enheter = ladda("grundskolor_enheter")
kommunen = ladda("grundskolor_kommunen")
skolverket = ladda("skolverket")
KOMMUN = ["Kungsbacka", "1384"]
LASAR = ["Valt läsår: 2025/26"]


def rubrik(rader):
    return [r if isinstance(r, str) else r[0] for r in rader]


def enhet(kod):
    return [f"Skola {kod}", kod] + KOMMUN + ["Kommunal", "Huvudman", "1"]


def rapport_139(*enheter, yrkes="90,0"):
    return csvtext(LASAR, rubrik(rubriker.RUBRIK_BETYG),
                   *[enhet(k) + ["50", "80,0", yrkes, "230,0"] for k in enheter])


def rapport_5(*enheter, yrkes="90,0"):
    return csvtext(LASAR, rubrik(rubriker.RUBRIK_BEHORIGHET),
                   *[enhet(k) + ["Samtliga", "50", yrkes, "70,0", "60,0", "50,0"]
                     for k in enheter])


def kommunrader(antal="100", yrkes="90,0"):
    b = [KOMMUN + ["Hallands län", "13", h, antal, "80,0", yrkes, "230,0"]
         for h in rubriker.HUVUDMAN]
    k = [KOMMUN + ["Hallands län", "13", h, "Samtliga", "100", "90,0", "70,0", "60,0", "50,0"]
         for h in rubriker.HUVUDMAN]
    return (csvtext(LASAR, rubrik(rubriker.RUBRIK_KOMMUN_BETYG), *b),
            csvtext(LASAR, rubrik(rubriker.RUBRIK_KOMMUN_BEHORIGHET), *k))


def las(*texter):
    with mock.patch.object(skolverket, "hamta_csv", side_effect=list(texter)):
        return hamta.lasa_ar(2026)


class TestLasaAr(unittest.TestCase):
    def test_ett_lasar(self):
        ut = las(rapport_139("1"), rapport_5("1"), *kommunrader())
        [e] = ut["enheter"]
        self.assertEqual((e["kod"], e["antal"], e["behorigYrkes"], e["behorigNaturTeknik"]),
                         ("1", 50, 90.0, 50.0))
        self.assertEqual(ut["snitt"]["Samtliga"]["antal"], 100)
        self.assertNotIn("behorigYrkes5", ut["snitt"]["Kommunal"])

    def test_utan_enheter_ar_aret_inte_publicerat(self):
        self.assertIsNone(las(csvtext(LASAR, rubrik(rubriker.RUBRIK_BETYG))))

    def test_olika_enheter_stoppar(self):
        with self.assertRaisesRegex(SystemExit, "olika enheter"):
            las(rapport_139("1"), rapport_5("2"))

    def test_olika_yrkesbehorighet_stoppar(self):
        with self.assertRaisesRegex(SystemExit, "skiljer mellan rapport 139"):
            las(rapport_139("1"), rapport_5("1", yrkes="70,0"))

    def test_olika_prickning_stoppar(self):
        with self.assertRaisesRegex(SystemExit, "prickningen"):
            las(rapport_139("1", yrkes=".."), rapport_5("1", yrkes="."))

    def test_andrad_rubrik_stoppar(self):
        andrad = rubrik(rubriker.RUBRIK_BETYG)[:-1] + ["Annat"]
        with self.assertRaisesRegex(SystemExit, "kolumnrubrikerna"):
            las(csvtext(LASAR, andrad, enhet("1") + ["1", "2", "3", "4"]))


class TestKommunen(unittest.TestCase):
    def test_elevantalet_ska_stamma_mellan_rapporterna(self):
        with self.assertRaisesRegex(SystemExit, "elevantalet"):
            las(rapport_139("1"), rapport_5("1"), *kommunrader(antal="99"))

    def test_yrkesbehorigheten_ska_stamma(self):
        with self.assertRaisesRegex(SystemExit, "yrkesbehörigheten skiljer"):
            las(rapport_139("1"), rapport_5("1"), *kommunrader(yrkes="80,0"))

    def test_annat_lasar_stoppar(self):
        b, k = kommunrader()
        with self.assertRaisesRegex(SystemExit, "annat läsår"):
            las(rapport_139("1"), rapport_5("1"), b.replace("2025/26", "2024/25"), k)

    def test_en_rad_per_huvudman(self):
        b, k = kommunrader()
        dubbel = b + ";".join(KOMMUN + ["Hallands län", "13", "Enskild", "1", "1", "1", "1"])
        with self.assertRaisesRegex(SystemExit, "väntade en rad för Enskild"):
            las(rapport_139("1"), rapport_5("1"), dubbel, k)


class TestStegen(unittest.TestCase):
    def test_varden_skiljer_tal_och_markorer(self):
        self.assertEqual(enheter.varden([("a", "12"), ("b", ".."), ("c", "")]),
                         ({"a": 12, "b": None, "c": None}, {"b": ".."}))

    def test_rubrik_med_radbrytning_stammer(self):
        self.assertTrue(rubriker.stammer("Antal\n elever", "Antal elever"))
        self.assertTrue(rubriker.stammer("B", ("A", "B")))

    def test_bara_konet_samtliga_i_rapport_5(self):
        rad = enhet("1") + ["Flickor"] + ["1"] * 5
        self.assertFalse(enheter.ar_med(rad, enheter.BEHORIGHET))
        self.assertTrue(enheter.ar_med(enhet("1") + ["1"] * 4, enheter.BETYG))

    def test_yrkesbehorigheten_inom_toleransen(self):
        self.assertFalse(kommunen.yrkes_skiljer({"behorigYrkes": 90.0, "behorigYrkes5": 90.04}))
        self.assertTrue(kommunen.yrkes_skiljer({"behorigYrkes": None, "behorigYrkes5": 90.0}))

    def test_en_rad(self):
        self.assertEqual(kommunen.en_rad([["x"]], 2026, "Kommunal"), ["x"])
        with self.assertRaisesRegex(SystemExit, "2026: väntade en rad för Kommunal, hittade 0"):
            kommunen.en_rad([], 2026, "Kommunal")


if __name__ == "__main__":
    unittest.main()
