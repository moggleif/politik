"""Stegen i gor_prognos, ett i taget, med påhittade serier där facit går
att räkna för hand."""

import unittest
from datetime import date

from stod import ladda

prognos = ladda("gor_prognos")


def serie(*ack):
    """Ackumulerat antal med dagar kvar räknat nedåt till 0."""
    return {len(ack) - 1 - i: {"antal": 0, "ack": a} for i, a in enumerate(ack)}


class TestSteg(unittest.TestCase):
    def test_dagserie_ackumulerar_per_dag_kvar(self):
        egna = [{"perDag": {"2026-09-11": 2, "2026-09-12": 1}}, {"perDag": {"2026-09-12": 4}}]
        self.assertEqual(prognos.dagserie(["2026-09-11", "2026-09-12"], egna, date(2026, 9, 13)),
                         {2: {"antal": 2, "ack": 2}, 1: {"antal": 5, "ack": 7}})

    def test_riket_har_alla_lokaler(self):
        lokaler = [{"LÄNSKOD": "13", "KOMMUNKOD": "84"}, {"LÄNSKOD": "14", "KOMMUNKOD": "80"}]
        self.assertEqual(prognos.omradets_lokaler(lokaler, "00"), lokaler)
        self.assertEqual(prognos.omradets_lokaler(lokaler, "1384"), lokaler[:1])

    def test_tidigare_punkter_nyast_forst(self):
        serier = {2018: serie(25, 50, 100), 2022: serie(50, 80, 100)}
        andelar, punkter = prognos.tidigare_punkter(serier, [2018, 2022], 1, 40)
        self.assertEqual(andelar, [0.8, 0.5])
        self.assertEqual(punkter, [{"ar": 2022, "andel": 0.8, "slut": 50},
                                   {"ar": 2018, "andel": 0.5, "slut": 80}])

    def test_utan_tidigare_punkter_stannar(self):
        with self.assertRaises(SystemExit):
            prognos.tidigare_punkter({2018: serie(0, 0)}, [2018], 1, 10)

    def test_banorna_en_rad_per_dag(self):
        rader = prognos.banorna(serie(50, 100), 1, 40, {"lag": 60, "modell": 80, "hog": 90})
        self.assertEqual(rader, [{"kvar": 1, "lag": 40, "modell": 40, "hog": 40},
                                 {"kvar": 0, "lag": 60, "modell": 80, "hog": 90}])


if __name__ == "__main__":
    unittest.main()
