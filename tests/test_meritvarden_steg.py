"""Meritvärdesbyggets steg ett i taget, med påhittade rader."""

import unittest

from stod import ladda

build_meritvarden = ladda("build_meritvarden")
meritvarden_ar = ladda("meritvarden_ar")
meritvarden_program = ladda("meritvarden_program")

ELSA = "Elof Lindälvs gymnasium"
AGGA = "Aranäsgymnasiet"
NATUR = "Naturvetenskapsprogrammet"


def rad(skola, utbildning, medel, **extra):
    """En rad som i data/antagning/antagning_*.json."""
    ut = {"skola": skola, "utbildning": utbildning, "medelmeritvarde": medel,
          "antagningspoang": None, "antagningspoangKod": None,
          "utanLedigaPlatser": None}
    ut.update(extra)
    return ut


def argang(ar, *rader):
    return {"ar": ar, "utbildningar": list(rader)}


def utbildning(skola, varden, program=NATUR):
    """En färdig utbildningsrad, så som forandring() lämnar den."""
    return {"skola": skola, "program": program, "inriktning": "",
            "inriktningNu": "", "typ": "hogskoleforberedande",
            "varden": {ar: {"medel": m} for ar, m in varden.items()}}


class TestSamlaSerier(unittest.TestCase):

    def test_samma_utbildning_olika_ar_blir_en_serie(self):
        serier, okanda = build_meritvarden.samla_serier([
            argang(2020, rad(ELSA, NATUR + " NA", 250.0)),
            argang(2021, rad(ELSA, NATUR, 260.0)),
        ])
        self.assertEqual(okanda, set())
        self.assertEqual(len(serier), 1)
        serie = next(iter(serier.values()))
        self.assertEqual(sorted(serie["varden"]), ["2020", "2021"])
        self.assertEqual(serie["varden"]["2021"]["medel"], 260.0)

    def test_okant_program_rapporteras(self):
        _, okanda = build_meritvarden.samla_serier(
            [argang(2020, rad(ELSA, "Påhittade programmet", 200.0))])
        self.assertEqual(okanda, {"Påhittade programmet"})


class TestForandring(unittest.TestCase):

    def test_forandring_mellan_forsta_och_sista_aret(self):
        serier, _ = build_meritvarden.samla_serier([
            argang(2020, rad(ELSA, NATUR, 250.0)),
            argang(2022, rad(ELSA, NATUR, 262.5)),
        ])
        [u] = meritvarden_ar.forandring(serier)
        self.assertEqual((u["forstaAr"], u["sistaAr"]), (2020, 2022))
        self.assertEqual(u["forandring"], 12.5)
        self.assertEqual(u["skolaKort"], "Elof Lindälv")

    def test_ett_enda_ar_har_ingen_forandring(self):
        serier, _ = build_meritvarden.samla_serier(
            [argang(2020, rad(ELSA, NATUR, 250.0))])
        [u] = meritvarden_ar.forandring(serier)
        self.assertIsNone(u["forandring"])


class TestFlyttregeln(unittest.TestCase):
    """normalisera_program: utan samtidighet mot dubblett."""

    def test_utan_samtidighet_blir_en_serie_hos_dagens_skola(self):
        [serie] = meritvarden_program.normalisera_program([
            utbildning(AGGA, {"2020": 240.0, "2021": 250.0}),
            utbildning(ELSA, {"2022": 260.0}),
        ])
        self.assertEqual(serie["etikett"], NATUR)
        self.assertEqual(serie["hem"], "Elof Lindälv")
        self.assertEqual(serie["skolor"], ["Aranäs", "Elof Lindälv"])
        self.assertEqual(sorted(serie["varden"]), ["2020", "2021", "2022"])

    def test_dubblett_haller_skolorna_isar(self):
        program = meritvarden_program.normalisera_program([
            utbildning(AGGA, {"2020": 240.0, "2021": 250.0}),
            utbildning(ELSA, {"2021": 270.0}),
        ])
        self.assertEqual([p["etikett"] for p in program],
                         [NATUR + " (Aranäs)", NATUR + " (Elof Lindälv)"])
        self.assertEqual([p["varden"]["2021"]["medel"] for p in program],
                         [250.0, 270.0])

    def test_inriktningar_samma_ar_vags_ihop_ovagt(self):
        [serie] = meritvarden_program.normalisera_program([
            utbildning(ELSA, {"2020": 240.0}),
            dict(utbildning(ELSA, {"2020": 250.0}), inriktning="Matte",
                 inriktningNu="Matte"),
        ])
        self.assertEqual(serie["varden"]["2020"]["medel"], 245.0)
        self.assertEqual(serie["varden"]["2020"]["antal"], 2)
        self.assertEqual(len(serie["inriktningar"]), 2)

    def test_introduktionsprogram_far_ingen_serie(self):
        intro = dict(utbildning(ELSA, {"2020": 100.0}, "Introduktionsprogram"),
                     typ="introduktion")
        self.assertEqual(meritvarden_program.normalisera_program([intro]), [])


class TestSammanfattningPerAr(unittest.TestCase):

    def poster(self, *rader):
        return [{"varden": {"2020": r}, "typ": "yrkesprogram"} for r in rader]

    def test_fotnot_raknar_kod_1_som_alla_antagna(self):
        [ar] = meritvarden_ar.sammanfattning_per_ar(self.poster(
            {"medel": 200.0, "poang": None, "kod": "1", "utanPlatser": None},
            {"medel": 220.0, "poang": 180.0, "kod": None, "utanPlatser": None},
        ), [2020])
        self.assertEqual((ar["markor"], ar["allaAntagna"], ar["medGrans"]),
                         ("fotnot", 1, 1))
        self.assertEqual(ar["medel"], 210.0)

    def test_fetstil_raknar_utan_platser_som_grans(self):
        [ar] = meritvarden_ar.sammanfattning_per_ar(self.poster(
            {"medel": 200.0, "poang": 150.0, "kod": None, "utanPlatser": False},
            {"medel": 220.0, "poang": 180.0, "kod": None, "utanPlatser": True},
        ), [2020])
        self.assertEqual((ar["markor"], ar["allaAntagna"], ar["medGrans"]),
                         ("fetstil", 1, 1))

    def test_ar_utan_medelvarden_hoppas_over(self):
        self.assertEqual(meritvarden_ar.sammanfattning_per_ar(self.poster(
            {"medel": None, "poang": None, "kod": None, "utanPlatser": None},
        ), [2020]), [])


class TestUtdata(unittest.TestCase):

    def test_kallorna_sorteras_pa_ar(self):
        falt = {"rapportTitel": "R", "kalla": "K", "kallaUrl": "u",
                "arkivUrl": "a", "lokalPdf": "p", "hamtad": "h"}
        ut = meritvarden_ar.utdata(
            {"ar": [2020, 2021], "program": [], "utbildningar": [],
             "sammanfattning": [], "perTyp": []},
            [dict(falt, ar=2021, utbildningar=[]), dict(falt, ar=2020)])
        self.assertEqual([k["ar"] for k in ut["kallor"]], [2020, 2021])
        self.assertNotIn("utbildningar", ut["kallor"][0])
        self.assertEqual(ut["serie"], "Meritvärden vid antagningen till gymnasiet")


if __name__ == "__main__":
    unittest.main()
