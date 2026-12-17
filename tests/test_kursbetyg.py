"""Kursbetygen i gymnasiet: rikets summering, inläsningen och serierna."""

import unittest

from stod import ladda

riket = ladda("kursbetyg_riket")
hamta = ladda("hamta_kursbetyg")
serier = ladda("kursbetyg_serier")
bygg_kursbetyg = ladda("bygg_kursbetyg")

KOL = {"kommun": 0, "kommunkod": 1, "huvudman": 2, "program": 3, "antal": 4}
KURS = {"Historia 1": 5}


def rad(kommun, huvudman, program, antal, historia):
    return [kommun, "0", huvudman, program, antal, historia]


class TestRiket(unittest.TestCase):
    """Riket vägs ihop ur kommunerna, med antalet avgångselever som vikt."""

    def test_vagd_andel_raknas_for_hand(self):
        # 10 elever med 50 % och 30 elever med 90 %: (5 + 27) / 40 = 80 %.
        ut = riket.vagd_andel([(10, 50.0), (30, 90.0)])
        self.assertEqual(ut, {"andel": 80.0, "elever": 40, "utanVarde": 0})

    def test_prickat_vags_inte_in_utan_raknas(self):
        ut = riket.vagd_andel([(10, 50.0), (None, None), (12, None)])
        self.assertEqual(ut, {"andel": 50.0, "elever": 10, "utanVarde": 2})

    def test_ingen_kommun_med_varde_ger_null(self):
        self.assertIsNone(riket.vagd_andel([(None, None)])["andel"])

    def test_bara_samtliga_raknas_sa_att_ingen_elev_raknas_tva_ganger(self):
        rader = [rad("A", "Samtliga", "Elprogrammet", "20", "50,0"),
                 rad("A", "Kommunal", "Elprogrammet", "20", "50,0"),
                 rad("B", "Samtliga", "Elprogrammet", "..", ".."),
                 rad("C", "Samtliga", "Elprogrammet", "60", "90,0")]
        ut = riket.riket(rader, KOL, KURS)
        self.assertEqual(len(ut), 1)
        self.assertEqual(ut[0]["kommuner"], 3)
        self.assertEqual(ut[0]["antal"], 80)
        self.assertEqual(ut[0]["kurser"]["Historia 1"],
                         {"andel": 80.0, "elever": 80, "utanVarde": 1})


class TestInlasning(unittest.TestCase):
    """En kommunrad läses med prickningen bevarad."""

    def test_prickar_sparas_som_de_star(self):
        r = hamta.kommunrad(rad("K", "Kommunal", "Fordon", "37", ".."), KOL, KURS)
        self.assertEqual(r["antal"], 37)
        self.assertIsNone(r["andelar"]["Historia 1"])
        self.assertEqual(r["prickar"], {"Historia 1": ".."})

    def test_dolt_antal_markeras(self):
        r = hamta.kommunrad(rad("K", "Kommunal", "Fordon", "..", "."), KOL, KURS)
        self.assertIsNone(r["antal"])
        self.assertEqual(r["antalPrickat"], "..")


def kommun(huvudman, program, antal, hi):
    return {"huvudman": huvudman, "program": program, "antal": antal,
            "antalPrickat": None, "andelar": {"Historia 1": hi}, "prickar": {}}


def riketpost(program, antal, hi):
    return {"program": program, "kommuner": 2, "antal": antal,
            "kurser": {"Historia 1": {"andel": hi, "elever": antal, "utanVarde": 0}}}


def arsfil(ar, rader, riket_):
    return {"ar": ar, "lasar": f"{ar - 1}/{ar % 100:02d}", "kommun": "Testköping",
            "rader": rader, "riket": riket_}


class TestSerier(unittest.TestCase):
    """Programmen under dagens namn, bara kommunala skolor, grupperna först."""

    def setUp(self):
        self.program = serier.programserier([
            arsfil(2020, [kommun("Kommunal", "Handels- och administrationsprogrammet", 40, 60.0),
                          kommun("Enskild", "Ekonomiprogrammet", 30, 99.0),
                          kommun("Kommunal", "Yrkesprogram", 200, 85.0)],
                   [riketpost("Handels- och administrationsprogrammet", 900, 88.0)]),
            arsfil(2021, [kommun("Kommunal", "Försäljnings- och serviceprogrammet", 50, 70.0),
                          kommun("Kommunal", "Yrkesprogram", 210, 80.0)],
                   [riketpost("Försäljnings- och serviceprogrammet", 800, 89.0)]),
        ])

    def test_namnbytet_ger_en_serie(self):
        self.assertEqual([p["namn"] for p in self.program],
                         ["Yrkesprogram", "Försäljnings- och serviceprogrammet"])
        fs = self.program[1]
        self.assertEqual(fs["varden"][2020]["andelar"]["hi1"], 60.0)
        self.assertEqual(fs["varden"][2021]["antal"], 50)
        self.assertEqual(fs["riket"][2020]["andelar"]["hi1"], 88.0)

    def test_enskilda_skolor_ingar_inte(self):
        self.assertNotIn("Ekonomiprogrammet", [p["namn"] for p in self.program])

    def test_nians_amne_tas_ur_amnesbetygen(self):
        amnesbetyg = {"amnen": [
            {"namn": "Historia", "varden": {"2017": {"andelAE": 95.0}, "2018": None}},
            {"namn": "Bild", "varden": {"2017": {"andelAE": 99.0}}}]}
        self.assertEqual(bygg_kursbetyg.nian(amnesbetyg),
                         {"Historia": {"2017": 95.0, "2018": None}})


if __name__ == "__main__":
    unittest.main()
