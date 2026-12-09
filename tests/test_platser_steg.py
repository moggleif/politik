"""Platsbyggets steg ett i taget: serier, årsvärden, summor och nybörjare."""

import unittest

from stod import ladda, PlatserStod

serier = ladda("platser_serier")
utdata = ladda("platser_utdata")
elevtal = ladda("platser_elevtal")

ARANAS, ELOF = "Aranäsgymnasiet", "Elof Lindälvs gymnasium"


class TestSamlaSerier(PlatserStod, unittest.TestCase):
    def test_skolor_och_inriktningar_summeras_per_ar(self):
        s, okanda = serier.samla_serier([self.argang(2026, [
            self.rad(ELOF, "Estetiska programmet-Musik", 30, elever=2),
            self.rad(ARANAS, "Estetiska programmet-Bild", 20, elever=3),
            self.rad(ARANAS, "Okänd utbildning", 5)])])
        post = s["Estetiska programmet"]["varden"]["2026"]
        self.assertEqual((post["platser"], post["elever"], post["varavIMV"]),
                         (50, 5, None))
        self.assertEqual(post["skolor"], {ARANAS, ELOF})
        self.assertEqual(s["Estetiska programmet"]["inriktningar"],
                         {"Musik": {"2026": 30}, "Bild": {"2026": 20}})
        self.assertEqual(okanda, {"Okänd utbildning"})


class TestArsvarde(unittest.TestCase):
    POST = {"platser": 40, "varavIMV": 4, "elever": None,
            "skolor": {ELOF, ARANAS}}

    def test_skillnaden_ar_borjade_minus_platser(self):
        v = serier.arsvarde(self.POST, 35)
        self.assertEqual((v["borjade"], v["skillnad"], v["antalSkolor"]), (35, -5, 2))

    def test_skolorna_skrivs_i_skolordningen(self):
        v = serier.arsvarde(self.POST, None)
        self.assertEqual(v["skola"], serier.skolnamn([ARANAS, ELOF]))
        self.assertTrue(v["skola"].startswith(serier.KORT[ARANAS]))

    def test_utan_elevtal_ar_skillnaden_null(self):
        self.assertIsNone(serier.arsvarde(self.POST, None)["skillnad"])


class TestProgramserie(unittest.TestCase):
    def test_hemvisten_ar_senaste_arets_skolor(self):
        serie = {"namn": "Teknikprogrammet", "typ": "hogskoleforberedande",
                 "inriktningar": {}, "varden": {
                     "2025": {"platser": 10, "varavIMV": None, "elever": None,
                              "skolor": {ARANAS}},
                     "2026": {"platser": 14, "varavIMV": None, "elever": None,
                              "skolor": {ELOF}}}}
        p = serier.programserie(serie, {"2020": 3, "2025": 9})
        self.assertEqual(p["hem"], serier.KORT[ELOF])
        self.assertEqual(p["borjade"], {"2020": 3, "2025": 9})
        self.assertEqual(p["varden"]["2026"]["borjade"], None)
        self.assertEqual((p["forsta"], p["sista"], p["forandring"]), (10, 14, 4))


def program(namn, typ, platser, borjade):
    return {"namn": namn, "typ": typ, "varden": {"2026": {
        "platser": platser, "borjade": borjade,
        "skillnad": None if borjade is None else borjade - platser}}}


class TestArssumma(unittest.TestCase):
    PROGRAM = [program("A", "yrkesprogram", 30, 28),
               program("B", "yrkesprogram", 20, None),
               program("C", "okant", 7, None)]

    def test_ovriga_utbildningar_summeras_for_sig(self):
        s = utdata.arssumma(self.PROGRAM, 2026, {"2026": {"nationella": 99}})
        self.assertEqual((s["platser"], s["platserOvrigt"], s["antalProgram"],
                          s["borjade"]), (50, 7, 2, 99))

    def test_jamforelsen_tar_bara_program_med_bada_talen(self):
        s = utdata.arssumma(self.PROGRAM, 2026, {})
        self.assertEqual(s["jamforelse"], {"antalProgram": 1, "platser": 30,
                                           "borjade": 28, "skillnad": -2})

    def test_utan_ovriga_och_elevtal_blir_falten_null(self):
        s = utdata.arssumma(self.PROGRAM[1:2], 2026, {})
        self.assertIsNone(s["platserOvrigt"])
        self.assertIsNone(s["jamforelse"])


class TestNyborjare(unittest.TestCase):
    def test_utan_elevar_blir_blocket_null(self):
        self.assertIsNone(utdata.nyborjare([], {}, []))

    def test_sammanfattningen_far_arets_summor(self):
        block = utdata.nyborjare([2024], {"2024": {"nationella": 5}}, [])
        self.assertEqual(block["sammanfattning"], [{"ar": 2024, "nationella": 5}])


class TestElevrader(unittest.TestCase):
    def test_summarad_hamnar_under_falt_per_huvudman(self):
        summor = {}
        for huvudman, tal in (("Kommunal", 3), ("Samtliga", 9), ("Enskild", 6)):
            elevtal.las_summarad({"program": "Yrkesprogram", "huvudman": huvudman,
                                  "arskurs1": tal}, summor)
        self.assertEqual(summor, {"yrkesprogram": 3, "yrkesprogramAllaHuvudman": 9})

    def test_programrad_fran_annan_huvudman_hoppas_over(self):
        per_program = {}
        elevtal.las_programrad({"program": "Teknikprogrammet", "huvudman": "Enskild",
                                "arskurs1": 4}, "2025", per_program)
        self.assertEqual(per_program, {})


if __name__ == "__main__":
    unittest.main()
