"""Grundskolebyggets steg ett i taget, med prickade och dolda värden."""

import unittest
from unittest import mock

from stod import ladda, GrundskolorStod

matt = ladda("grundskolor_matt")
skolmodul = ladda("grundskolor_skolor")
snitt = ladda("grundskolor_snitt")


class TestMatt(unittest.TestCase):
    def test_cirka_100_och_dolt(self):
        cirka = {"behorigYrkes": None, "markor": {"behorigYrkes": "~100"}}
        dolt = {"behorigYrkes": None, "markor": {"behorigYrkes": ".."}}
        self.assertEqual(matt.enhetens_varde(cirka, "behorigYrkes"), matt.CIRKA_100)
        self.assertIsNone(matt.enhetens_varde(dolt, "behorigYrkes"))

    def test_vikt_som_saknas_eller_ar_noll_ger_inget_snitt(self):
        self.assertIsNone(matt.vagt([1.0, 2.0], [None, 3]))
        self.assertIsNone(matt.vagt([1.0, 2.0], [0, 3]))
        self.assertEqual(matt.vagt([1.0, 3.0], [1, 1]), 2.0)

    def test_markering(self):
        self.assertIsNone(matt.markering(0, 2))
        self.assertEqual(matt.markering(2, 2), "ca100")
        self.assertEqual(matt.markering(1, 2), "ungefar")

    def test_avrunda_halvor_uppat(self):
        self.assertEqual(matt.avrunda(217.35), 217.4)


class TestSkolor(GrundskolorStod, unittest.TestCase):
    SKOLOR = [{"id": "s", "namn": "S", "enheter": ["1", "2"]}]

    def test_dold_elevantal_ger_null_inte_summa(self):
        rader = [self.enhet("1", "S A", 30, 240.0), self.enhet("2", "S B", None, 250.0)]
        self.assertIsNone(skolmodul.arsvarde(rader)["antal"])
        self.assertEqual(skolmodul.arsvarde(rader)["enheter"], 2)

    def test_enhetslistan_tar_senaste_namnet(self):
        namn = {("s", "1"): {2024: "Gamla", 2025: "Nya"}, ("t", "9"): {2024: "T"}}
        self.assertEqual(skolmodul.enhetslista("s", namn), [
            {"kod": "1", "namn": "Nya", "forstaAr": 2024, "sistaAr": 2025}])

    def test_okand_enhet_stoppar(self):
        with mock.patch.object(skolmodul, "GRUNDSKOLOR", self.SKOLOR):
            with self.assertRaises(SystemExit):
                skolmodul.fordela([{"ar": 2025, "enheter": [self.enhet("9", "X", 1, 200.0)]}])

    def test_foregangare_utan_data_stoppar(self):
        with self.assertRaises(SystemExit):
            skolmodul.kontrollera_foregangare([{"id": "s", "namn": "S",
                                                "foregangare": [{"id": "borta"}]}])


class TestSnitt(unittest.TestCase):
    def test_kommunala_enheter_av_typ(self):
        fil = {"enheter": [{"huvudman": "Kommunal"}, {"huvudman": "Enskild"}]}
        self.assertEqual(len(snitt.enheter_av_typ(fil, "Samtliga")), 2)
        self.assertEqual(len(snitt.enheter_av_typ(fil, "Enskild")), 1)

    def test_dolt_elevantal_stoppar_kontrollen(self):
        with self.assertRaises(SystemExit):
            snitt.kontrollera_antal({"ar": 2025}, "X", [10, None], {"antal": 10})


if __name__ == "__main__":
    unittest.main()
