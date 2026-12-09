"""hamta_bnp, hamta_kpi och hamta_rostberattigade: SCB:s json-stat2
läses i indexets ordning, och röstberättigade summeras per område."""

import unittest
from unittest import mock

from stod import ladda

bnp = ladda("hamta_bnp")
kpi = ladda("hamta_kpi")
rb = ladda("hamta_rostberattigade")


def jsonstat(ar_till_plats, varden):
    return {"dimension": {"Tid": {"category": {"index": ar_till_plats}}}, "value": varden}


class TestBnpOchKpi(unittest.TestCase):
    SVAR = jsonstat({"2021": 0, "1979": 1, "2020": 2, "2022": 3}, [110, 1, 100, None])

    def test_bnp_ur_indexet_och_utan_saknade_ar(self):
        with mock.patch.object(bnp, "posta", return_value=self.SVAR):
            self.assertEqual(bnp.hamta_bnp(), {"2021": 110.0, "2020": 100.0})

    def test_kpi_sorteras_och_borjar_1980(self):
        svar = jsonstat({"1981": 0, "1979": 1, "1980": 2}, [102, 99, 100])
        with mock.patch.object(kpi, "posta", return_value=svar):
            self.assertEqual(list(kpi.hamta().items()), [("1980", 100.0), ("1981", 102.0)])

    def test_folkmangden_ur_sista_nyckeln(self):
        svar = {"data": [{"key": ["00", "1999"], "values": ["8000"]},
                         {"key": ["00", "2000"], "values": ["8861"]}]}
        with mock.patch.object(bnp, "posta", return_value=svar):
            self.assertEqual(bnp.hamta_folkmangd(), {"2000": 8861})


RUBRIK_2026 = ["Valdistriktskod", "Röstberättigade val till riksdagen",
               "Röstberättigade val till kommunfullmäktige",
               "Röstberättigade val till regionfullmäktige", "Röstberättigade minst ett val"]


class TestRostberattigade(unittest.TestCase):
    def test_summeras_till_kommun_lan_och_rike_utan_uppsamlingsdistrikt(self):
        ut = rb.summera({"13840101": {"riksdag": 100}, "13840102": {"riksdag": 50},
                         "138400": {"riksdag": 0}, "12800101": {"riksdag": 70}})
        self.assertEqual(ut["1384"], {"riksdag": 150, "valdistrikt": 2})
        self.assertEqual(ut["13"], {"riksdag": 150, "valdistrikt": 2})
        self.assertEqual(ut["00"], {"riksdag": 220, "valdistrikt": 3})

    def test_2026_med_tom_cell_som_noll_och_summeringsrader_bort(self):
        rader = [RUBRIK_2026, ["09800101", "10", "11", "", "12"], ["Summa", "1", "1", "1", "1"]]
        self.assertEqual(rb.rostberattigade_2026(rader)["0980"],
                         {"riksdag": 10, "kommun": 11, "region": 0, "minstEtt": 12,
                          "valdistrikt": 1})

    def test_2026_distrikt_tva_ganger_stoppar(self):
        rad = ["13840101", "1", "1", "1", "1"]
        with self.assertRaises(SystemExit):
            rb.rostberattigade_2026([RUBRIK_2026, rad, rad])

    def test_2022_upprepat_tal_per_parti_raknas_en_gang(self):
        rubrik = ["Valdistriktskod", "Parti", "Röstberättigade"]
        rader = [rubrik, ["13840101", "M", "1000"], ["13840101", "S", "1000"]]
        self.assertEqual(rb.rostberattigade_2022(rader)["1384"],
                         {"riksdag": 1000, "valdistrikt": 1})

    def test_2022_olika_tal_for_samma_distrikt_stoppar(self):
        rubrik = ["Valdistriktskod", "Parti", "Röstberättigade"]
        with self.assertRaises(SystemExit):
            rb.rostberattigade_2022([rubrik, ["13840101", "M", "1000"],
                                     ["13840101", "S", "999"]])


if __name__ == "__main__":
    unittest.main()
