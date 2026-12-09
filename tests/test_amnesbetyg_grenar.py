"""build_amnesbetyg.bygg i grenarna som dagens data inte går igenom: ett
ämne som saknas ett år, andra huvudmän, ett ämne helt utan poäng och ett
år utan kärnämnen eller elevantal."""

import unittest

from stod import ladda

amnesbetyg = ladda("build_amnesbetyg")


def arsfil(ar, *rader):
    return {"ar": ar, "lasar": f"{ar - 1}/{str(ar)[-2:]}", "kommun": "Testköping",
            "niva": "Skolkommun", "amnen": list(rader)}


def rad(amne, poang, huvudman="Samtliga", antal=100):
    return {"amne": amne, "huvudman": huvudman, "markor": None, "antal": antal,
            "betygspoang": poang, "andelAE": None if poang is None else 90.0}


class TestGrenar(unittest.TestCase):
    def setUp(self):
        self.ut = amnesbetyg.bygg([
            arsfil(2023, rad("Biologi", 13.0), rad("Musik", None),
                   rad("Matematik", 1.0, huvudman="Kommunal")),
            arsfil(2024, rad("Biologi", 14.0, antal=None), rad("Musik", None, antal=None)),
            arsfil(2025, rad("Musik", None))])
        self.amnen = {a["namn"]: a for a in self.ut["amnen"]}
        self.ar = {s["ar"]: s for s in self.ut["sammanfattning"]}

    def test_andra_huvudman_raknas_inte(self):
        self.assertEqual(list(self.amnen), ["Biologi", "Musik"])

    def test_ar_utan_rad_ar_tomt(self):
        b = self.amnen["Biologi"]
        self.assertIsNone(b["varden"][2025])
        self.assertEqual((b["arMedPoang"], b["forstaAr"], b["sistaAr"], b["forandring"]),
                         (2, 2023, 2024, 1.0))

    def test_amne_utan_poang_redovisas_inte(self):
        m = self.amnen["Musik"]
        self.assertEqual((m["redovisas"], m["forsta"], m["forandring"]), (False, None, None))

    def test_inga_karnamnen_ger_tomt_snitt(self):
        self.assertEqual(self.ut["karnamnen"], [])
        self.assertEqual((self.ar[2023]["betygspoang"], self.ar[2023]["amnenMedPoang"],
                          self.ar[2023]["antalAmnen"]), (None, 1, 2))

    def test_elevantalet_ar_storsta_kanda_och_annars_tomt(self):
        self.assertEqual((self.ar[2023]["elever"], self.ar[2024]["elever"],
                          self.ar[2025]["elever"]), (100, None, None))


if __name__ == "__main__":
    unittest.main()
