"""docs/llms.txt: varje sida i menyn med de datafiler den läser."""

import unittest

from stod import ladda


class TestLlms(unittest.TestCase):
    def test_sidans_egna_datafiler_gar_fore_skriptens(self):
        self.assertEqual(ladda("bygg_llms").datafiler("varberg-gymnasiealdern.html"),
                         ["data-varberg-16-18.json", "data-varberg.json"])

    def test_datafilerna_ur_sidans_skript(self):
        self.assertEqual(ladda("bygg_llms").datafiler("valresultat.html"),
                         ["data-kommunval.json", "data-regionval.json", "data-riksdagsval.json"])

    def test_en_mapp_pekas_ut_med_sitt_index(self):
        self.assertEqual(ladda("bygg_llms").datafiler("fortidsrostning.html"),
                         ["data-fortidsroster/index.json"])

    def test_raden_med_menyns_plats_och_datafilerna(self):
        rad = ladda("bygg_llms").rad("feriejobb.html", "Feriejobb", ["Skolan", "Gymnasiet"])
        sajten = "https://moggleif.github.io/politik/"
        self.assertEqual(rad, f"- [Skolan · Gymnasiet · Feriejobb]({sajten}feriejobb.html): "
                              f"[data-feriejobb.json]({sajten}data-feriejobb.json)\n")

    def test_pekar_pa_giffa_som_ingang_och_ber_om_kallan(self):
        text = ladda("bygg_llms").llms()
        self.assertTrue(text.startswith("# Kungsbacka i siffror\n\n> "))
        self.assertIn("(https://moggleif.github.io/giffa/llms.txt)", text)
        self.assertIn("Ange källan till varje uppgift", text)


if __name__ == "__main__":
    unittest.main()
