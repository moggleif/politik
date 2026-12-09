"""build_resurser: delfunktionerna var för sig, med grenarna som dagens
data inte går igenom."""

import unittest

from stod import ladda

resurser = ladda("build_resurser")


def post(enhet, **omraden):
    return {"nyckel": "n", "etikett": "E", "enhet": enhet, "kolada": "N1", "omraden": omraden}


class TestSerier(unittest.TestCase):
    def test_serie_med_ytterlagen(self):
        s = resurser.serie({"2021": 3.14, "2020": 5.06, "2022": 1.0}, 1)
        self.assertEqual((s["varden"], s["forstaAr"], s["sista"], s["hogstaAr"], s["lagstaAr"]),
                         ({2020: 5.1, 2021: 3.1, 2022: 1.0}, 2020, 1.0, 2020, 2022))

    def test_tom_serie_blir_none(self):
        self.assertIsNone(resurser.serie({}, 1))

    def test_decimalerna_foljer_enheten_och_tomma_omraden_utelamnas(self):
        kronor = resurser.bygg_post(post("kronor per elev", a={"2020": 1234.6}, b={}))
        procent = resurser.bygg_post(dict(post("procent", a={"2020": 1.26}), tecken=True))
        self.assertEqual((kronor["omraden"]["a"]["forsta"], list(kronor["omraden"])), (1235, ["a"]))
        self.assertEqual((procent["omraden"]["a"]["forsta"], procent["tecken"]), (1.3, True))
        self.assertNotIn("tecken", kronor)


class TestSkolaldern(unittest.TestCase):
    def test_sex_till_femton_ar_summeras(self):
        rad = {str(a): 10 for a in range(0, 20)}
        ut = resurser.skolalderns_andel({"perAlder": {"2020": rad, "2021": rad,
                                                      "2019": {"6": 1}},
                                         "folkmangd": {"2020": "400", "2019": "10"}})
        self.assertEqual(ut, {2020: {"antal": 100, "andel": 25.0}})

    def test_utan_data_tomt(self):
        self.assertEqual(resurser.skolalderns_andel({}), {})


class TestIndexOchReferens(unittest.TestCase):
    def test_indexerad_med_bas_och_utan(self):
        self.assertEqual(resurser.indexerad({2020: 4.0, 2021: 5.0}, 2020), {2020: 100.0, 2021: 125.0})
        self.assertEqual(resurser.indexerad({2020: 0, 2021: 5.0}, 2020), {})
        self.assertEqual(resurser.indexerad({2021: 5.0}, 2020), {})

    def test_referensaren_skiljer_ar_som_inte_gar_ihop(self):
        def nyckeltal(**varden):
            return {"omraden": {"1384": {"varden": varden}}}
        ut = resurser.referensaren({
            "faktisk": nyckeltal(**{"2016": 110.0, "2017": 105.0, "2018": 100.0, "2019": 1.0}),
            "referens": nyckeltal(**{"2016": 100.0, "2017": 100.0, "2018": 100.0, "2019": 0}),
            "avvikelseProcent": nyckeltal(**{"2016": 10.05, "2017": 2.0, "2019": 1.0})})
        self.assertEqual(ut, {"ar": ["2016"], "utelamnade": ["2017"], "tolerans": 0.1})

    def test_referensaren_utan_nyckeltal(self):
        self.assertEqual(resurser.referensaren({})["ar"], [])


class TestAndelAvBnp(unittest.TestCase):
    def test_kronor_per_invanare_mot_bnp(self):
        per = {"perInvanare": {"omraden": {resurser.RIKET: {"varden": {2020: 10000.4, 2021: 1.0,
                                                                       2022: 1.0}}}}}
        bnp = {"bnpLopandePriser": {"2020": "5000000", "2021": 0},
               "folkmangd": {"2020": "10000000", "2021": "1"}}
        self.assertEqual(resurser.andel_av_bnp(per, bnp),
                         {2020: {"perInvanare": 10000, "totalMnkr": 100004, "andel": 2.0}})

    def test_utan_riket_tomt(self):
        self.assertEqual(resurser.andel_av_bnp({}, {}), {})


if __name__ == "__main__":
    unittest.main()
