"""Prognosernas fyra mått, ett i taget, med facit räknat för hand."""

import unittest

from stod import ladda

matt = ladda("prognosmatt")

UTFALL = {2020: 1000, 2021: 1100, 2022: 1200}


def rapport(ar, prognos, **extra):
    return dict({"prognosAr": ar, "prognos": {str(a): v for a, v in prognos.items()}},
                **extra)


class TestFelPerPrognos(unittest.TestCase):

    def test_avvikelse_mot_utfallet_per_malar(self):
        [p] = matt.fel_per_prognos([rapport(2020, {2021: 1210, 2023: 1500})], UTFALL, None)
        # 1210 mot 1100: +110, +10 %; 2023 saknar utfall
        self.assertEqual(p["avvikelser"], {"2021": {
            "prognos": 1210, "utfall": 1100, "diff": 110, "pct": 10.0, "avstand": 1}})

    def test_rapport_utan_serien_hoppas_over_och_resten_sorteras(self):
        prognoser = matt.fel_per_prognos(
            [rapport(2021, {2022: 1200}, aldersgrupper={"16-19": {"2022": 60}}),
             rapport(2020, {2021: 1100})],
            {2022: 50}, "16-19")
        self.assertEqual([p["prognosAr"] for p in prognoser], [2021])
        self.assertEqual(prognoser[0]["avvikelser"]["2022"]["pct"], 20.0)
        self.assertIn("raden 16-19 år", prognoser[0]["sidhanvisning"])


class TestTraffsakerhetPerAvstand(unittest.TestCase):

    def test_storlek_och_riktning_skiljs_at(self):
        # Avstånd 1: +10 % och −10 %: felen är stora men tar ut varandra
        prognoser = matt.fel_per_prognos(
            [rapport(2020, {2021: 1210}), rapport(2021, {2022: 1080})], UTFALL, None)
        [rad] = matt.traffsakerhet_per_avstand(prognoser)
        self.assertEqual((rad["avstand"], rad["medelAbsPct"], rad["medelPct"]), (1, 10.0, 0.0))
        self.assertEqual((rad["antalOver"], rad["antal"], rad["argangar"]), (1, 2, [2020, 2021]))

    def test_negativt_avstand_raknas_inte(self):
        prognoser = matt.fel_per_prognos([rapport(2021, {2020: 1100})], UTFALL, None)
        self.assertEqual(matt.traffsakerhet_per_avstand(prognoser), [])


class TestSkevhet(unittest.TestCase):

    def test_per_argang_och_byte_av_riktning(self):
        prognoser = matt.fel_per_prognos(
            [rapport(2019, {2020: 1050, 2021: 1155}), rapport(2021, {2022: 1140})],
            UTFALL, None)
        per_argang = matt.skevhet_per_argang(prognoser)
        self.assertEqual([(a["prognosAr"], a["medelPct"], a["maxAvstand"]) for a in per_argang],
                         [(2019, 5.0, 2), (2021, -5.0, 1)])
        skev = matt.skevhet(prognoser, per_argang)
        self.assertEqual((skev["antal"], skev["antalOver"], skev["medelPct"],
                          skev["medelAbsPct"]), (3, 2, 1.67, 5.0))
        self.assertTrue(skev["bytterRiktning"])

    def test_inga_avvikelser_ingen_skevhet(self):
        self.assertIsNone(matt.skevhet([], []))


class TestFelVidHorisont(unittest.TestCase):

    def test_bara_ett_ar_fram_raknas(self):
        avv = [{"avstand": 2, "pct": 9.0}, {"avstand": 1, "pct": 3.456}]
        self.assertEqual(matt.fel_vid_horisont(avv), 3.46)
        self.assertIsNone(matt.fel_vid_horisont([{"avstand": 2, "pct": 9.0}]))


if __name__ == "__main__":
    unittest.main()
