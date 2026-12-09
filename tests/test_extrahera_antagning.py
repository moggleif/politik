"""extrahera_antagning: cellerna tolkas, sorteringarna slås ihop och
de sparade sidorna ger dagens rader i data/antagning/."""

import importlib.util
import json
import unittest

from pdfsida import Pdf, Sida, las
from stod import ROT, ladda

if importlib.util.find_spec("pdfplumber") is None:
    raise unittest.SkipTest("pdfplumber saknas; se requirements.txt")

antagning = ladda("extrahera_antagning")
radtolkning = ladda("antagning_rader")
sammanfoga = ladda("antagning_sammanfoga")
FET = radtolkning.FET
ARANAS, ELOF = radtolkning.SKOLOR


def rad(utbildning, poang, medel, skola=ARANAS):
    return (skola, utbildning, poang, medel)


class TestCellerna(unittest.TestCase):
    def test_tal_ar_forsta_talet_aven_med_sidfot_efter(self):
        self.assertEqual(radtolkning.tal("245,5"), 245.5)
        self.assertEqual(radtolkning.tal(" 230.00 Sidan 3 av 9"), 230.0)
        self.assertEqual(radtolkning.tal(FET + "212,5"), 212.5)
        self.assertIsNone(radtolkning.tal("1)"))
        self.assertIsNone(radtolkning.tal(""))

    def test_koden_ar_fotnotens_siffra(self):
        self.assertEqual(radtolkning.kod("1)"), "1")
        self.assertEqual(radtolkning.kod(FET + "3) Ingen antagen"), "3")
        self.assertIsNone(radtolkning.kod("245,5"))

    def test_namnet_delas_at_i_bada_ordningarna(self):
        self.assertEqual(radtolkning.dela_namn(ARANAS + ",Ekonomiprogrammet EK"),
                         (ARANAS, "Ekonomiprogrammet EK"))
        self.assertEqual(radtolkning.dela_namn("Teknikprogrammet TE," + ELOF),
                         (ELOF, "Teknikprogrammet TE"))
        self.assertEqual(radtolkning.dela_namn("Annan skola,Teknik"), (None, None))


class TestSammanfoga(unittest.TestCase):
    def test_tva_sorteringar_med_samma_tal_blir_en_rad(self):
        ut, avvikande = sammanfoga.sammanfoga(
            [rad("EK", "245,5", "260,0"), rad("EK", "245,5", "260,0")], False)
        self.assertEqual(ut, {(ARANAS, "EK"): {
            "antagningspoang": 245.5, "antagningspoangKod": None,
            "medelmeritvarde": 260.0, "utanLedigaPlatser": None}})
        self.assertEqual(avvikande, [])

    def test_tal_som_skiljer_flaggas_och_det_forsta_galler(self):
        ut, avvikande = sammanfoga.sammanfoga(
            [rad("EK", "245,5", "260,0"), rad("EK", "245,5", "261,0")], False)
        self.assertEqual(ut[(ARANAS, "EK")]["medelmeritvarde"], 260.0)
        self.assertEqual(avvikande, [(ARANAS, "EK", "medelmeritvarde", 260.0, 261.0)])

    def test_ett_saknat_tal_fylls_ur_den_andra_sorteringen(self):
        ut, _ = sammanfoga.sammanfoga(
            [rad("EK", "", "260,0"), rad("EK", "1)", "")], False)
        self.assertEqual((ut[(ARANAS, "EK")]["antagningspoangKod"],
                          ut[(ARANAS, "EK")]["medelmeritvarde"]), ("1", 260.0))

    def test_fetstilen_lases_bara_nar_rapporten_har_den(self):
        rader = [rad("EK", FET + "245,5", "260,0"), rad("NA", "250,0", "270,0")]
        ut, _ = sammanfoga.sammanfoga(rader, True)
        self.assertTrue(ut[(ARANAS, "EK")]["utanLedigaPlatser"])
        self.assertFalse(ut[(ARANAS, "NA")]["utanLedigaPlatser"])
        ut, _ = sammanfoga.sammanfoga(rader, False)
        self.assertIsNone(ut[(ARANAS, "EK")]["utanLedigaPlatser"])

    def test_avhugget_namn_utan_tal_tas_bort(self):
        ut, _ = sammanfoga.sammanfoga([
            rad("Industri - Svetsteknik,", "Sidan 3", ""),
            rad("Industri - Svetsteknik, robot", "200,0", "210,0")], False)
        self.assertEqual(list(ut), [(ARANAS, "Industri - Svetsteknik, robot")])

    def test_prefix_som_inte_slutar_vid_ordgrans_ar_en_egen_utbildning(self):
        ut, _ = sammanfoga.sammanfoga([
            rad("Bageri", "", ""), rad("Bagerier", "200,0", "210,0")], False)
        self.assertEqual(len(ut), 2)

    def test_prefix_med_egna_tal_ar_en_egen_utbildning(self):
        ut, _ = sammanfoga.sammanfoga([
            rad("Hotell", "190,0", ""), rad("Hotell - Turism", "200,0", "210,0")], False)
        self.assertEqual(len(ut), 2)

    def test_prefix_pa_en_annan_skola_tar_inte_bort_raden(self):
        ut, _ = sammanfoga.sammanfoga([
            rad("Bageri", "", ""), rad("Bageri - Konditori", "200,0", "210,0", ELOF)],
            False)
        self.assertEqual(len(ut), 2)


class TestKolumner(unittest.TestCase):
    def test_grupperad_tar_kolumnerna_ur_upprepade_streck(self):
        def streck(x0, x1):
            return {"orientation": "h", "top": 0, "x0": x0, "x1": x1}
        sida = Sida(edges=[streck(0, 50)] * 3 + [streck(50, 80)] * 3
                    + [streck(200, 300)])
        self.assertEqual(antagning.kolumner_grupperad(sida), [0, 50, 80])

    def test_platt_tar_utritade_kolumnlinjer_nar_de_finns(self):
        lodrata = [{"orientation": "v", "top": 0, "x0": x, "x1": x}
                   for x in (10.4, 60, 120, 180, 240, 300)]
        self.assertEqual(antagning.kolumner_platt(Sida(edges=lodrata)),
                         [10, 60, 120, 180, 240, 300, 10_000])

    def test_platt_utan_rubrik_och_linjer_ger_inga_kolumner(self):
        self.assertIsNone(antagning.kolumner_platt(Sida()))


class TestSparadeSidor(unittest.TestCase):
    """En sida per layout, sparad med tests/pdfsida.py, ger samma rader
    som står i data/antagning/ för de utbildningar sidan tar upp."""

    def stam_av(self, namn, rader, ar):
        ut, avvikande = sammanfoga.sammanfoga(rader, ar != 2024)
        fil = ROT / "data" / "antagning" / f"antagning_{ar}.json"
        data = {(u.pop("skola"), u.pop("utbildning")): u
                for u in json.loads(fil.read_text(encoding="utf-8"))["utbildningar"]}
        self.assertGreater(len(ut), 2, namn)
        self.assertEqual(avvikande, [])
        for nyckel, varden in ut.items():
            self.assertEqual(varden, data[nyckel], nyckel)

    def test_grupperad_2024(self):
        pdf = Pdf([las("antagning-grupperad-2024")])
        self.stam_av("grupperad", list(antagning.las_grupperad(pdf)), 2024)

    def test_platt_med_sex_kolumner_2025(self):
        pdf = Pdf([las("antagning-platt6-2025")])
        self.stam_av("platt-6", list(antagning.las_platt(pdf, 0, 1)), 2025)

    def test_platt_med_nio_kolumner_2026(self):
        pdf = Pdf([las("antagning-platt9-2026")])
        self.stam_av("platt-9", list(antagning.las_platt(pdf, 2, 3)), 2026)


if __name__ == "__main__":
    unittest.main()
