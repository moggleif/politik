"""kostnader_omrade.bygg_omrade: en serie för ett område i grenarna som
dagens data inte går igenom – år utan KPI, riket som saknas eller är noll,
basår som saknas och en tom serie."""

import unittest

from stod import ladda

kostnader = ladda("build_kostnader")
omrade = ladda("kostnader_omrade")

KPI = {"2020": 100.0, "2021": 110.0, "2023": 125.0}


class TestByggOmrade(unittest.TestCase):
    def test_fast_pris_forandring_rikes_jamforelse_och_index(self):
        ut = omrade.bygg_omrade({"2020": 100.0, "2021": 121.0}, omrade.Priser(KPI, 2021, 2020),
                                {"2020": 80.0, "2021": 0})
        self.assertEqual(ut["varden"], {
            2020: {"nominell": 100, "fast": 110, "forandring": None, "motRiket": 25.0, "index": 100.0},
            2021: {"nominell": 121, "fast": 121, "forandring": 10.0, "motRiket": None, "index": 110.0}})
        self.assertEqual((ut["forstaFast"], ut["sistaFast"], ut["hogstaAr"], ut["lagstaAr"],
                          ut["realTotal"]), (110, 121, 2021, 2020, 10.0))

    def test_ar_utan_kpi_hoppas_over_i_forandringen(self):
        ut = omrade.bygg_omrade({"2020": 100.0, "2022": 50.0, "2023": 125.0}, omrade.Priser(KPI, 2023))
        self.assertEqual([ut["varden"][a]["fast"] for a in (2020, 2022, 2023)], [125, None, 125])
        self.assertEqual(ut["varden"][2023]["forandring"], 0.0)
        self.assertEqual(ut["varden"][2020]["motRiket"], None)
        self.assertEqual((ut["forsta"], ut["sista"]), (100, 125))

    def test_basar_utan_varde_ger_inget_index(self):
        ut = omrade.bygg_omrade({"2021": 110.0}, omrade.Priser(KPI, 2021, 2020))
        self.assertIsNone(ut["varden"][2021]["index"])

    def test_utan_fasta_priser_inga_extremvarden(self):
        ut = omrade.bygg_omrade({"2022": 50.0}, omrade.Priser(KPI, 2021))
        self.assertEqual(ut["varden"][2022]["fast"], None)
        self.assertNotIn("hogsta", ut)

    def test_tom_serie(self):
        self.assertEqual(omrade.bygg_omrade({}, omrade.Priser(KPI, 2021)),
                         {"varden": {}, "forstaAr": None, "sistaAr": None,
                          "forsta": None, "sista": None})

    def test_forsta_fasta_noll_ger_ingen_real_total(self):
        ut = omrade.bygg_omrade({"2020": 0.0, "2021": 110.0}, omrade.Priser(KPI, 2021))
        self.assertEqual((ut["varden"][2021]["forandring"], ut["realTotal"]), (None, None))


class TestStegen(unittest.TestCase):
    def test_fast_pris_utan_kpi_ar_inget(self):
        priser = omrade.Priser(KPI, 2021)
        self.assertEqual(priser.fast(100.0, 2020), 110.0)
        self.assertIsNone(priser.fast(100.0, 2022))
        self.assertIsNone(omrade.Priser(KPI, 2022).fast(100.0, 2020))

    def test_basvarde_kraver_basaret_i_serien(self):
        self.assertIsNone(omrade.Priser(KPI, 2021, 2019).basvarde({"2020": 1.0}))
        self.assertIsNone(omrade.Priser(KPI, 2021).basvarde({"2020": 1.0}))

    def test_mot_riket_noll_eller_saknat_ar_inget(self):
        self.assertIsNone(omrade.mot_riket(100.0, {"2020": 0}, 2020))
        self.assertIsNone(omrade.mot_riket(100.0, None, 2020))
        self.assertEqual(omrade.mot_riket(110.0, {"2020": 100.0}, 2020), 10.0)

    def test_forandringen_tar_narmast_foregaende_ar_med_fast_pris(self):
        rader = omrade.lopande({"2020": 100.0, "2022": 1.0, "2023": 125.0},
                               omrade.Priser(KPI, 2023), None)
        self.assertIsNone(rader[2022]["forandring"])
        self.assertEqual(rader[2023]["forandring"], 0.0)


class TestBasar(unittest.TestCase):
    def test_forsta_gemensamma_aret_eller_inget(self):
        self.assertEqual(kostnader.basar({"omraden": {"a": {"2019": 1, "2020": 1}, "b": {"2020": 1},
                                                      "c": {}}}), 2020)
        self.assertIsNone(kostnader.basar({"omraden": {"a": {"2019": 1}, "b": {"2020": 1}}}))
        self.assertIsNone(kostnader.basar({"omraden": {"a": {}}}))


if __name__ == "__main__":
    unittest.main()
