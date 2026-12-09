"""Elevenkäterna: extraheringen ur Excel och PDF."""

import unittest

from stod import ladda

extrahera_enkater = ladda("extrahera_enkater")


class TestEnkaterExtrahering(unittest.TestCase):
    """extrahera_enkater: Excelbladen och GR:s tabell tolkas rätt."""

    REG = {"47579620": {"kod": "47579620"}, "42568760": {"kod": "42568760"}}

    def test_layout_hittar_omraden_och_kolumner(self):
        rubrik = [
            ["Skolenkäten 2021 - Elever årskurs 5"] + [None] * 7
            + ["1. Trygghet", "Jag är trygg", None, None, "2. Studiero", "Det är lugnt", None, None],
            ["Orgnummer", "Huvudman", "Kommun", "Skolenhetskod", "Skolenhet",
             "Antal i gruppen", "Antal", "Svarsfrekvens"] + [None] * 8,
            [None] * 8 + ["Index", "Medelvärde", "Antal", "Andel",
                          "Index", "Medelvärde", "Antal", "Andel"],
        ]
        lay = extrahera_enkater.Layout(rubrik)
        self.assertEqual((lay.n, lay.c_svar, lay.c_frek), (5, 6, 7))
        self.assertEqual([(c, n) for c, n, _ in lay.omraden],
                         [(8, "1. Trygghet"), (12, "2. Studiero")])
        self.assertEqual(lay.omraden[0][2], ["Jag är trygg"])
        self.assertEqual(lay.databorjan, 3)

    def bladrader(self, data):
        rubrik = [
            ["Skolenkäten 2021 - Elever årskurs 5"] + [None] * 7
            + ["1. Trygghet", "Jag är trygg", None, None,
               "2. Övergripande nöjdhet (bildar ej index)", "Nöjd", None, None],
            ["Orgnummer", "Huvudman", "Kommun", "Skolenhetskod", "Skolenhet",
             "Antal i gruppen", "Antal", "Svarsfrekvens"] + [None] * 8,
            [None] * 8 + ["Index", "Medelvärde", "Antal", "Andel",
                          "Index", "Medelvärde", "Antal", "Andel"],
        ]
        return rubrik + data

    def tolka(self, data, titel="Resultat elever åk 5 2021"):
        return extrahera_enkater.tolka_blad(
            self.bladrader(data), titel, "2021", self.REG, "skolenkaten/2021/x.xlsx")

    def test_rader_far_ratt_niva_och_varden(self):
        data = [
            [None, "Samtliga deltagande skolor", None, None, None, 1000, 900, 0.9,
             7.5, 8.0, 5, 0.5, 6.0, 6.5, 5, 0.5],
            [2120001256, "Kungsbacka kommun", None, None, None, 100, 80, 0.8,
             8.2, 8.5, 5, 0.5, 6.0, 6.5, 5, 0.5],
            [2120001256, "Kungsbacka kommun", "Kungsbacka", 47579620, "Skolan A", 50, 40, 0.8,
             8.0, 8.5, 5, 0.5, 6.0, 6.5, 5, 0.5],
            ["5560000000", "Friskola AB", "Kungsbacka", 42568760, "Skolan B", 10, 4, 0.4,
             "-", "-", "-", "-", 6.0, 6.5, 5, 0.5],
            [2120000019, "Annan kommun", "Upplands Väsby", 99999999, "Någon annan", 10, 8, 0.8,
             9.9, 9.9, 5, 0.5, 6.0, 6.5, 5, 0.5],
        ]
        poster, omatchade = self.tolka(data)
        self.assertEqual(omatchade, [])
        niva = [(p["nivå"], p["skolnamn_vid_tillfället"], p["index_0_10"]) for p in poster]
        # 'bildar ej index'-området är bortfiltrerat; en annan kommun likaså
        self.assertEqual(niva, [("riket", "Samtliga deltagande skolor", "7.5"),
                                ("kommun", "Kungsbacka kommun", "8.2"),
                                ("skola", "Skolan A", "8"),
                                ("skola", "Skolan B", "")])
        skolb = poster[3]
        self.assertEqual(skolb["kommentar"], "ej redovisat (färre än fem svar eller prickat)")
        self.assertEqual(skolb["antal_svar"], "4")        # tomt är inte noll
        self.assertEqual(poster[2]["huvudman"], "Kungsbacka kommun")
        self.assertEqual(skolb["huvudman"], "Friskola AB")
        self.assertEqual(poster[2]["frågeområde_original"], "Trygghet")

    def test_okand_kod_med_kungsbacka_som_kommun_loggas(self):
        data = [[2120001256, "Kungsbacka kommun", "Kungsbacka", 33333333, "Ny skola", 10, 8, 0.8,
                 8.0, 8.5, 5, 0.5, 6.0, 6.5, 5, 0.5]]
        poster, omatchade = self.tolka(data)
        self.assertEqual(poster, [])
        self.assertEqual([(o["kod"], o["namn"]) for o in omatchade],
                         [("33333333", "Ny skola")])

    def test_enhet_utan_svar_ger_inga_svar_inte_dolt(self):
        data = [[2120001256, "Kungsbacka kommun", "Kungsbacka", 47579620, "Tom", 5, 0, 0,
                 None, None, None, None, None, None, None, None]]
        poster = self.tolka(data)[0]
        self.assertEqual(poster, [])        # inget index i filen alls -> området utgår
        data.append([2120001256, "Kungsbacka kommun", "Kungsbacka", 42568760, "Fylld", 5, 5, 1,
                     7.0, 7, 5, 0.5, 6, 6, 5, 0.5])
        poster = self.tolka(data)[0]
        tom = [p for p in poster if p["skolnamn_vid_tillfället"] == "Tom"][0]
        self.assertEqual(tom["kommentar"], "inga svar")

    def test_fragesatsen_foljer_frageorden(self):
        a = extrahera_enkater.frasatsmarke(["Jag är trygg", "Jag är  rädd"])
        self.assertEqual(a, extrahera_enkater.frasatsmarke(["jag är trygg", "Jag är rädd"]))
        self.assertNotEqual(a, extrahera_enkater.frasatsmarke(["Jag är trygg"]))
        self.assertNotEqual(a, extrahera_enkater.frasatsmarke(["Jag är rädd", "Jag är trygg"]))

    def test_respondentgrupp_ur_rubrikcellerna(self):
        r = extrahera_enkater.respondentgrupp
        self.assertEqual(r("Skolenkäten 2021 - Elever årskurs 9"), ("Elever", "åk 9"))
        self.assertEqual(r("Skolenkäten HT 2015 - Elever år 2 gymnasiet"),
                         ("Elever", "gymnasiet år 2"))
        self.assertEqual(r("Skolenkäten 2025 - Undervisande lärare Gymnasieskola"),
                         ("Undervisande lärare", "gymnasieskola"))
        self.assertEqual(r("Skolenkäten HT 2015 - Pedagogisk personal grundskola"),
                         ("Undervisande lärare", "grundskola"))
        self.assertEqual(r("Skolenkäten 2025 - Vårdnadshavare Anpassad grundskola"),
                         ("Vårdnadshavare", "anpassad grundskola"))
        self.assertEqual(r("Skolenkäten HT 2015 - Vårdnadshavare grundsärskola"),
                         ("Vårdnadshavare", "anpassad grundskola"))
        with self.assertRaises(ValueError):
            r("Något helt annat")

    def test_gr_arskurs_ur_ascii_sakrade_filnamn(self):
        f = extrahera_enkater.gr_arskurs
        self.assertEqual(f("Regiongemensam_elevenka_t_-_Grundskola_a_k_5_2024.pdf"), "åk 5")
        self.assertEqual(f("Regiongemensam_elevenk_t_rskurs_8_2023.pdf"), "åk 8")
        self.assertEqual(f("Regiongemensam_elevenka_t_gymnasieskolan_a_r_2_2022.pdf"),
                         "gymnasiet år 2")
        self.assertIsNone(f("Regiongemensam_elevenka_t_-_Anpassad_grundskola_2024.pdf"))
        self.assertIsNone(f("Regiongemensam_elevenk_t_gymnasies_rskolan_2023.pdf"))

    @staticmethod
    def ord_(text, x0, x1, top):
        return {"text": text, "x0": x0, "x1": x1, "top": top, "bottom": top + 8}

    def test_gr_tabellen_rubrik_per_kolumn_och_inledningen_hoppas_over(self):
        o = self.ord_
        ord_ = [
            o("Frågeområde", 50, 200, 30),
            # inledningsmeningen börjar vid vänstermarginalen: ingen rubrik
            o("Medelvärde", 50, 100, 76), o("per", 110, 130, 76),
            # rubriker, centrerade över sina talkolumner
            o("Trygghet", 230, 270, 106), o("Bemötande", 290, 340, 102),
            o("-", 360, 365, 102), o("lärare", 300, 330, 111),
            # raderna
            o("GR", 60, 75, 133), o("85", 240, 255, 133), o("72", 305, 320, 133),
            o("Ale", 60, 75, 150), o("87", 240, 255, 150), o("75", 305, 320, 150),
            o("Kungsbacka", 60, 110, 199), o("84", 240, 255, 199), o("73", 305, 320, 199),
        ]
        rubr, varden = extrahera_enkater.tolka_enhetssida(ord_)
        self.assertEqual(rubr, ["Trygghet", "Bemötande - lärare"])
        self.assertEqual(varden, {"GR": [85.0, 72.0], "Kungsbacka": [84.0, 73.0]})

    def test_gr_region_heter_goteborgsregionen_2022(self):
        o = self.ord_
        ord_ = [o("Frågeområde", 50, 200, 30), o("Trygghet", 230, 270, 106),
                o("Göteborgsregionen", 20, 100, 133), o("86", 240, 255, 133),
                o("Kungsbacka", 20, 70, 199), o("88", 240, 255, 199)]
        _, varden = extrahera_enkater.tolka_enhetssida(ord_)
        self.assertEqual(varden, {"GR": [86.0], "Kungsbacka": [88.0]})

    def test_gr_antal_tal_ska_motsvara_kolumnerna(self):
        o = self.ord_
        ord_ = [o("Frågeområde", 50, 200, 30), o("A", 230, 270, 106), o("B", 300, 340, 106),
                o("GR", 20, 40, 133), o("86", 240, 255, 133), o("80", 310, 325, 133),
                o("Kungsbacka", 20, 70, 199), o("88", 240, 255, 199)]
        with self.assertRaises(ValueError):
            extrahera_enkater.tolka_enhetssida(ord_)

    def test_mappning_ar_per_ar_och_stannar_vid_okant(self):
        kart = {("Skolenkäten", "Elever", "trygghet"): [(2015, 2021, "trygghet", ""),
                                                         (2022, 2030, "trygghet", "Trygghet 2")]}
        p = {"källa": "Skolenkäten", "respondentgrupp": "Elever",
             "frågeområde_original": "Trygghet", "år": 2023}
        self.assertEqual(extrahera_enkater.harmonisera(p, kart), ("trygghet", "Trygghet 2"))
        p["år"] = 2014
        with self.assertRaises(KeyError):
            extrahera_enkater.harmonisera(p, kart)

    def test_skala_100_delas_med_10_men_behaller_originalet(self):
        # 2022 (0–100): 85 -> 8,5; 2023 (0–10) oförändrat.
        self.assertEqual(extrahera_enkater.SKALOR[2022][0], "0-100")
        self.assertEqual(extrahera_enkater.SKALOR[2023][0], "0-10")
        self.assertEqual(extrahera_enkater.SKALOR[2024][0], "0-100")
        self.assertEqual(extrahera_enkater.fmt(85 / 10.0), "8.5")
        self.assertEqual(extrahera_enkater.fmt(None), "")
        self.assertEqual(extrahera_enkater.fmt(0.0), "0")
