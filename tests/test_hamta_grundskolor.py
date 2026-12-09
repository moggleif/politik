"""hamta_grundskolor: ett läsår ur rapport 139, 5, 138 och 53, och
stoppvillkoren när rapporterna inte går ihop."""

import unittest
from unittest import mock

from stod import csvtext, ladda

hamta = ladda("hamta_grundskolor")
skolverket = ladda("skolverket")
KOMMUN = ["Kungsbacka", "1384"]
LASAR = ["Valt läsår: 2025/26"]


def rubrik(rader):
    return [r if isinstance(r, str) else r[0] for r in rader]


def enhet(kod):
    return [f"Skola {kod}", kod] + KOMMUN + ["Kommunal", "Huvudman", "1"]


def rapport_139(*enheter, yrkes="90,0"):
    return csvtext(LASAR, rubrik(hamta.RUBRIK_BETYG),
                   *[enhet(k) + ["50", "80,0", yrkes, "230,0"] for k in enheter])


def rapport_5(*enheter, yrkes="90,0"):
    return csvtext(LASAR, rubrik(hamta.RUBRIK_BEHORIGHET),
                   *[enhet(k) + ["Samtliga", "50", yrkes, "70,0", "60,0", "50,0"]
                     for k in enheter])


def kommunrader(antal="100", yrkes="90,0"):
    b = [KOMMUN + ["Hallands län", "13", h, antal, "80,0", yrkes, "230,0"]
         for h in hamta.HUVUDMAN]
    k = [KOMMUN + ["Hallands län", "13", h, "Samtliga", "100", "90,0", "70,0", "60,0", "50,0"]
         for h in hamta.HUVUDMAN]
    return (csvtext(LASAR, rubrik(hamta.RUBRIK_KOMMUN_BETYG), *b),
            csvtext(LASAR, rubrik(hamta.RUBRIK_KOMMUN_BEHORIGHET), *k))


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
        self.assertIsNone(las(csvtext(LASAR, rubrik(hamta.RUBRIK_BETYG))))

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
        andrad = rubrik(hamta.RUBRIK_BETYG)[:-1] + ["Annat"]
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


if __name__ == "__main__":
    unittest.main()
