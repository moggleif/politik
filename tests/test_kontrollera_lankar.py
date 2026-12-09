"""kontrollera_lankar: vilka adresser som är interna och att lokalPdf och
lokalFil letas upp på alla nivåer i datat."""

import contextlib
import io
import unittest

from stod import ladda

with contextlib.redirect_stdout(io.StringIO()):
    lankar = ladda("kontrollera_lankar")


class TestInterna(unittest.TestCase):
    def test_relativ_adress_ar_intern(self):
        self.assertTrue(lankar.ar_intern("style.css"))
        self.assertTrue(lankar.ar_intern("rapporter/x.pdf#page=2"))

    def test_externa_rotrelativa_och_ankare_ar_inte_interna(self):
        for url in ("https://scb.se/x", "//cdn.se/x", "/giffa/sajter.js", "#topp",
                    "mailto:a@b.se"):
            with self.subTest(url=url):
                self.assertFalse(lankar.ar_intern(url))


class TestLokalaFiler(unittest.TestCase):
    def setUp(self):
        lankar.fel.clear()

    def tearDown(self):
        lankar.fel.clear()

    def test_saknade_filer_pa_alla_nivaer(self):
        data = {"lokalPdf": "finns-inte.pdf", "argangar": [
            {"lokalFil": "rapporter/saknas.csv", "lokalPdf": None},
            [{"lokalPdf": "style.css"}]]}
        lankar.leta_lokala(data, "data/x.json")
        self.assertEqual(lankar.fel, ["data/x.json: lokalPdf -> finns-inte.pdf",
                                      "data/x.json: lokalFil -> rapporter/saknas.csv"])

    def test_befintlig_fil_ger_inget_fel(self):
        lankar.leta_lokala({"lokalPdf": "index.html"}, "x")
        self.assertEqual(lankar.fel, [])


if __name__ == "__main__":
    unittest.main()
