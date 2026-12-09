"""Gymnasieplatserna: namntolkning, summering över skolor och årsmärkning."""

import unittest

from stod import ladda, PlatserStod

build_platser = ladda("build_platser")
platser_namn = ladda("platser_namn")


class TestPlatser(PlatserStod, unittest.TestCase):
    """build_platser: namntolkning, summering över skolor och årsmärkning."""

    def test_bindestreck_och_mellanrum_ger_samma_program(self):
        """Handlingarna skriver "Barn och" och "Barn- och" om vartannat."""
        for skrivning in ("Barn och fritidsprogrammet", "Barn- och fritidsprogrammet"):
            namn, inriktning, okant = platser_namn.dela_utbildning(skrivning)
            self.assertEqual(namn, "Barn- och fritidsprogrammet")
            self.assertEqual(inriktning, "")
            self.assertFalse(okant)

    def test_inriktning_delas_av_fran_programmet(self):
        namn, inriktning, okant = platser_namn.dela_utbildning(
            "Estetiska programmet- Bild- och formgivning")
        self.assertEqual(namn, "Estetiska programmet")
        self.assertEqual(inriktning, "Bild- och formgivning")
        self.assertFalse(okant)

    def test_skrivfel_och_tillagg_i_handlingen_normaliseras(self):
        for skrivning, vantat in (
            ("Hotel- och turismprogrammet", "Hotell- och turismprogrammet"),
            ("International Baccalaureate IB", "International Baccalaureate"),
            ("Naturvetenskapsprogrammet + inriktning estet",
             "Naturvetenskapsprogrammet"),
        ):
            namn, _, okant = platser_namn.dela_utbildning(skrivning)
            self.assertEqual(namn, vantat)
            self.assertFalse(okant)

    def test_utbildningar_utanfor_programmen_hamnar_utanfor(self):
        for skrivning in ("Individuellt alternativ", "Anpassade gymnasieskolan",
                          "Lärlingsprogrammet"):
            namn, _, _ = platser_namn.dela_utbildning(skrivning)
            self.assertEqual(platser_namn.typ_av(namn), "okant")

    def test_platserna_summeras_over_skolorna(self):
        """Ett program på båda skolorna blir en serie med summan.

        Det är avsteget från meritvärdessidan, som i stället håller isär
        skolorna. Platser är additiva; två antagningspoäng är det inte.
        """
        data, okanda = build_platser.bygg([self.argang(2026, [
            self.rad("Aranäsgymnasiet", "Teknikprogrammet", 40),
            self.rad("Elof Lindälvs gymnasium", "Teknikprogrammet", 24),
        ])])
        self.assertEqual(okanda, set())
        serie = [p for p in data["program"] if p["namn"] == "Teknikprogrammet"][0]
        self.assertEqual(serie["varden"]["2026"]["platser"], 64)
        self.assertEqual(serie["varden"]["2026"]["antalSkolor"], 2)
        self.assertEqual(serie["varden"]["2026"]["skola"], "Aranäs + Elof Lindälv")

    def test_inriktningar_summeras_till_programmet(self):
        data, _ = build_platser.bygg([self.argang(2026, [
            self.rad("Aranäsgymnasiet", "Estetiska programmet- Bild", 12),
            self.rad("Aranäsgymnasiet", "Estetiska programmet-Musik", 10),
        ])])
        serie = [p for p in data["program"] if p["namn"] == "Estetiska programmet"][0]
        self.assertEqual(serie["varden"]["2026"]["platser"], 22)
        self.assertEqual([i["namn"] for i in serie["inriktningar"]], ["Bild", "Musik"])

    def test_hemvisten_ar_skolan_som_har_programmet_senast(self):
        """Ett program som bytt hus behåller sin historik, på dagens skola."""
        data, _ = build_platser.bygg([
            self.argang(2025, [self.rad("Aranäsgymnasiet", "Teknikprogrammet", 40)]),
            self.argang(2026, [self.rad("Elof Lindälvs gymnasium",
                                        "Teknikprogrammet", 24)]),
        ])
        serie = [p for p in data["program"] if p["namn"] == "Teknikprogrammet"][0]
        self.assertEqual(serie["hem"], "Elof Lindälv")
        self.assertEqual(serie["skolor"], ["Aranäs", "Elof Lindälv"])
        self.assertEqual(sorted(serie["varden"]), ["2025", "2026"])

    def test_ett_saknat_ar_fylls_inte_i(self):
        """Nämner handlingen inte programmet blir året ett hål, inte en nolla."""
        data, _ = build_platser.bygg([
            self.argang(2025, [self.rad("Aranäsgymnasiet", "Teknikprogrammet", 40)]),
            self.argang(2026, [self.rad("Aranäsgymnasiet",
                                        "Naturvetenskapsprogrammet", 90)]),
        ])
        serie = [p for p in data["program"] if p["namn"] == "Teknikprogrammet"][0]
        self.assertEqual(sorted(serie["varden"]), ["2025"])

    def test_okant_program_flaggas(self):
        data, okanda = build_platser.bygg([self.argang(2026, [
            self.rad("Aranäsgymnasiet", "Rymdprogrammet", 10)])])
        self.assertEqual(okanda, {"Rymdprogrammet"})
        self.assertEqual(data["sammanfattning"][0]["platser"], 0)
