"""hamta_amnesbetyg och hamta_kostnader: Kungsbackas rader ur Skolverkets
export, kolumnerna på sina rubriker och prickningen bevarad."""

import unittest
from unittest import mock

from stod import csvtext, ladda

amnesbetyg = ladda("hamta_amnesbetyg")
kostnader = ladda("hamta_kostnader")


def amnesrad(amne, poang, kommun="Kungsbacka"):
    return [kommun, "1384", "Hallands län", "13", "Samtliga", amne,
            "1 000", "490", "510", poang, "95,0", "14,0", "96,0", "13,0", "94,0"]


class TestAmnesbetyg(unittest.TestCase):
    def lasa(self, *rader):
        text = csvtext(["Valt läsår: 2024/25"], *rader)
        with mock.patch.object(amnesbetyg.skolverket, "hamta_csv", return_value=text):
            return amnesbetyg.lasa_ar(2025)

    def test_kommunens_rader_med_talen(self):
        ut = self.lasa(amnesrad("Matematik", "12,6"), amnesrad("Matematik", "13,0", "Varberg"))
        self.assertEqual(ut["lasar"], "2024/25")
        [rad] = ut["amnen"]
        self.assertEqual((rad["amne"], rad["antal"], rad["betygspoang"], rad["markor"]),
                         ("Matematik", 1000, 12.6, None))

    def test_prickningen_bevaras_som_markor(self):
        ut = self.lasa(amnesrad("Modersmål", ".."), amnesrad("Slöjd", "."))
        self.assertEqual([(a["betygspoang"], a["markor"]) for a in ut["amnen"]],
                         [(None, ".."), (None, ".")])

    def test_ar_utan_rader_ger_none(self):
        self.assertIsNone(self.lasa(["Ingen statistik"]))


RUBRIK = ["Kommun", "Kommunkod", "Typ av huvudman", "Genomsnittligt elevantal",
          "Totalt", "Undervisning", "Totalt per elev", "Undervisning per elev",
          "Lokaler per elev", "Måltider per elev", "Lärverktyg per elev",
          "Elevvård per elev", "Övrigt per elev"]


def kostnadsrad(huvudman, totalt="120 000"):
    return ["Kungsbacka", "1384", huvudman, "10 000", "1 200 000", "600 000",
            totalt, "60 000", "20 000", "5 000", "3 000", "4 000", "28 000"]


class TestKostnader(unittest.TestCase):
    def test_gamla_namnet_pa_elevhalsan_godtas(self):
        index = kostnader.kolumnindex(RUBRIK)
        self.assertEqual(index["elevhalsaPerElev"], 11)
        self.assertEqual(index["totaltPerElev"], 6)

    def test_saknad_kolumn_stoppar(self):
        with self.assertRaises(SystemExit):
            kostnader.kolumnindex([r for r in RUBRIK if r != "Lokaler per elev"])

    def lasa(self, *rader):
        text = csvtext(["Grundskola – Kostnader"], RUBRIK, *rader)
        with mock.patch.object(kostnader.skolverket, "hamta_csv", return_value=text):
            return kostnader.lasa_ar(2024)

    def test_bara_kommunal_huvudman_las(self):
        ut = self.lasa(kostnadsrad("Enskild", "99 000"), kostnadsrad("Kommunal"))
        k = ut["kostnader"]
        self.assertEqual((k["huvudman"], k["totaltPerElev"], k["elevhalsaPerElev"]),
                         ("Kommunal", 120000, 4000))

    def test_prickat_tal_blir_none(self):
        self.assertIsNone(self.lasa(kostnadsrad("Kommunal", ".."))["kostnader"]["totaltPerElev"])

    def test_ar_utan_kommunens_rad_ger_none(self):
        self.assertIsNone(self.lasa(kostnadsrad("Enskild")))


if __name__ == "__main__":
    unittest.main()
