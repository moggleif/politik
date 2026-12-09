"""Stegen i build_befolkning.py var för sig: årsraderna och seriens post."""

import unittest

from stod import ladda

befolkning = ladda("build_befolkning")


class TestStegen(unittest.TestCase):
    def test_arsrader(self):
        rader = befolkning.arsrader({2020: 50, 2021: 60}, {2020: 200})
        self.assertEqual(rader[2020], {"antal": 50, "andel": 25.0,
                                       "forandring": None, "index": 100.0})
        self.assertEqual(rader[2021], {"antal": 60, "andel": None,
                                       "forandring": 10, "index": 120.0})

    def test_seriepost(self):
        post = befolkning.seriepost("total", "Hela", {2020: 5, 2021: 9, 2022: 7}, {})
        self.assertFalse(post["arGrupp"])
        self.assertEqual((post["hogsta"], post["hogstaAr"]), (9, 2021))
        self.assertEqual((post["lagsta"], post["lagstaAr"]), (5, 2020))
        self.assertEqual((post["forsta"], post["sista"]), (5, 7))


if __name__ == "__main__":
    unittest.main()
