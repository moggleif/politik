"""Stegen i hamta_kolada, ett i taget, med påhittade Kolada-poster."""

import unittest

from stod import ladda

kolada = ladda("hamta_kolada")


class TestSteg(unittest.TestCase):
    def test_bara_hela_befolkningen_och_bara_varden(self):
        rad = {"values": [{"gender": "T", "value": 1.5}, {"gender": "K", "value": 2.0},
                          {"value": 3.0}, {"gender": "T", "value": None}]}
        self.assertEqual(list(kolada.varden(rad)), [1.5, 3.0])

    def test_sidan_laggs_till_per_nyckeltal_omrade_och_ar(self):
        ut = {"N1": {"1384": {"2020": 1}}}
        kolada.lagg_till_sidan(ut, {"values": [
            {"kpi": "N1", "municipality": "1384", "period": 2021, "values": [{"value": 2}]}]})
        self.assertEqual(ut, {"N1": {"1384": {"2020": 1, "2021": 2}}})

    def test_nyckeltalspost_har_alla_omraden_sorterade(self):
        post = kolada.nyckeltalspost({"kolada": "N1"}, {"titel": "T", "definition": "D"},
                                     {"1384": {"2021": 2, "2020": 1}}, ["1384", "0000"])
        self.assertEqual(post, {"kolada": "N1", "definition": "D", "koladaTitel": "T",
                                "omraden": {"1384": {"2020": 1, "2021": 2}, "0000": {}}})

    def test_seriens_rad(self):
        rad = {"kolada": "N1", "nyckel": "perElev"}
        self.assertEqual(kolada.seriens_rad(rad, "0000", {}), "  N1 perElev           0000: inga år")
        self.assertEqual(kolada.seriens_rad(rad, "1384", {"2020": 1, "2021": 2.25}),
                         "  N1 perElev           1384: 2020–2021 (2 år), senast 2.2")


if __name__ == "__main__":
    unittest.main()
