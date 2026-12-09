"""Slutbetygsbyggets steg ett i taget: sortering, serier och sammanfattning."""

import unittest

from stod import ladda

rader = ladda("slutbetyg_rader")
serie = ladda("slutbetyg_serie")
utbildningar = ladda("slutbetyg_utbildningar")
utdata = ladda("slutbetyg_utdata")
skolor = ladda("slutbetyg_skolor")

ARANAS, ELOF = "Aranäsgymnasiet", "Elof Lindälvs gymnasium"


def rad(skolenhet, program, antal=20, poang=14.0):
    return {"skolenhet": skolenhet, "program": program, "antal": antal,
            "betygspoang": poang, "betygspoangExamen": None,
            "andelExamen": None, "andelGrundlBehorighet": None}


def varde(poang):
    return {"antal": 20, "betygspoang": poang, "betygspoangExamen": None,
            "andelExamen": None, "andelGrundlBehorighet": None}


class TestSortera(unittest.TestCase):
    def setUp(self):
        self.per_skola, self.grupper, self.avv = rader.sortera([{"ar": 2024, "rader": [
            rad("Aranäsgymnasiet Enhet 2", "Teknikprogrammet"),
            rad("Elof Lindälvs gymn", "Teknikprogrammet"),
            rad("Beda Hallbergs gymnasium", "Teknikprogrammet"),
            rad("Okänd skola Enhet 1", "Teknikprogrammet"),
            rad("Aranäsgymnasiet Enhet 1", "Nationella program"),
            rad("Aranäsgymnasiet Enhet 1", "Påhittade programmet")]}])

    def test_programmen_vags_per_skola_och_ar(self):
        self.assertEqual(set(self.per_skola),
                         {("Teknikprogrammet", ARANAS), ("Teknikprogrammet", ELOF),
                          ("Påhittade programmet", ARANAS)})
        self.assertEqual(self.grupper["alla"]["2024"]["antal"], 20)

    def test_avvikelserna_kommer_ur_sorteringen(self):
        self.assertEqual(self.avv.okanda_skolor, {"Okänd skola"})
        self.assertEqual(self.avv.okanda_program, {"Påhittade programmet"})
        self.assertEqual(self.avv.bortsorterade, 2)


class TestSerien(unittest.TestCase):
    def test_redovisat_ar_vinner_over_tom_rad(self):
        v = serie.samla_varden({ARANAS: {"2024": varde(13.0)},
                                ELOF: {"2024": varde(None)}})
        self.assertEqual(v["2024"]["skola"], ARANAS)

    def test_historiken_ordnas_efter_forsta_aret(self):
        h = serie.skolhistorik({ELOF: [2020, 2021], ARANAS: [2022]})
        self.assertEqual([x["skola"] for x in h], [ELOF, ARANAS])
        self.assertEqual(serie.nuvarande_skola(h, {}), ARANAS)

    def test_utan_historik_blir_forsta_skolan_hemvist(self):
        self.assertEqual(serie.nuvarande_skola([], {ELOF: {}, ARANAS: {}}), ARANAS)

    def test_poang_ett_enda_ar_ger_ingen_forandring(self):
        p = serie.poangfalt({"2024": dict(varde(13.0), skola=ARANAS)})
        self.assertEqual((p["antalArMedPoang"], p["forandring"]), (1, None))
        self.assertIsNone(serie.poangfalt({})["forstaAr"])


class TestUtbildningar(unittest.TestCase):
    def test_tomma_rader_raknas_inte_som_ar(self):
        med = utbildningar.ar_med_data({ARANAS: {"2024": varde(13.0)},
                                        ELOF: {"2024": varde(None)}})
        self.assertEqual(med, {ARANAS: [2024]})

    def test_aldrig_redovisat_ger_alla_ar(self):
        self.assertEqual(utbildningar.ar_med_data({ELOF: {"2024": varde(None)}}),
                         {ELOF: [2024]})

    def test_samtidigt_pa_tva_skolor_ger_tva_serier(self):
        skolor_har = {ARANAS: {"2024": varde(13.0)}, ELOF: {"2024": varde(14.0)}}
        s = utbildningar.programmets_serier("Teknikprogrammet", skolor_har, [2024])
        self.assertEqual([x["skola"] for x in s], [ARANAS, ELOF])
        self.assertTrue(all(x["delad"] for x in s))

    def test_flytt_ger_en_serie(self):
        skolor_har = {ARANAS: {"2023": varde(13.0)}, ELOF: {"2024": varde(14.0)}}
        self.assertFalse(utbildningar.ar_delad(
            utbildningar.ar_med_data(skolor_har), [2023, 2024]))


class TestUtdata(unittest.TestCase):
    ALLA = {"antal": 200, "betygspoang": 14.0, "betygspoangExamen": 15.0,
            "andelExamen": 90.0, "andelGrundlBehorighet": 60.0}

    def test_utan_examen_raknas_ur_andelen(self):
        s = utdata.arssumma(2024, self.ALLA, [])
        self.assertEqual((s["medExamen"], s["utanExamen"]), (180, 20))

    def test_ar_utan_antal_hoppas_over(self):
        grupper = {"alla": {"2024": dict(self.ALLA, antal=None)}}
        self.assertEqual(utdata.sammanfattning([2024], grupper, []), [])

    def test_grupp_utan_poang_faller_bort(self):
        grupper = {"yrkesprogram": {"2024": {"betygspoang": None}}}
        self.assertEqual(utdata.per_typ(grupper), [])

    def test_skollistan_tar_bara_skolor_med_utbildning(self):
        lista = skolor.skollista([{"skolar": [ELOF]}])
        self.assertEqual([s["namn"] for s in lista], [ELOF])


if __name__ == "__main__":
    unittest.main()
