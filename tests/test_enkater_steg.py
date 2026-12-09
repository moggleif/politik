"""Elevenkäternas nya steg: GR-rapportens sidor och poster, bladets
rubrikrad och huvudmännen som fylls i ur andra år."""

import unittest

from stod import ladda

layout = ladda("enkat_layout")
skolenkaten = ladda("enkat_skolenkaten")
enkat_gr = ladda("enkat_gr")
extrahera = ladda("extrahera_enkater")


def ord_(text, x0, top):
    return {"text": text, "x0": x0, "x1": x0 + 15, "top": top, "bottom": top + 8}


def enhetssida():
    """Ord på en sida med tabellen "Frågeområde per enhet": en kolumn."""
    return [ord_("Frågeområde", 50, 30), ord_("Trygghet", 232, 106),
            ord_("GR", 60, 133), ord_("85", 240, 133),
            ord_("Kungsbacka", 60, 199), ord_("80", 240, 199)]


class TestGrRapporten(unittest.TestCase):

    def test_bara_sidor_med_tabellrubriken_las(self):
        lasta = []

        def sida(text, orden):
            return text, lambda: lasta.append(text) or orden

        tabeller = enkat_gr.enhetstabeller([
            sida("Om undersökningen", enhetssida()),
            sida("Frågeområde per enhet\nmer text", enhetssida()),
            sida("Medelvärde per enhet", [ord_("Bara text", 50, 30)]),
        ])
        self.assertEqual(lasta, ["Frågeområde per enhet\nmer text", "Medelvärde per enhet"])
        self.assertEqual(tabeller, [(["Trygghet"], {"GR": [85.0], "Kungsbacka": [80.0]})])

    def test_rapport_utan_tabell_stoppar(self):
        with self.assertRaises(ValueError):
            enkat_gr.omradena([], "x.pdf")

    def test_tabell_utan_kungsbacka_ger_inga_omraden(self):
        self.assertEqual(enkat_gr.omradena([(["Trygghet"], {"GR": [85.0]})], "x.pdf"), [])

    def test_kolumn_utan_rubrik_stoppar(self):
        with self.assertRaises(ValueError):
            enkat_gr.omradena([([""], {"GR": [85.0], "Kungsbacka": [80.0]})], "x.pdf")

    def test_post_raknas_om_till_0_10_och_bar_sin_skala(self):
        rapport = {"ar": 2024, "arskurs": "åk 5", "skala": ("0-100", "Medelvärde"),
                   "kallfil": "gr/2024/x.pdf"}
        post = enkat_gr.gr_post(rapport, "Trygghet", "Kungsbacka", 85.0)
        self.assertEqual((post["nivå"], post["index_0_10"], post["index_original"]),
                         ("kommun", "8.5", "85"))
        self.assertEqual(post["kommentar"], "skalbyte: medelvärde 0–100 delat med 10")
        region = enkat_gr.gr_post(dict(rapport, skala=("0-10", "Indexvärde")),
                                  "Trygghet", "GR", 8.5)
        self.assertEqual((region["nivå"], region["index_0_10"]), ("region", "8.5"))
        self.assertEqual(region["kommentar"], "skala 0–10 endast detta år")


class TestBladetsRubrik(unittest.TestCase):

    def test_blad_utan_rubrikrad_stoppar(self):
        rader = [["Skolenkäten 2021 - Elever årskurs 5"], ["Skola", "Antal", "Index"]]
        with self.assertRaises(ValueError):
            layout.las_layout(rader)
        with self.assertRaises(ValueError):
            skolenkaten.tolka_blad(rader, "Elever åk 5", {}, "skolenkaten/2021/x.xlsx")

    def test_blad_utan_indexrad_stoppar(self):
        with self.assertRaises(ValueError):
            layout.las_layout([["Huvudman", "Skolenhet", "Antal i gruppen", "Antal"]])


class TestHuvudmannen(unittest.TestCase):

    def post(self, ar, huvudman, orgnr="5560000000", kod="1"):
        return {"år": ar, "huvudman": huvudman, "orgnr": orgnr, "nivå": "skola",
                "skolenhetskod": kod}

    def test_orgnr_ger_namnet_fran_narmaste_ar(self):
        poster = [self.post(2015, "orgnr 5560000000"), self.post(2016, "Friskola AB"),
                  self.post(2021, "Friskolan AB")]
        extrahera.fyll_huvudman_ur_orgnr(poster)
        self.assertEqual(poster[0]["huvudman"], "Friskola AB")

    def test_kod_ger_namnet_nar_orgnr_saknas(self):
        poster = [self.post(2015, "", orgnr=""), self.post(2018, "Skolan AB", orgnr="")]
        extrahera.fyll_huvudman_ur_kod(poster)
        self.assertEqual(poster[0]["huvudman"], "Skolan AB")


if __name__ == "__main__":
    unittest.main()
