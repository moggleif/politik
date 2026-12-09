"""extrahera_utbud: rubriker, tal och namn tolkas, och de sparade sidorna
ger dagens rader i data/utbud/ för alla tre former av handlingen."""

import importlib.util
import json
import unittest

from pdfsida import Pdf, Sida, las
from stod import ROT, ladda

if importlib.util.find_spec("pdfplumber") is None:
    raise unittest.SkipTest("pdfplumber saknas; se requirements.txt")

utbud = ladda("extrahera_utbud")
celler = ladda("utbud_celler")
bilaga = ladda("utbud_bilaga")
ARANAS, ELOF = "Aranäsgymnasiet", "Elof Lindälvs gymnasium"


class TestCellerna(unittest.TestCase):
    def test_skolan_kanns_igen_pa_sitt_ord_men_inte_i_ett_program(self):
        self.assertEqual(celler.skolan("ELOF LINDÄLV GYMNASIUM"), ELOF)
        self.assertEqual(celler.skolan("Aranäsgymnasiet 2024"), ARANAS)
        self.assertIsNone(celler.skolan("Estetiska programmet, Aranäs"))
        self.assertIsNone(celler.skolan("Antal platser"))

    def test_heltal_bara_for_hela_tal(self):
        self.assertEqual(celler.heltal(" 32 "), 32)
        self.assertIsNone(celler.heltal(""))
        self.assertIsNone(celler.heltal("3,5"))
        self.assertIsNone(celler.heltal("–"))

    def test_talkolumnerna_ar_de_som_bar_tal_efter_rubriken(self):
        rader = [["Program", "2024", ""], ["EK", "30", ""], ["NA", "", "4"]]
        self.assertEqual(celler.talkolumner(rader, 1), [1, 2])
        self.assertEqual(celler.talkolumner(rader, 2), [2])

    def test_namnet_ar_cellerna_till_vanster_om_talen(self):
        self.assertEqual(celler.namnet(["Bygg- och", "", "anläggning", "30"], 3),
                         "Bygg- och anläggning")

    def test_lasaret_ur_rubriken(self):
        self.assertEqual(utbud.lasaret("Utbud läsår 2026/2027"), "2026/2027")
        self.assertEqual(utbud.lasaret("2026 – 2027"), "2026/2027")
        self.assertIsNone(utbud.lasaret("Utbud"))


class TestBilagansRubrik(unittest.TestCase):
    BLOCK = [
        ["ARANÄSGYMNASIET", "", "", "", "", ""],
        ["", "Organisation", "ÅK 1 elever", "Planerad", "Sökbart", "Sökbart"],
        ["", "läsår 24/25", "oktober 2024", "organisation 25/26",
         "programinriktat val", "yrkesintroduktion"],
    ]

    def test_rubrikrader_kanns_igen_pa_sina_ord(self):
        self.assertTrue(bilaga.ar_rubrikrad(["", "IM"]))
        self.assertTrue(bilaga.ar_rubrikrad(["Organisation läsår 24/25"]))
        self.assertFalse(bilaga.ar_rubrikrad(["Ekonomiprogrammet", "30"]))

    def test_skola_kolumner_och_lasar_ur_blocket(self):
        lasar = {}
        skola, plats = bilaga.tolka_rubrik(self.BLOCK, lasar)
        self.assertEqual(skola, ARANAS)
        self.assertEqual(plats, {"innevarande": 1, "elever": 2, "planerad": 3,
                                 "imv": 4, "imy": 5})
        self.assertEqual(lasar, {"innevarande": "2024/2025", "planerad": "2025/2026"})

    def test_lopande_text_ar_inget_tabellhuvud(self):
        block = [["Organisationen ändras", "från 23 oktober"]] * 3
        self.assertEqual(bilaga.tolka_rubrik(block, {}), (None, None))
        self.assertEqual(bilaga.tolka_rubrik(self.BLOCK[:2], {}), (None, None))


class TestListan(unittest.TestCase):
    def test_punktlistan_per_skola_och_niu_raknas_inte(self):
        text = ("Utbudsplanering inför läsåret 27/28 vid Aranäsgymnasiet:\n"
                "• 1. El- och energiprogrammet: 60 platser. Utökning.\n"
                "Utbudsplanering inför läsåret 27/28 NIU:\n"
                "• Fotboll: 20 platser\n"
                "Utbudsplanering inför läsåret 27/28 vid Elof Lindälvs gymnasium:\n"
                "• Ekonomiprogrammet: 160 platser\n")
        rader, form = utbud.las_lista_2026(Pdf([Sida(text=text)]))
        self.assertEqual(form, "lista-2026")
        self.assertEqual([(r["skola"], r["utbildning"], r["platser"]) for r in rader],
                         [(ARANAS, "El- och energiprogrammet", 60),
                          (ELOF, "Ekonomiprogrammet", 160)])


class TestValdKolumn(unittest.TestCase):
    RAD = {"skola": ARANAS, "utbildning": "EK", "innevarande": 30, "planerad": 32,
           "elever": 28, "varavPrograminriktatVal": 4, "varavYrkesintroduktion": 2}

    def test_planerad_tar_im_kolumnerna_men_inte_eleverna(self):
        self.assertEqual(bilaga.vald_kolumn([self.RAD], "planerad"), [{
            "skola": ARANAS, "utbildning": "EK", "platser": 32,
            "varavPrograminriktatVal": 4, "varavYrkesintroduktion": 2, "elever": None}])

    def test_innevarande_tar_eleverna_men_inte_im_kolumnerna(self):
        self.assertEqual(bilaga.vald_kolumn([self.RAD], "innevarande"), [{
            "skola": ARANAS, "utbildning": "EK", "platser": 30,
            "varavPrograminriktatVal": None, "varavYrkesintroduktion": None, "elever": 28}])


class TestSparadeSidor(unittest.TestCase):
    """En sida per form, sparad med tests/pdfsida.py, ger raderna i data/utbud/."""

    def stam_av(self, rader, ar):
        fil = ROT / "data" / "utbud" / f"utbud_{ar}.json"
        data = {(r["skola"], r["utbildning"]): r
                for r in json.loads(fil.read_text(encoding="utf-8"))["utbildningar"]}
        self.assertGreater(len(rader), 5)
        for r in rader:
            self.assertEqual(r, data[(r["skola"], r["utbildning"])])

    def test_bilaga_2024_ger_bada_lasaren(self):
        rader, form, lasar = utbud.las_bilaga_2024(Pdf([las("utbud-bilaga-2024")]))
        self.assertEqual(form, "bilaga-2024")
        self.assertEqual(lasar, {"innevarande": "2024/2025", "planerad": "2025/2026"})
        self.stam_av(bilaga.vald_kolumn(rader, "innevarande"), 2024)
        self.stam_av(bilaga.vald_kolumn(rader, "planerad"), 2025)

    def test_tabell_2025(self):
        rader, form = utbud.las_tabell_2025(Pdf([las("utbud-tabell-2025")]))
        self.assertEqual(form, "tabell-2025")
        self.stam_av(rader, 2026)

    def test_lista_2026(self):
        rader, _ = utbud.las_lista_2026(Pdf([las("utbud-lista-2026")]))
        self.stam_av(rader, 2027)


if __name__ == "__main__":
    unittest.main()
