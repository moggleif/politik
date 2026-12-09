"""Stegen i build_kull.py var för sig: parningens delar och kullarnas statusar."""

import unittest

from stod import ladda

kohorter = ladda("kull_kohorter")
par = ladda("kull_par")
build_kull = ladda("build_kull")


def utbildning(program, skolor, poang):
    return {"program": program, "skolhistorik": [{"skola": s} for s in skolor],
            "varden": {"2020": {"betygspoang": poang}}}


class TestParningen(unittest.TestCase):
    def test_gemensamma_skolor_bara_i_bada(self):
        slut = {"skolor": [{"kort": "A", "namn": "Skola A"},
                           {"kort": "B", "namn": "Skola B"}]}
        merit = {"skolor": [{"kort": "A"}, {"kort": "C"}]}
        self.assertEqual(par.gemensamma_skolor(slut, merit), {"A": "Skola A"})

    def test_kandidater_kraver_hemskolan_i_historiken(self):
        slut = {"utbildningar": [utbildning("NA", ["Skola A"], 14.0),
                                 utbildning("NA", ["Skola B"], 13.0)]}
        hittade = par.kandidater({"namn": "NA"}, slut, "Skola B")
        self.assertEqual([u["skolhistorik"] for u in hittade],
                         [[{"skola": "Skola B"}]])

    def test_har_poang_skiljer_prickning(self):
        self.assertTrue(par.har_poang(utbildning("NA", [], 14.0)))
        self.assertFalse(par.har_poang(utbildning("NA", [], None)))


class TestStatusar(unittest.TestCase):
    def test_antagning_utan_rapport(self):
        self.assertEqual(kohorter.antagningsstatus({"varden": {}}, {"ar": [2019]}, 2020),
                         {"status": "rapport_saknas"})

    def test_examen_i_framtiden(self):
        self.assertEqual(kohorter.examensstatus({"varden": {}}, {"ar": [2023]}, 2024),
                         {"status": "framtid"})

    def test_mitt_i_serien(self):
        mp = {"varden": {"2018": {}, "2022": {}}}
        self.assertTrue(kohorter.mitt_i_serien(mp, 2020))
        self.assertFalse(kohorter.mitt_i_serien(mp, 2018))
        self.assertFalse(kohorter.mitt_i_serien({"varden": {}}, 2020))

    def test_behall_tom_rad_bara_mitt_i_serien(self):
        tom = {"status": "rapport_saknas"}
        framtid = {"status": "framtid"}
        self.assertTrue(kohorter.behall(tom, framtid, True))
        self.assertFalse(kohorter.behall(tom, framtid, False))
        self.assertTrue(kohorter.behall(tom, {"status": "sekretess"}, False))


class TestUtdata(unittest.TestCase):
    def test_kalluppgift(self):
        data = {"kallor": [{"ar": 2019, "hamtad": "2026-01-02"},
                           {"ar": 2021, "hamtad": "2026-03-04"}]}
        self.assertEqual(build_kull.kalluppgift(data),
                         {"antal": 2, "forsta": 2019, "sista": 2021,
                          "hamtad": "2026-03-04"})


if __name__ == "__main__":
    unittest.main()
