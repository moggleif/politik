"""Meritvärdena vid antagningen och slutbetygen."""

import unittest

from stod import ladda

build_meritvarden = ladda("build_meritvarden")
meritvarden_ar = ladda("meritvarden_ar")
slutbetyg_serie = ladda("slutbetyg_serie")


class TestMeritvarden(unittest.TestCase):
    """build_meritvarden: namntolkning och medelvärden."""

    def test_dela_utbildning_program_kod_inriktning(self):
        program, inriktning, aretsnamn = build_meritvarden.dela_utbildning(
            "Naturvetenskapsprogrammet NA - Naturvetenskap")
        self.assertEqual(program, "Naturvetenskapsprogrammet")
        self.assertEqual(inriktning, "Naturvetenskap")
        self.assertIsNone(aretsnamn)

    def test_dela_utbildning_utan_inriktning(self):
        program, inriktning, aretsnamn = build_meritvarden.dela_utbildning(
            "Teknikprogrammet TE")
        self.assertEqual(program, "Teknikprogrammet")
        self.assertEqual(inriktning, "")
        self.assertIsNone(aretsnamn)

    def test_dela_utbildning_namnbyte_ger_aretsnamn(self):
        """Handels ska föras till dagens namn men minnas rapportens."""
        program, _, aretsnamn = build_meritvarden.dela_utbildning(
            "Handels- och administrationsprogrammet HA - Handel och service")
        self.assertEqual(program, "Försäljnings- och serviceprogrammet")
        self.assertEqual(aretsnamn, "Handels- och administrationsprogrammet")

    def test_inriktning_som_upprepar_programnamnet_stryks(self):
        program, inriktning, _ = build_meritvarden.dela_utbildning(
            "Vård- och omsorgsprogrammet VO - Vård- och omsorgsprogrammet")
        self.assertEqual(program, "Vård- och omsorgsprogrammet")
        self.assertEqual(inriktning, "")

    def test_inriktningsnyckel_ar_ordningsokanslig(self):
        a = build_meritvarden.inriktningsnyckel(
            "Särskild variant inom det estetiska området, Bild")
        b = build_meritvarden.inriktningsnyckel(
            "Bild, Särskild variant inom det estetiska området")
        self.assertEqual(a, b)

    def test_inriktningsnyckel_skiljer_anstalld_larling_fran_larling(self):
        """Två utbildningsformer, inte två stavningar.

        GR:s rapporter använder båda orden samtidigt: Vård- och omsorg står
        som "Anställd lärling" 2025 och 2026, medan de industritekniska
        lärlingsutbildningarna bytte till "Lärling" samma år.
        """
        self.assertNotEqual(build_meritvarden.inriktningsnyckel("Anställd lärling"),
                            build_meritvarden.inriktningsnyckel("Lärling"))

    def test_typ_av(self):
        self.assertEqual(build_meritvarden.typ_av("Naturvetenskapsprogrammet"),
                         "hogskoleforberedande")
        self.assertEqual(build_meritvarden.typ_av("Vård- och omsorgsprogrammet"),
                         "yrkesprogram")
        self.assertEqual(
            build_meritvarden.typ_av("Introduktionsprogram, yrkesintroduktion"),
            "introduktion")
        self.assertEqual(build_meritvarden.typ_av("Påhittade programmet"),
                         "okant")

    def test_medel_ar_ovagt_och_avrundat(self):
        self.assertEqual(meritvarden_ar.medel([200.0, 250.5]), 225.25)
        self.assertIsNone(meritvarden_ar.medel([]))


class TestSlutbetyg(unittest.TestCase):
    """slutbetyg_serie: elevvägd sammanslagning och seriebygget."""

    def rad(self, antal, poang, examen=None):
        r = {"antal": antal, "betygspoang": poang, "betygspoangExamen": None,
             "andelExamen": examen, "andelGrundlBehorighet": None}
        return r

    def test_vag_ihop_vager_med_antal_elever(self):
        # 10 elever à 10,0 och 30 elever à 14,0 -> (100+420)/40 = 13,0
        ut = slutbetyg_serie.vag_ihop([self.rad(10, 10.0), self.rad(30, 14.0)])
        self.assertEqual(ut["antal"], 40)
        self.assertEqual(ut["betygspoang"], 13.0)
        self.assertEqual(ut["betygspoangVikt"], 40)

    def test_vag_ihop_vager_varje_matt_for_sig(self):
        """En rad med dold examensandel får inte vikt i det måttet."""
        ut = slutbetyg_serie.vag_ihop([
            self.rad(10, 10.0, examen=80.0),
            self.rad(30, 14.0, examen=None),
        ])
        self.assertEqual(ut["betygspoang"], 13.0)     # båda raderna
        self.assertEqual(ut["andelExamen"], 80.0)     # bara första raden
        self.assertEqual(ut["andelExamenVikt"], 10)
        self.assertEqual(ut["dolda"], 0)

    def test_vag_ihop_helt_dolda_rader(self):
        ut = slutbetyg_serie.vag_ihop([self.rad(None, None)])
        self.assertIsNone(ut["antal"])
        self.assertIsNone(ut["betygspoang"])
        self.assertEqual(ut["dolda"], 1)

    def test_gor_serie_odelad_lagger_skolornas_ar_efter_varandra(self):
        """Ett program som flyttat tar de gamla åren med sig i en serie."""
        v1 = {"antal": 50, "betygspoang": 13.0, "betygspoangExamen": None,
              "andelExamen": None, "andelGrundlBehorighet": None}
        v2 = dict(v1, betygspoang=14.0)
        serie = slutbetyg_serie.gor_serie(
            "Testprogrammet",
            {"Aranäsgymnasiet": {"2014": v1},
             "Elof Lindälvs gymnasium": {"2015": v2}},
            {"Aranäsgymnasiet": ["2014"],
             "Elof Lindälvs gymnasium": ["2015"]},
            delad=False)
        self.assertEqual(serie["namn"], "Testprogrammet")
        self.assertEqual(serie["skola"], "Elof Lindälvs gymnasium")
        self.assertEqual(serie["forstaAr"], 2014)
        self.assertEqual(serie["sistaAr"], 2015)
        self.assertEqual(serie["forandring"], 1.0)
        self.assertEqual(serie["varden"]["2014"]["skola"], "Aranäsgymnasiet")

    def test_gor_serie_delad_far_skolan_i_namnet(self):
        v = {"antal": 50, "betygspoang": 13.0, "betygspoangExamen": None,
             "andelExamen": None, "andelGrundlBehorighet": None}
        serie = slutbetyg_serie.gor_serie(
            "Testprogrammet", {"Aranäsgymnasiet": {"2014": v}},
            {"Aranäsgymnasiet": ["2014"]}, delad=True)
        self.assertIn("–", serie["namn"])
        self.assertTrue(serie["delad"])

    def test_tom_skola_skuggar_inte_redovisat_ar(self):
        """Skolan som redovisar året vinner över en tom rad för samma år."""
        tom = {"antal": None, "betygspoang": None, "betygspoangExamen": None,
               "andelExamen": None, "andelGrundlBehorighet": None}
        full = dict(tom, antal=50, betygspoang=13.0)
        serie = slutbetyg_serie.gor_serie(
            "Testprogrammet",
            {"Aranäsgymnasiet": {"2014": full},
             "Elof Lindälvs gymnasium": {"2014": tom}},
            {"Aranäsgymnasiet": ["2014"]},
            delad=False)
        self.assertEqual(serie["varden"]["2014"]["skola"], "Aranäsgymnasiet")
        self.assertEqual(serie["varden"]["2014"]["betygspoang"], 13.0)
