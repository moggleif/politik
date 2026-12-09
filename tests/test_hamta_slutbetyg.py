"""skolverket.py och hamta_slutbetyg: Skolverkets CSV tolkas, prickningen
blir None och inte noll, och de sparade exporterna ger data/slutbetyg/."""

import json
import unittest

from stod import ROT, csvtext, ladda

skolverket = ladda("skolverket")
slutbetyg = ladda("hamta_slutbetyg")


class TestSkolverket(unittest.TestCase):
    def test_tal_med_prickning_och_tilde(self):
        self.assertEqual(skolverket.tal("12,5"), 12.5)
        self.assertEqual(skolverket.tal("1\xa0234"), 1234)
        self.assertIsNone(skolverket.tal(".."))
        self.assertIsNone(skolverket.tal("."))
        self.assertIsNone(skolverket.tal(""))
        self.assertIsNone(skolverket.tal("~100"))
        self.assertEqual(skolverket.tal("~100", tilde_ar_100=True), 100.0)
        self.assertIsNone(skolverket.tal("okänt"))

    def test_rubrikraden_hittas_pa_forsta_kolumnen(self):
        rader = skolverket.rader_i(csvtext(["Rapport"], [], ["Kommun", "Kod"], ["A", "1"]))
        self.assertEqual(skolverket.rubrikrad(rader, "Kommun"), 2)

    def test_saknad_rubrikrad_stoppar(self):
        with self.assertRaises(SystemExit):
            skolverket.rubrikrad([["Skola"]], "Kommun")

    def test_lasaret_ur_inledningen(self):
        rader = [["Rapport"], ["Valt läsår: 2024/25"]]
        self.assertEqual(skolverket.lasar_ur(rader, "Valt läsår"), "2024/25")
        self.assertEqual(skolverket.lasar_ur(rader, "Valt startläsår"), "")


def slutrad(kod, antal, examen="90,0"):
    return ["Skolan", kod, "Kungsbacka", "1384", "Kommunal", "Kungsbacka kommun",
            "1", "Ekonomiprogrammet", antal, examen, "5,0", "80,0", "0",
            "14,2", "14,8"]


class TestSlutbetyg(unittest.TestCase):
    def csv(self, *rader, rubrik=None):
        return csvtext(["Gymnasieskola - Avgångselever (fr.o.m. 2013/14)"],
                       rubrik or slutbetyg.KOLUMNER, *rader, ["Definitioner: text"])

    def test_raderna_med_prickning_som_none(self):
        ut = slutbetyg.las(self.csv(slutrad("123", "25"), slutrad("124", "40", "..")), 2025)
        self.assertEqual(ut["lasar"], "2024/25")
        self.assertEqual(ut["rapportTitel"],
                         "Gymnasieskola – Avgångselever, läsåret 2024/25")
        forsta, andra = ut["rader"]
        self.assertEqual((forsta["antal"], forsta["andelExamen"], forsta["dolt"]),
                         (25, 90.0, None))
        self.assertIsNone(andra["andelExamen"])

    def test_dolt_antal_galler_hela_raden(self):
        rad = slutbetyg.las(self.csv(slutrad("123", "..")), 2025)["rader"][0]
        self.assertEqual((rad["antal"], rad["dolt"]), (None, ".."))

    def test_textrader_efter_tabellen_ar_inga_data(self):
        self.assertEqual(len(slutbetyg.las(self.csv(slutrad("123", "25")), 2025)["rader"]), 1)

    def test_andrade_kolumner_stoppar(self):
        rubrik = list(slutbetyg.KOLUMNER)
        rubrik[9], rubrik[10] = rubrik[10], rubrik[9]
        with self.assertRaises(SystemExit):
            slutbetyg.las(self.csv(rubrik=rubrik), 2025)

    def test_saknad_tabellrubrik_stoppar(self):
        with self.assertRaises(SystemExit):
            slutbetyg.las(csvtext(["Ingen tabell"]), 2025)

    def test_tal_ger_prickkoden(self):
        self.assertEqual(slutbetyg.tal(" 12,5 "), (12.5, None))
        self.assertEqual(slutbetyg.tal(".."), (None, ".."))
        self.assertEqual(slutbetyg.tal(""), (None, None))

    def test_de_sparade_exporterna_ger_datafilerna(self):
        for fil in sorted((ROT / "data" / "slutbetyg").glob("slutbetyg_*.json")):
            data = json.loads(fil.read_text(encoding="utf-8"))
            export = (ROT / "docs" / data["lokalFil"]).read_text(encoding="utf-8")
            ut = slutbetyg.las(export, data["ar"])
            ut["hamtad"] = data["hamtad"]
            self.assertEqual(ut, data, fil.name)


if __name__ == "__main__":
    unittest.main()
