"""Stegen i hamta_scb och hamta_bnp, ett i taget, med påhittade serier."""

import unittest
from unittest import mock

from stod import ladda

scb = ladda("hamta_scb")
bnp = ladda("hamta_bnp")


class TestSteg(unittest.TestCase):
    def test_bnp_serierna_sorteras_pa_ar(self):
        ut = bnp.utdata({"2021": 2, "2020": 1}, {"2020": 10})
        self.assertEqual(list(ut["bnpLopandePriser"]), ["2020", "2021"])
        self.assertEqual(ut["folkmangd"], {"2020": 10})

    def test_scb_utdata_har_serierna(self):
        ut = scb.utdata("Kungsbacka", "1384", ({"2020": 1}, {"16-19": {"2020": 2}}, {"2020": {"0": 3}}))
        self.assertEqual((ut["kommun"], ut["regionkod"], ut["folkmangd"], ut["aldersgrupper"], ut["perAlder"]),
                         ("Kungsbacka", "1384", {"2020": 1}, {"16-19": {"2020": 2}}, {"2020": {"0": 3}}))

    def test_scb_kontrollerar_grupperna_mot_aldrarna(self):
        with mock.patch.object(scb, "hamta_serie", return_value={}), \
             mock.patch.object(scb, "komplettera", side_effect=lambda _r, s, _a=None: s), \
             mock.patch.object(scb, "hamta_per_alder", return_value={}), \
             mock.patch.object(scb, "komplettera_per_alder", side_effect=lambda _r, s, _a: s), \
             mock.patch.object(scb, "kontrollera") as kontrollera:
            scb.hamta_allt("1384", (16, 19))
        kontrollera.assert_called_once()


if __name__ == "__main__":
    unittest.main()
