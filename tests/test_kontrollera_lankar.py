"""kontrollera_lankar: vilka adresser som är interna och att lokalPdf och
lokalFil letas upp på alla nivåer i datat."""

import tempfile
import unittest
from pathlib import Path

from stod import ladda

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
    def test_saknade_filer_pa_alla_nivaer(self):
        data = {"lokalPdf": "finns-inte.pdf", "argangar": [
            {"lokalFil": "rapporter/saknas.csv", "lokalPdf": None},
            [{"lokalPdf": "style.css"}]]}
        self.assertEqual(list(lankar.leta_lokala(data, "data/x.json")),
                         ["data/x.json: lokalPdf -> finns-inte.pdf",
                          "data/x.json: lokalFil -> rapporter/saknas.csv"])

    def test_befintlig_fil_ger_inget_fel(self):
        self.assertEqual(list(lankar.leta_lokala({"lokalPdf": "index.html"}, "x")), [])


class TestSidorOchJson(unittest.TestCase):
    def test_bruten_relativ_lank_pa_sidan(self):
        with tempfile.TemporaryDirectory() as d:
            sida = Path(d) / "x.html"
            sida.write_text('<a href="saknas.html">a</a><a href="index.html">b</a>'
                            '<a href="https://scb.se">c</a>', encoding="utf-8")
            self.assertEqual(list(lankar.sidans_fel(sida)), ["x.html: saknas.html"])

    def test_ogiltig_json(self):
        with tempfile.TemporaryDirectory() as d:
            fil = Path(d) / "data-x.json"
            fil.write_text("{", encoding="utf-8")
            self.assertEqual(len(list(lankar.json_fel(fil))), 1)


if __name__ == "__main__":
    unittest.main()
