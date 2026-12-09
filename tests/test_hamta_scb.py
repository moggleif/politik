"""hamta_scb: SCB:s svar summeras per år och ålder, de senaste åren
fylls på ur det nya API:t, och åldrarna stäms av mot grupperna."""

import contextlib
import io
import unittest
import urllib.error
from unittest import mock

from stod import ladda

scb = ladda("hamta_scb")


def svar(*rader):
    return {"data": [{"key": nyckel, "values": [str(v)]} for nyckel, v in rader]}


def tyst(funktion, *argument):
    utskrift = io.StringIO()
    with contextlib.redirect_stdout(utskrift):
        ut = funktion(*argument)
    return ut, utskrift.getvalue()


class TestFragan(unittest.TestCase):
    def test_aldersgrupperna_ur_gymnasiealdern(self):
        grupper = scb.aldersgrupper((16, 18))
        self.assertEqual(grupper["16-18"], ["16", "17", "18"])
        self.assertEqual(grupper["0-15"], [str(a) for a in range(16)])

    def test_aldern_tas_med_bara_nar_den_efterfragas(self):
        self.assertEqual([q["code"] for q in scb.fraga("1384")["query"]], ["Region", "ContentsCode"])
        self.assertEqual([q["code"] for q in scb.fraga("1384", ["16"])["query"]],
                         ["Region", "Alder", "ContentsCode"])


class TestSvaren(unittest.TestCase):
    def test_serien_summeras_over_aldrarna_och_borjar_ar_2000(self):
        data = svar((["1384", "16", "1999"], 5), (["1384", "16", "2000"], 10),
                    (["1384", "17", "2000"], 12))
        with mock.patch.object(scb, "posta", return_value=data):
            self.assertEqual(scb.hamta_serie("1384", ["16", "17"]), {"2000": 22})

    def test_per_alder_summeras_inte(self):
        data = svar((["1384", "16", "2000"], 10), (["1384", "17", "2000"], 12))
        with mock.patch.object(scb, "posta", return_value=data):
            self.assertEqual(scb.hamta_per_alder("1384", ["16", "17"]), {"2000": {"16": 10, "17": 12}})

    def test_senare_ar_summerar_svarets_varden(self):
        with mock.patch.object(scb, "posta", return_value={"value": [3, "4"]}) as posta:
            self.assertEqual(scb.hamta_senare_ar("1383", "2025", "TAB1", ["16"]), 7)
        urval = {s["variableCode"]: s["valueCodes"] for s in posta.call_args[0][1]["selection"]}
        self.assertEqual((urval["Region"], urval["Alder"], urval["Tid"]), (["1383"], ["16"], ["2025"]))


class TestKomplettering(unittest.TestCase):
    def test_senaste_aret_laggs_till_och_sorteras(self):
        with mock.patch.object(scb, "hamta_senare_ar", return_value=99):
            ut, _ = tyst(scb.komplettera, "1384", {"2024": 1, "2000": 2})
        self.assertEqual(list(ut.items()), [("2000", 2), ("2024", 1), ("2025", 99)])

    def test_ett_saknat_ar_stoppar_inte_hamtningen(self):
        with mock.patch.object(scb, "hamta_senare_ar", side_effect=urllib.error.URLError("nere")):
            ut, utskrift = tyst(scb.komplettera, "1384", {"2024": 1})
        self.assertEqual(ut, {"2024": 1})
        self.assertIn("Varning", utskrift)

    def test_per_alder_sorteras_numeriskt(self):
        with mock.patch.object(scb, "hamta_senare_ar", side_effect=[5, urllib.error.URLError("x"), 7]):
            ut, utskrift = tyst(scb.komplettera_per_alder, "1384", {"2024": {"10": 1, "9": 2}},
                                ["9", "10", "11"])
        self.assertEqual(list(ut["2024"]), ["9", "10"])
        self.assertEqual(ut["2025"], {"9": 5, "11": 7})
        self.assertIn("ålder 10", utskrift)


class TestKontroll(unittest.TestCase):
    def test_aldrarna_som_inte_summerar_till_gruppen_varnas(self):
        per_alder = {"2020": {"16": 10, "17": 12}, "2021": {"16": 11, "17": 12}}
        grupper = {"16-17": {"2020": 22, "2021": 20}}
        _, utskrift = tyst(scb.kontrollera, per_alder, grupper, {"16-17": ["16", "17"]})
        self.assertNotIn("2020", utskrift)
        self.assertIn("2021 ålder 16-17 summerar till 23", utskrift)


if __name__ == "__main__":
    unittest.main()
