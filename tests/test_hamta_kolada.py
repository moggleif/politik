"""hamta_kolada: Koladas svar blir serier per nyckeltal och område, sida
för sida, utan nollor för saknade värden, och ett tomt nyckeltal stoppar."""

import unittest
from unittest import mock

from stod import ladda

kolada = ladda("hamta_kolada")


def post(kpi, kommun, period, *varden):
    return {"kpi": kpi, "municipality": kommun, "period": period,
            "values": [{"gender": kon, "value": v} for kon, v in varden]}


class TestSerier(unittest.TestCase):
    def test_sidorna_foljs_och_saknade_varden_hoppas_over(self):
        svar = [
            {"values": [post("N1", "1384", 2020, ("T", 10.5), ("K", 11.0))],
             "next_url": "sida2"},
            {"values": [post("N1", "1384", 2021, ("T", None)),
                        post("N1", "0000", 2021, (None, 9.0))],
             "next_url": "sida3"},
            {"values": [], "next_url": "aldrig"},
        ]
        with mock.patch.object(kolada, "hamta_json", side_effect=svar) as hamta:
            ut = kolada.hamta_serier(["N1"], ["1384", "0000"])
        self.assertEqual(ut, {"N1": {"1384": {"2020": 10.5}, "0000": {"2021": 9.0}}})
        self.assertEqual(hamta.call_count, 3)

    def test_definitionerna_med_hopslagna_blanksteg(self):
        svar = {"values": [{"id": "N1", "title": "Titel", "auspice": "X",
                            "description": "En  lång\n definition"}]}
        with mock.patch.object(kolada, "hamta_json", return_value=svar):
            self.assertEqual(kolada.hamta_definitioner(["N1"]), {"N1": {
                "titel": "Titel", "definition": "En lång definition",
                "kalla": "X", "publicerad": None}})


class TestDel(unittest.TestCase):
    DEL = {"nyckeltal": [{"nyckel": "a", "kolada": "N1"}, {"nyckel": "b", "kolada": "N2"}],
           "fil": "test.json", "matt": "Mått", "kalla": "Källa"}

    def bygg(self, serier):
        with mock.patch.object(kolada, "hamta_definitioner",
                               return_value={"N1": {"titel": "T1", "definition": "D1"}}), \
             mock.patch.object(kolada, "hamta_serier", return_value=serier):
            return kolada.bygg_del("test", self.DEL)

    def test_serierna_sorteras_och_riket_far_vara_tomt(self):
        ut, fil = self.bygg({"N1": {"1384": {"2021": 2, "2020": 1}}, "N2": {"0000": {"2020": 3}}})
        self.assertEqual(fil.name, "test.json")
        a, b = ut["nyckeltal"]
        self.assertEqual(a["omraden"], {"1384": {"2020": 1, "2021": 2}, "0000": {}})
        self.assertEqual((a["koladaTitel"], b["definition"]), ("T1", None))
        self.assertEqual(ut["apiUrl"], kolada.API + "/data/kpi/N1,N2/municipality/1384,0000")

    def test_nyckeltal_utan_data_stoppar(self):
        with self.assertRaises(SystemExit):
            self.bygg({"N1": {"1384": {"2020": 1}}})


if __name__ == "__main__":
    unittest.main()
