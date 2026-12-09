"""Vad de valda valdes till: valbesluten och närvarolistorna med påhittade
protokollrader, och personernas poster."""

import unittest

from stod import ladda

kallor = ladda("valdes_till_kallor")
bygget = ladda("bygg_valdes_till")


def beslut(rubrik, *poster):
    return {"rubrik": rubrik, "paragraf": "§ 1",
            "poster": [{"parti": p, "namn": n, "roll": r} for p, n, r in poster]}


class TestBeslut(unittest.TestCase):
    def test_nämnd_ger_bara_ordforandeposter_och_fp_blir_l(self):
        d = {"protokoll": {"organ": "KF", "datum": "2022-12-06"}, "beslut": [
            beslut("Val av ledamöter till nämnden för Teknik 2023-01-01–2026-12-31",
                   ("FP", "A", "ordförande"), ("M", "B", "ledamot")),
            beslut("Val av revisorer", ("S", "C", "ordförande"))]}
        rader = kallor.beslutsrader(d)
        self.assertEqual([(r["parti"], r["namn"], r["grupp"]) for r in rader],
                         [("L", "A", "nämnd")])
        self.assertEqual(rader[0]["kalla"]["protokoll"], "KF 2022-12-06")

    def test_ks_tar_ledamot_och_ersattare_men_inte_ovrigt(self):
        self.assertTrue(kallor.beslutsroll_tas_med("KS", "ersättare"))
        self.assertFalse(kallor.beslutsroll_tas_med("KS", "sekreterare"))
        self.assertFalse(kallor.beslutsroll_tas_med("nämnd", "ledamot"))


def utlasning(roll, titel=None, parti="M", namn="A"):
    return {"roll": roll, "titel": titel, "parti": parti, "namn": namn}


class TestNarvaro(unittest.TestCase):
    def test_roller_ur_narvarolistan(self):
        self.assertEqual(kallor.narvarons_roll(utlasning("ledamot"), "KS"), "ledamot")
        self.assertEqual(kallor.narvarons_roll(utlasning("ersättare"), "KS"), "ersättare")
        self.assertEqual(kallor.narvarons_roll(utlasning("ledamot", "ordförande"), "nämnd"),
                         "ordförande")
        self.assertIsNone(kallor.narvarons_roll(utlasning("ledamot"), "nämnd"))
        self.assertIsNone(kallor.narvarons_roll(utlasning("ersättare"), "nämnd"))

    def test_samma_person_slas_ihop_och_forsta_motet_markeras(self):
        d = {"poster": [
            {"period": "P", "organ": "Kommunstyrelsen", "slug": "ks", "datum": "2019-01-10",
             "flera_moten": [{"datum": "2019-01-10", "utlasning": [utlasning("ledamot")]},
                             {"datum": "2019-02-10", "utlasning": [utlasning("ledamot")]}]},
            {"period": "Q", "organ": "Kommunstyrelsen", "slug": "ks", "datum": "2015-01-10",
             "utlasning": [utlasning("ledamot", namn="B")]}]}
        [rad] = kallor.narvarorader(d, "P")
        self.assertEqual(rad["kalla"]["moten"], ["ks 2019-01-10", "ks 2019-02-10"])
        self.assertTrue(rad["kalla"]["fran_forsta_motet"])

    def test_organ_som_inte_ska_med(self):
        self.assertIsNone(kallor.organgrupp("Revisionen"))
        self.assertIsNone(kallor.organgrupp("Valberedningen"))
        self.assertEqual(kallor.organgrupp("KSAU"), kallor.KSAU)
        self.assertEqual(kallor.organgrupp("nämnden för Kultur"), ("nämnd", "Nämnden för Kultur"))


class TestPersoner(unittest.TestCase):
    def test_person_utan_listplats_hamnar_i_luckorna(self):
        idx = {("M", "anna"): {"id": "m1", "kortnamn": "M",
                               "kandidaturer": [{"val": 2022, "plats": 3, "vald": True}]}}
        uppdrag = [{"parti": "M", "namn": "Anna", "organ": "KS", "roll": "ledamot", "kalla": {}},
                   {"parti": "M", "namn": "Anna", "organ": "KS", "roll": "ledamot", "kalla": {}},
                   {"parti": "S", "namn": "Bo", "organ": "KS", "roll": "ledamot", "kalla": {}}]
        lista = bygget.personer_med_uppdrag(uppdrag, {k: v for k, v in idx.items()}, 2022)
        self.assertEqual([(p["namn"], p["listplats"], len(p["uppdrag"])) for p in lista],
                         [("Anna", 3, 1), ("Bo", None, 1)])
        self.assertEqual(bygget.luckor(lista)["utan_listplats"], ["Bo"])

    def test_aldre_kortnamn_ger_samma_person(self):
        d = {"kortnamn": "L", "aldre_kortnamn": ["FP"],
             "personer": [{"id": "l1", "namnvarianter": ["Anna"]}]}
        nycklar = dict(bygget.personnycklar(d))
        self.assertEqual(set(nycklar), {("L", "anna"), ("FP", "anna")})


if __name__ == "__main__":
    unittest.main()
