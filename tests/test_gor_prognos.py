"""gor_prognos: prognosen för förtidsrösterna räknad för hand på tre
påhittade val, och serierna per område ur Valmyndighetens filer."""

import tempfile
import unittest
from pathlib import Path
from unittest import mock

from stod import ladda

prognos = ladda("gor_prognos")


def serie(**ack_per_kvar):
    """serie(k2=40, k0=100): ackumulerat antal vid 2 och 0 dagar kvar."""
    return {int(k[1:]): {"antal": None, "ack": v} for k, v in ack_per_kvar.items()}


# 2018 hade 40 % inne vid två dagar kvar, 2022 hade 50 %; 2026 har 60 inne.
SERIER = {2018: serie(k2=40, k0=100), 2022: serie(k2=50, k1=75, k0=100), 2026: serie(k2=60)}


class TestAndelarna(unittest.TestCase):
    def test_andel_inne_och_slutsumman(self):
        self.assertEqual(prognos.slutsumma(SERIER[2022]), 100)
        self.assertEqual(prognos.andel_inne(SERIER[2022], 2), 0.5)
        self.assertIsNone(prognos.andel_inne(SERIER[2022], 5))
        self.assertIsNone(prognos.andel_inne(serie(k2=0, k0=0), 2))

    def test_traffsakerheten_provas_pa_avgjorda_val(self):
        # 2022 ur 2018:s andel: 50 / 0,4 = 125 mot facit 100, alltså 25 % fel.
        self.assertEqual(prognos.traffsakerhet({a: SERIER[a] for a in (2018, 2022)}, 2),
                         {"antal": 1, "medel": 25.0, "storsta": 25.0})
        self.assertIsNone(prognos.traffsakerhet({2022: SERIER[2022]}, 2))

    def test_banan_foljer_forra_valets_monster(self):
        # Förra valet hade 50 kvar efter brytpunkten, 25 av dem dag 1.
        self.assertEqual(prognos.bana(SERIER[2022], 2, 60, 110), [(2, 60), (1, 85), (0, 110)])


class TestPrognosen(unittest.TestCase):
    def test_omfang_modell_och_banor_for_hand(self):
        ut = prognos.stall_prognos(SERIER, 2)
        # Snittandel 0,45 ger 60 / 0,45 = 133,3; som förra valet 60 + 50 = 110;
        # ur 2022:s andel 120 och ur 2018:s 150.
        self.assertEqual((ut["ack"], ut["forraValet"], ut["forraValetVid"],
                          ut["forraValetSlut"], ut["snittAndel"]), (60, 2022, 50, 100, 0.45))
        self.assertEqual(ut["punkter"], [{"ar": 2022, "andel": 0.5, "slut": 120},
                                         {"ar": 2018, "andel": 0.4, "slut": 150}])
        self.assertEqual((ut["modell"], ut["somForra"], ut["lag"], ut["hog"]),
                         (133, 110, 110, 150))
        self.assertEqual(ut["bana"], [{"kvar": 2, "lag": 60, "modell": 60, "hog": 60},
                                      {"kvar": 1, "lag": 85, "modell": 97, "hog": 105},
                                      {"kvar": 0, "lag": 110, "modell": 133, "hog": 150}])
        self.assertEqual(ut["prov"]["medel"], 25.0)

    def test_brytpunkt_som_inte_finns_stoppar(self):
        with self.assertRaises(SystemExit):
            prognos.stall_prognos(SERIER, 3)

    def test_inget_tidigare_val_vid_brytpunkten_stoppar(self):
        with self.assertRaises(SystemExit):
            prognos.stall_prognos({2022: serie(k1=1, k0=2), 2026: serie(k2=60)}, 2)


def rad(lan, kommun, lokalid, per_dag):
    return {"LÄNSKOD": lan, "KOMMUNKOD": kommun, "LOKALID": lokalid, "perDag": per_dag}


class TestSerierna(unittest.TestCase):
    def test_riket_och_kommunen_per_dagar_kvar_utan_summaraden(self):
        datum = ["2022-09-09", "2022-09-10"]
        rader = [rad("13", "84", "1", {"2022-09-09": 3, "2022-09-10": 4}),
                 rad("14", "80", "2", {"2022-09-09": 10}),
                 rad("", "", "", {"2022-09-09": 13, "2022-09-10": 4})]
        with tempfile.TemporaryDirectory() as mapp:
            (Path(mapp) / "mottagna_2022.csv").write_bytes(b"")
            with mock.patch.object(prognos, "IN_MAPP", Path(mapp)), \
                 mock.patch.object(prognos, "tolka_csv", return_value=(datum, rader)):
                ut = prognos.las_serier()
        self.assertEqual(ut["1384"][2022], {2: {"antal": 3, "ack": 3}, 1: {"antal": 4, "ack": 7}})
        self.assertEqual(ut["00"][2022], {2: {"antal": 13, "ack": 13}, 1: {"antal": 4, "ack": 17}})


if __name__ == "__main__":
    unittest.main()
