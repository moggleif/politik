"""Valresultatbyggets steg ett i taget, med påhittade distrikt."""

import unittest

from stod import ladda, valdistrikt

troskel = ladda("valresultat_troskel")
distrikt = ladda("valresultat_distrikt")
harkomst = ladda("valresultat_harkomst")


def indelning(per_ar, jamforbarhet=None, harkomstdata=None):
    """per_ar: {år: [distrikt]}."""
    ar = sorted(per_ar)
    return distrikt.Indelning(ar, {a: {d["kod"]: d for d in per_ar[a]} for a in ar},
                              jamforbarhet or {}, harkomstdata or {})


class TestTroskeln(unittest.TestCase):

    def test_troskeln_mats_pa_kommunen(self):
        ind = indelning({2022: [valdistrikt("1", "Norr", {"M": 96, "Litet": 4}, 100),
                                valdistrikt("2", "Söder", {"M": 100}, 100)]})
        # 4 av 200 är 2 %: under tröskeln, fast 4 % i Norr
        self.assertEqual(troskel.partier_over_troskeln(
            ind.distrikt_per_ar, ind.ar, None), {"M"})

    def test_given_union_galler_fore_valets_egen(self):
        self.assertEqual(troskel.partier_over_troskeln({}, [], {"M", "X"}), {"M", "X"})


class TestVikTillOvriga(unittest.TestCase):

    def test_sma_partier_laggs_i_ovr_och_summan_bestar(self):
        ind = indelning({2022: [valdistrikt("1", "Norr",
                                            {"M": 90, "A": 6, "B": 4}, 100)]})
        troskel.vik_till_ovriga(ind.distrikt_per_ar, {"M"})
        self.assertEqual(ind.distrikt_per_ar[2022]["1"]["roster"],
                         {"M": 90, "ÖVR": 10})

    def test_ovr_utan_roster_finns_kvar_som_nolla(self):
        self.assertEqual(troskel.vik_ihop({"M": 10, "ÖVR": 0}, {"M"}),
                         {"M": 10, "ÖVR": 0})


class TestUtanValsedel(unittest.TestCase):
    """"Fanns inte" mot "fick inga röster"."""

    def rader_och_totalt(self):
        rad = {"roster": {"L": {"2022": 0, "2026": 0}, "ÖVR": {"2022": 0, "2026": 0}},
               "harkomst": {"2022": {"roster": {"L": 3, "M": 5}}}}
        totalt = {"roster": {"L": {"2022": 0, "2026": 7},
                             "ÖVR": {"2022": 0, "2026": 0}}}
        return [rad], totalt

    def test_ar_utan_roster_i_kommunen_blir_null(self):
        rader, totalt = self.rader_och_totalt()
        troskel.utan_valsedel(totalt, rader, [2022, 2026])
        self.assertIsNone(totalt["roster"]["L"]["2022"])
        self.assertIsNone(rader[0]["roster"]["L"]["2022"])
        self.assertNotIn("L", rader[0]["harkomst"]["2022"]["roster"])

    def test_noll_i_distriktet_ar_en_riktig_nolla(self):
        rader, totalt = self.rader_och_totalt()
        troskel.utan_valsedel(totalt, rader, [2022, 2026])
        self.assertEqual(rader[0]["roster"]["L"]["2026"], 0)

    def test_ovr_blir_aldrig_null(self):
        rader, totalt = self.rader_och_totalt()
        troskel.utan_valsedel(totalt, rader, [2022, 2026])
        self.assertEqual(totalt["roster"]["ÖVR"]["2022"], 0)
        self.assertEqual(rader[0]["roster"]["ÖVR"]["2022"], 0)


class TestDistrikten(unittest.TestCase):

    def setUp(self):
        self.ind = indelning({
            2022: [valdistrikt("1", "Öster", {"M": 1}, 1),
                   valdistrikt("2", "Gamla", {"M": 1}, 1)],
            2026: [valdistrikt("1", "Öster", {"M": 1}, 1),
                   valdistrikt("3", "Alla", {"M": 1}, 1),
                   valdistrikt("0", "Uppsamling", {"M": 1}, 1, uppsamling=True)],
        })

    def test_senaste_valets_distrikt_i_namnordning_utan_uppsamling(self):
        self.assertEqual(distrikt.distrikt_i_senaste_valet(self.ind), ["3", "1"])

    def test_nedlagt_distrikt_far_sitt_sista_val(self):
        self.assertEqual(distrikt.nedlagda(self.ind, ["3", "1"]),
                         [{"kod": "2", "namn": "Gamla", "sistaVal": 2022}])

    def test_ar_utan_distriktet_blir_null(self):
        rad = distrikt.distriktsrad(self.ind, "3")
        self.assertEqual(rad["roster"]["M"], {"2022": None, "2026": 1})
        self.assertEqual(rad["kod"], {"2026": "3"})


class TestLaggPaHarkomst(unittest.TestCase):

    def test_nytt_distrikt_far_halften_av_det_gamla(self):
        ind = indelning(
            {2022: [valdistrikt("1", "Gamla", {"M": 60, "S": 40}, 100)],
             2026: [valdistrikt("2", "Nya", {"M": 1}, 1)]},
            {"overgangar": {"2022-2026": {"2": {"foregaende": [
                {"kod": "1", "andel": 50.0}]}}}})
        rader = [{}]
        harkomst.lagg_pa_harkomst(ind, rader, ["2"])
        self.assertEqual(rader[0]["harkomst"]["2022"], {
            "roster": {"M": 30, "S": 20}, "giltiga": 50,
            "fran": [{"kod": "1", "namn": "Gamla", "andel": 100.0}]})

    def test_utan_ursprung_ingen_harkomst(self):
        ind = indelning({2022: [valdistrikt("1", "Gamla", {"M": 1}, 1)],
                         2026: [valdistrikt("2", "Nya", {"M": 1}, 1)]})
        rader = [{}]
        harkomst.lagg_pa_harkomst(ind, rader, ["2"])
        self.assertNotIn("harkomst", rader[0])


if __name__ == "__main__":
    unittest.main()
