"""Gymnasieplatserna: nybörjarna bredvid platserna, och jämförelsen."""

import unittest

from stod import ladda, PlatserStod

build_platser = ladda("build_platser")


class TestPlatserNyborjare(PlatserStod, unittest.TestCase):
    """build_platser: nybörjarna bredvid platserna, och jämförelsen."""

    def elevargang(self, ar, rader):
        """En årgång ur Skolverkets rapport, i det format bygget läser."""
        return {
            "kommun": "Kungsbacka", "kommunkod": "1384",
            "niva": "Skolkommun", "rapportTitel": "Antal elever, per program",
            "kalla": "Skolverket", "kallaUrl": "https://exempel",
            "statistikUrl": "https://exempel", "matpunkt": "15 oktober",
            "koder": {}, "hamtad": "2026-09-17", "ar": ar,
            "lasar": f"{ar}/{str(ar + 1)[-2:]}",
            "rader": [{"huvudman": h, "program": pr, "antal": a1 + 0,
                       "arskurs1": a1, "arskurs2": 0, "arskurs3": 0,
                       "andelKvinnor": None, "andelUtlBakgrund": None,
                       "andelHogutbForaldrar": None}
                      for h, pr, a1 in rader],
        }

    def test_borjade_laggs_bredvid_platserna_samma_ar(self):
        """Läsåret 2026/27 är 2026 i båda källorna och ska mötas där."""
        data, _ = build_platser.bygg(
            [self.argang(2026, [self.rad("Aranäsgymnasiet",
                                         "Teknikprogrammet", 96)])],
            [self.elevargang(2026, [("Kommunal", "Teknikprogrammet", 64)])])
        serie = [p for p in data["program"] if p["namn"] == "Teknikprogrammet"][0]
        self.assertEqual(serie["varden"]["2026"]["platser"], 96)
        self.assertEqual(serie["varden"]["2026"]["borjade"], 64)
        self.assertEqual(serie["borjade"], {"2026": 64})

    def test_bara_kommunala_skolor_raknas_som_borjade(self):
        """Utbudsbeslutet gäller kommunens skolor – de fristående står utanför."""
        data, _ = build_platser.bygg(
            [self.argang(2026, [self.rad("Aranäsgymnasiet",
                                         "Teknikprogrammet", 96)])],
            [self.elevargang(2026, [("Kommunal", "Teknikprogrammet", 64),
                                    ("Enskild", "Teknikprogrammet", 25),
                                    ("Samtliga", "Teknikprogrammet", 89)])])
        serie = [p for p in data["program"] if p["namn"] == "Teknikprogrammet"][0]
        self.assertEqual(serie["varden"]["2026"]["borjade"], 64)

    def test_ar_utan_elevstatistik_blir_null_inte_noll(self):
        """Läsåret publiceras våren efter. Tomt är inte detsamma som ingen."""
        data, _ = build_platser.bygg(
            [self.argang(2026, [self.rad("Aranäsgymnasiet",
                                         "Teknikprogrammet", 96)]),
             self.argang(2027, [self.rad("Aranäsgymnasiet",
                                         "Teknikprogrammet", 96)])],
            [self.elevargang(2026, [("Kommunal", "Teknikprogrammet", 64)])])
        serie = [p for p in data["program"] if p["namn"] == "Teknikprogrammet"][0]
        self.assertEqual(serie["varden"]["2026"]["borjade"], 64)
        self.assertIsNone(serie["varden"]["2027"]["borjade"])
        self.assertIsNone(data["sammanfattning"][1]["borjade"])

    def test_skillnaden_ar_borjade_minus_platser(self):
        """Fler elever än platser ger plus, färre ger minus.

        Teckenvalet är hela poängen med måttet: stapeln ska peka åt det
        håll utfallet hamnade i förhållande till beslutet.
        """
        data, _ = build_platser.bygg(
            [self.argang(2026, [self.rad("Aranäsgymnasiet",
                                         "Teknikprogrammet", 96),
                                self.rad("Aranäsgymnasiet",
                                         "Ekonomiprogrammet", 160)])],
            [self.elevargang(2026, [("Kommunal", "Teknikprogrammet", 64),
                                    ("Kommunal", "Ekonomiprogrammet", 171)])])
        varden = {p["namn"]: p["varden"]["2026"] for p in data["program"]}
        self.assertEqual(varden["Teknikprogrammet"]["skillnad"], -32)
        self.assertEqual(varden["Ekonomiprogrammet"]["skillnad"], 11)

    def test_skillnaden_blir_null_utan_elevtal_inte_noll(self):
        """Noll skulle betyda att beslutet träffade precis."""
        data, _ = build_platser.bygg(
            [self.argang(2026, [self.rad("Aranäsgymnasiet",
                                         "Teknikprogrammet", 96)]),
             self.argang(2027, [self.rad("Aranäsgymnasiet",
                                         "Teknikprogrammet", 96)])],
            [self.elevargang(2026, [("Kommunal", "Teknikprogrammet", 96)])])
        serie = [p for p in data["program"] if p["namn"] == "Teknikprogrammet"][0]
        self.assertEqual(serie["varden"]["2026"]["skillnad"], 0)
        self.assertIsNone(serie["varden"]["2027"]["skillnad"])
        self.assertIsNone(data["sammanfattning"][1]["jamforelse"])

    def test_jamforelsen_raknar_samma_program_pa_bada_sidorna(self):
        """Ett program utan elevtal får inte heller sina platser räknade.

        Annars vore differensen delvis ett mått på vilka rader som fanns:
        160 platser utan elevtal skulle dras av som om ingen börjat där.
        """
        data, _ = build_platser.bygg(
            [self.argang(2026, [self.rad("Aranäsgymnasiet",
                                         "Teknikprogrammet", 96),
                                self.rad("Aranäsgymnasiet",
                                         "Ekonomiprogrammet", 160)])],
            [self.elevargang(2026, [("Kommunal", "Teknikprogrammet", 64)])])
        s = data["sammanfattning"][0]
        self.assertEqual(s["platser"], 256)
        self.assertEqual(s["antalProgram"], 2)
        self.assertEqual(s["jamforelse"], {"antalProgram": 1, "platser": 96,
                                           "borjade": 64, "skillnad": -32})

    def test_jamforelsens_skillnad_ar_summornas_skillnad(self):
        """Summan av programmens skillnader = summornas skillnad."""
        data, _ = build_platser.bygg(
            [self.argang(2026, [self.rad("Aranäsgymnasiet",
                                         "Teknikprogrammet", 96),
                                self.rad("Elof Lindälvs gymnasium",
                                         "Vård- och omsorgsprogrammet", 26)])],
            [self.elevargang(2026, [("Kommunal", "Teknikprogrammet", 64),
                                    ("Kommunal",
                                     "Vård- och omsorgsprogrammet", 29)])])
        j = data["sammanfattning"][0]["jamforelse"]
        self.assertEqual(j, {"antalProgram": 2, "platser": 122,
                             "borjade": 93, "skillnad": -29})
        self.assertEqual(j["skillnad"], j["borjade"] - j["platser"])

    def test_nyborjarserien_far_leva_langre_an_platsserien(self):
        """Eleverna finns från 2011, platserna från 2024.

        De äldre elevåren ska följa med utan att tvinga in tomma år i
        platsserien – annars vore platsdiagrammet mest luft.
        """
        data, _ = build_platser.bygg(
            [self.argang(2026, [self.rad("Aranäsgymnasiet",
                                         "Teknikprogrammet", 96)])],
            [self.elevargang(2011, [("Kommunal", "Teknikprogrammet", 70)]),
             self.elevargang(2026, [("Kommunal", "Teknikprogrammet", 64)])])
        self.assertEqual(data["ar"], [2026])
        self.assertEqual(data["borjade"]["ar"], [2011, 2026])
        serie = [p for p in data["program"] if p["namn"] == "Teknikprogrammet"][0]
        self.assertEqual(serie["borjade"], {"2011": 70, "2026": 64})
        self.assertEqual(sorted(serie["varden"]), ["2026"])

    def test_gammalt_programnamn_paras_med_dagens_serie(self):
        """Handels- och administration blev Försäljning och service 2021."""
        data, _ = build_platser.bygg(
            [self.argang(2026, [self.rad("Aranäsgymnasiet",
                                         "Försäljnings- och serviceprogrammet", 52)])],
            [self.elevargang(2011, [("Kommunal",
                                     "Handels- och administrationsprogrammet", 40)])])
        serie = [p for p in data["program"]
                 if p["namn"] == "Försäljnings- och serviceprogrammet"][0]
        self.assertEqual(serie["borjade"], {"2011": 40})

    def test_bada_namnen_under_reformaret_laggs_ihop(self):
        """2022 och 2023 har både det gamla och det nya namnet som rader.

        De hör till samma serie. Skrivs den ena över den andra försvinner
        ett helt programs elever ur året – vilket de gjorde tills detta
        test fanns.
        """
        data, _ = build_platser.bygg(
            [self.argang(2026, [self.rad("Aranäsgymnasiet",
                                         "Försäljnings- och serviceprogrammet", 52)])],
            [self.elevargang(2022, [
                ("Kommunal", "Försäljnings- och serviceprogrammet", 58),
                ("Kommunal", "Handels- och administrationsprogrammet", 4)])])
        serie = [p for p in data["program"]
                 if p["namn"] == "Försäljnings- och serviceprogrammet"][0]
        self.assertEqual(serie["borjade"], {"2022": 62})

    def test_introduktionsprogrammen_ger_inga_nyborjartal(self):
        """Där är skolår 1 ingen årskurs utan hela elevgruppen.

        Individuellt alternativ redovisar år efter år samtliga sina elever
        som skolår 1. Att kalla det "började" vore fel mått, så varken
        summeringen eller de utbildningarna får ett tal.
        """
        data, _ = build_platser.bygg(
            [self.argang(2026, [self.rad("Aranäsgymnasiet",
                                         "Individuellt alternativ", 200)])],
            [self.elevargang(2026, [
                ("Kommunal", "Introduktionsprogram, Individuellt alternativ", 136),
                ("Kommunal", "Introduktionsprogrammen", 173),
                ("Kommunal", "Nationella program", 892)])])
        serie = [p for p in data["program"]
                 if p["namn"] == "Individuellt alternativ"][0]
        self.assertIsNone(serie["varden"]["2026"]["borjade"])
        self.assertEqual(serie["borjade"], {})
        summa = data["borjade"]["sammanfattning"][0]
        self.assertEqual(summa["nationella"], 892)
        self.assertNotIn("introduktion", summa)

    def test_summeringsrader_blir_aldrig_programserier(self):
        """"Nationella program" är en summa i rapporten, inte ett program."""
        data, _ = build_platser.bygg(
            [self.argang(2026, [self.rad("Aranäsgymnasiet",
                                         "Teknikprogrammet", 96)])],
            [self.elevargang(2026, [("Kommunal", "Nationella program", 892),
                                    ("Kommunal", "Yrkesprogram", 334),
                                    ("Kommunal", "Teknikprogrammet", 64)])])
        self.assertEqual([p["namn"] for p in data["program"]], ["Teknikprogrammet"])

    def test_bygget_klarar_sig_utan_elevstatistik(self):
        """Hämtningen är ett eget steg; utan den ska sidan ändå gå att bygga."""
        data, _ = build_platser.bygg(
            [self.argang(2026, [self.rad("Aranäsgymnasiet",
                                         "Teknikprogrammet", 96)])])
        self.assertIsNone(data["borjade"])
        serie = [p for p in data["program"] if p["namn"] == "Teknikprogrammet"][0]
        self.assertIsNone(serie["varden"]["2026"]["borjade"])

    def test_aret_ar_antagningsaret_inte_beslutsaret(self):
        """Beslutet hösten X gäller läsåret X+1/X+2 och ligger på X+1.

        Undantaget är de årgångar som står som jämförelsekolumn i en
        senare handling: de redovisas i efterhand och kan därför ha ett
        möte som ligger efter läsårets början.
        """
        for argang in build_platser.las_argangar():
            forsta = int(argang["lasar"].split("/")[0])
            self.assertEqual(argang["antagningsar"], forsta)
            if argang["status"] != "redovisad":
                self.assertLess(argang["mote"], f"{forsta}-07-01", argang["lasar"])
