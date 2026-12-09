"""Resursbyggets steg ett i taget: serierna och jämförelserna."""

import unittest

from stod import ladda

serier = ladda("resurser_serier")
jmf = ladda("resurser_jamforelser")


def post(nyckel, kod, varden):
    return {"nyckel": nyckel, "omraden": {kod: {"varden": varden}}}


class TestSerier(unittest.TestCase):
    def test_kronor_per_elev_utan_decimaler_och_tomt_omrade_faller_bort(self):
        rad = serier.bygg_post({"nyckel": "n", "etikett": "e", "kolada": "N1",
                                "enhet": "kronor per elev",
                                "omraden": {"1384": {"2020": 1234.6}, "0000": {}}})
        self.assertEqual(rad["omraden"]["1384"]["varden"], {2020: 1235})
        self.assertNotIn("0000", rad["omraden"])

    def test_alla_ar_tar_med_befolkningens_ar(self):
        s = [{"omraden": {"1384": {"varden": {2020: 1}}}}]
        self.assertEqual(serier.alla_ar(s, {2019: {}}), [2019, 2020])


class TestJamforelser(unittest.TestCase):
    def test_ofullstandigt_ar_raknas_inte(self):
        scb = {"folkmangd": {"2020": 1000, "2021": 1000},
               "perAlder": {"2020": {str(a): 10 for a in range(6, 16)},
                            "2021": {str(a): 10 for a in range(6, 15)}}}
        self.assertEqual(jmf.skolalderns_andel(scb), {2020: {"antal": 100, "andel": 10.0}})

    def test_jamforelse_utan_gemensamt_ar_ar_null(self):
        per = {"andelDrift": post("andelDrift", "1384", {2020: 5.0})}
        self.assertIsNone(jmf.jamforelse(per, {2019: {"andel": 1.0}}))
        j = jmf.jamforelse(per, {2020: {"andel": 2.0}})
        self.assertEqual((j["basAr"], j["budgetandel"], j["barnandel"]),
                         (2020, {2020: 100.0}, {2020: 100.0}))

    def test_referensar_som_inte_gar_ihop_utelamnas(self):
        per = {"faktisk": post("faktisk", "1384", {2020: 110.0, 2021: 110.0}),
               "referens": post("referens", "1384", {2020: 100.0, 2021: 100.0}),
               "avvikelseProcent": post("avvikelseProcent", "1384", {2020: 10.0, 2021: 5.0})}
        r = jmf.referensaren(per)
        self.assertEqual((r["ar"], r["utelamnade"]), ([2020], [2021]))

    def test_bnp_ar_med_lucka_utelamnas(self):
        per = {"perInvanare": post("perInvanare", "0000", {2020: 10000.0, 2021: 11000.0})}
        bnpfil = {"bnpLopandePriser": {"2020": "5000000"}, "folkmangd": {"2020": "10000000",
                                                                          "2021": "10000000"}}
        self.assertEqual(jmf.andel_av_bnp(per, bnpfil),
                         {2020: {"perInvanare": 10000, "totalMnkr": 100000, "andel": 2.0}})


if __name__ == "__main__":
    unittest.main()
