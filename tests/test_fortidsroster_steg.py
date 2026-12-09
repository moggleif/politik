"""Stegen i build_fortidsroster.py och tolka_csv var för sig."""

import unittest

from stod import ladda

hamta = ladda("hamta_fortidsroster")
omraden = ladda("fortidsroster_omraden")
valet = ladda("fortidsroster_val")
build = ladda("build_fortidsroster")


def rad(lan, kommun, lokalid, per_dag=None):
    return {"LÄNSKOD": lan, "KOMMUNKOD": kommun, "LOKALID": lokalid,
            "LOKAL": f"Lokal {lokalid}", "KOMMUN": "K", "perDag": per_dag or {}}


class TestOmraden(unittest.TestCase):
    def test_dubbletter(self):
        reg = {"a": {"slug": "x"}, "b": {"slug": "x"}, "c": {"slug": "y"}}
        self.assertEqual(omraden.dubbletter(reg), {"x"})

    def test_rader_for_lan_utan_summarad(self):
        rader = [rad("13", "84", "1"), rad("12", "80", "2"), rad("", "", "")]
        lan = {"kod": "13", "typ": "lan"}
        self.assertEqual([r["LOKALID"] for r in omraden.rader_for(lan, rader)], ["1"])


class TestValet(unittest.TestCase):
    def test_har_intraffat(self):
        from datetime import date
        idag = date(2026, 9, 12)
        self.assertTrue(valet.har_intraffat(date(2026, 9, 11), idag, 0))
        self.assertTrue(valet.har_intraffat(idag, idag, 5))
        self.assertFalse(valet.har_intraffat(idag, idag, 0))
        self.assertFalse(valet.har_intraffat(date(2026, 9, 13), idag, 9))

    def test_lokalpost(self):
        post = valet.lokalpost(rad("13", "84", "1", {"d1": 3, "d2": 0, "d3": 7}), ["d1", "d2"])
        self.assertEqual((post["total"], post["dagarMedRoster"], post["storstaDag"]),
                         (3, 1, 3))

    def test_rostberattigade_saknas(self):
        self.assertIsNone(valet.rostberattigade(None, "1384"))
        self.assertIsNone(valet.rostberattigade({"omraden": {}}, "1384"))

    def test_uttag_hoppar_over_ar_utan_lokaler(self):
        indata = build.Indata({2022: (["d"], [rad("12", "80", "2")]),
                               2026: (["d"], [rad("13", "84", "1")])},
                              {"2022": "t1", "2026": "t2"})
        uttag = list(indata.uttag({"kod": "1384", "typ": "kommun"}))
        self.assertEqual([(u.ar, u.hamtad, u.rb) for u in uttag], [(2026, "t2", None)])


class TestTolkaCsv(unittest.TestCase):
    def test_rubrikrad_stannar_vid_saknad_kolumn(self):
        with self.assertRaises(SystemExit):
            hamta.rubrikrad(["LOKALID"])

    def test_datumkolumner(self):
        self.assertEqual(hamta.datumkolumner(["LÄN", "2022-08-24 00:00:00", "2026-08-26"]),
                         [(1, "2022-08-24"), (2, "2026-08-26")])
        with self.assertRaises(SystemExit):
            hamta.datumkolumner(["LÄN"])


if __name__ == "__main__":
    unittest.main()
