"""Stegen i PDF-extraheringen var för sig: tolkningen av cellerna som rena
funktioner av listor, utan PDF."""

import unittest

from stod import ladda

celler = ladda("utbud_celler")
tabell = ladda("utbud_tabell")
bilaga = ladda("utbud_bilaga")
lista = ladda("utbud_lista")
radtolkning = ladda("antagning_rader")
sammanfoga = ladda("antagning_sammanfoga")
pdftabell = ladda("pdftabell")
ARANAS, ELOF = radtolkning.SKOLOR


class TestUtbud(unittest.TestCase):
    def test_utbudsrad_fyller_tomma_falt(self):
        self.assertEqual(celler.utbudsrad(ARANAS, "EK", 30, elever=28),
                         {"skola": ARANAS, "utbildning": "EK", "platser": 30,
                          "varavPrograminriktatVal": None,
                          "varavYrkesintroduktion": None, "elever": 28})

    def test_tabell_2025_ur_rutnatet(self):
        sida = [["Löptext", "", ""], ["ARANÄSGYMNASIET", "Antal platser", "varav IMV"],
                ["Ekonomiprogrammet", "30", "2"], ["Summa", "", ""]]
        self.assertEqual(tabell.startrad(sida), 2)
        [rad] = tabell.tabell_2025([sida])
        self.assertEqual((rad["skola"], rad["utbildning"], rad["platser"],
                          rad["varavPrograminriktatVal"]), (ARANAS, "Ekonomiprogrammet", 30, 2))

    def test_tabell_utan_tva_talkolumner_ger_inget(self):
        sida = [["ARANÄSGYMNASIET"], ["Antal platser"], ["EK 30"]]
        self.assertEqual(tabell.tabell_2025([sida, [["Löptext"]]]), [])

    def test_kolumnroller_forsta_traffen_galler(self):
        self.assertEqual(bilaga.kolumnroller(["", "Organisation", "Planerad organisation"]),
                         {"innevarande": 1, "planerad": 2})

    def test_bilaga_bar_namnet_till_talraden(self):
        huvud = [["ARANÄSGYMNASIET", "", "", ""],
                 ["", "Organisation", "ÅK 1 elever", "Planerad"],
                 ["", "läsår 24/25", "oktober 2024", "organisation 25/26"]]
        sida = huvud + [["Naturvetenskapsprogrammet +", "", "", ""],
                        ["inriktning estet", "30", "28", "32"]]
        rader, lasar = bilaga.bilaga_2024([sida])
        self.assertEqual(lasar, {"innevarande": "2024/2025", "planerad": "2025/2026"})
        self.assertEqual([(r["utbildning"], r["planerad"], r["varavPrograminriktatVal"])
                          for r in rader],
                         [("Naturvetenskapsprogrammet + inriktning estet", 32, None)])

    def test_listans_skola_och_rad(self):
        self.assertIsNone(lista.ny_skola("Utbudsplanering inför läsåret 27/28 NIU:", ARANAS))
        self.assertEqual(lista.ny_skola("Annan text", ELOF), ELOF)
        self.assertIsNone(lista.listrad("• EK: 30 platser", None))
        self.assertEqual(lista.listrad("• 2. EK: 30 platser", ARANAS)["utbildning"], "EK")


class TestAntagning(unittest.TestCase):
    def test_grupperad_rad_tar_slutantagningen(self):
        rad = ["", ARANAS + ",Ekonomiprogrammet EK", "200,0", "210,0", "245,5", "260,0"]
        self.assertEqual(radtolkning.grupperad_rad(rad),
                         (ARANAS, "Ekonomiprogrammet EK", "245,5", "260,0"))
        self.assertIsNone(radtolkning.grupperad_rad(["", ARANAS + ",Ekonomiprog", "1", "2",
                                                     "3", "4"]))

    def test_platt_rad(self):
        rad = ["Kungsbacka", ELOF, "Teknikprogrammet", "Design", "245,5", "260,0"]
        self.assertEqual(radtolkning.platt_rad(rad, (0, 1)),
                         (ELOF, "Teknikprogrammet - Design", "245,5", "260,0"))
        self.assertIsNone(radtolkning.platt_rad(rad, (2, 3)))

    def test_komplettera_fyller_och_flaggar(self):
        gammal = {"a": None, "b": 1.0, "c": 2.0}
        avvikande = sammanfoga.komplettera(gammal, {"a": 5.0, "b": 3.0, "c": None})
        self.assertEqual(gammal, {"a": 5.0, "b": 1.0, "c": 2.0})
        self.assertEqual(avvikande, [("b", 1.0, 3.0)])

    def test_fragment_bara_vid_ordgrans_och_utan_matning(self):
        tom = {"antagningspoang": None, "medelmeritvarde": None}
        lasta = {(ARANAS, "EK - Bageri"): tom, (ARANAS, "EK - Bageri och konditori"): tom,
                 (ARANAS, "NA"): tom, (ARANAS, "NAT"): tom}
        self.assertTrue(sammanfoga.ar_fragment(lasta, (ARANAS, "EK - Bageri")))
        self.assertFalse(sammanfoga.ar_fragment(lasta, (ARANAS, "NA")))


class TestPdftabell(unittest.TestCase):
    def test_kolumnen(self):
        self.assertEqual(pdftabell.kolumnen([0, 50, 80], 60), 1)
        self.assertIsNone(pdftabell.kolumnen([0, 50, 80], 90))

    def test_radens_celler_med_fetstil(self):
        ord_ = [{"text": "EK", "x0": 1, "x1": 9, "top": 10, "fontname": "Arial-Bold"},
                {"text": "30", "x0": 55, "x1": 60, "top": 10},
                {"text": "ute", "x0": 55, "x1": 60, "top": 40}]
        self.assertEqual(pdftabell.radens_celler(ord_, [0, 50, 80], (10, 20)),
                         [pdftabell.FET + "EK", "30"])


if __name__ == "__main__":
    unittest.main()
