"""Ämnesbetygsbyggets steg ett i taget, med prickade värden i indata."""

import unittest

from stod import ladda

serier = ladda("amnesbetyg_serier")
bygget = ladda("build_amnesbetyg")


def rad(amne, poang, huvudman="Samtliga", **falt):
    r = {"amne": amne, "huvudman": huvudman, "betygspoang": poang, "antal": 100,
         "andelAE": 90.0, "markor": None}
    r.update(falt)
    return r


class TestSerier(unittest.TestCase):
    def test_bara_samtliga_huvudman(self):
        rader = serier.per_amne([{"ar": 2024, "amnen": [
            rad("Bild", 14.0), rad("Bild", 13.0, huvudman="Kommunal")]}])
        self.assertEqual(rader["Bild"][2024]["betygspoang"], 14.0)

    def test_dubbelprickad_rad_ar_dold_och_utan_poang(self):
        v = serier.arsvarde(rad("Bild", None, antal=None, markor=".."))
        self.assertTrue(v["dolt"])
        self.assertIsNone(v["betygspoang"])
        self.assertIsNone(v["konsskillnad"])

    def test_konsskillnad_nar_bada_redovisas(self):
        v = serier.arsvarde(rad("Bild", 14.0, betygspoangFlickor=15.0,
                                betygspoangPojkar=13.25))
        self.assertEqual(v["konsskillnad"], 1.8)

    def test_saknat_ar_ar_null_inte_noll(self):
        s = serier.amnesserie("Bild", {2024: rad("Bild", 14.0)}, [2023, 2024])
        self.assertIsNone(s["varden"][2023])
        self.assertEqual((s["arMedPoang"], s["forstaAr"], s["forandring"]), (1, 2024, None))

    def test_prickat_ar_raknas_inte_som_ar_med_poang(self):
        s = serier.amnesserie("Bild", {2023: rad("Bild", None, markor="."),
                                       2024: rad("Bild", 14.0)}, [2023, 2024])
        self.assertEqual(s["arMedPoang"], 1)
        self.assertFalse(s["varden"][2023]["dolt"])


class TestSammanfattning(unittest.TestCase):
    def test_snittet_tar_bara_karnamnen(self):
        arsfiler = [{"ar": a, "lasar": None, "amnen": [
            rad("Bild", 14.0), rad("Musik", 10.0 if a == 2024 else None,
                                   markor=None if a == 2024 else "..")]}
            for a in (2023, 2024)]
        s = serier.amnen(arsfiler)
        karn = bygget.karnamnen(s, 2)
        self.assertEqual(karn, ["Bild"])
        summa = bygget.arssumma(arsfiler[1], s, karn)
        self.assertEqual((summa["betygspoang"], summa["amnenMedPoang"]), (14.0, 2))

    def test_medel_utan_varden_ar_null(self):
        self.assertIsNone(bygget.medel([None]))


if __name__ == "__main__":
    unittest.main()
