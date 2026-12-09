"""Stegen i hämtskripten för protokoll, uppdrag och inspelningar, ett i
taget, med påhittade indata där facit går att läsa av för hand."""

import re
import unittest

from stod import ladda

kf_logg = ladda("hamta_kf_logg")
kf_val = ladda("hamta_kf_val")
narvaro = ladda("hamta_narvaro")
ersattare = ladda("hamta_kf_ersattare")
fullmaktige = ladda("hamta_fullmaktige")
uppdrag = ladda("hamta_uppdrag")
sida = ladda("uppdrag_sida")

IX = {"Kommun": 1, "Partiförkortning": 2, "Kandidatnummer ersättare": 3,
      "Namn ersättare": 4, "Ersättarordning": 5, "Personvald ersättare": 6}


class TestKfLogg(unittest.TestCase):
    def test_rad_med_ledamot(self):
        self.assertEqual(kf_logg.ur_rad("* Eva Ek (FP) 18:00"), {"namn": "Eva Ek", "parti": "L"})

    def test_ersattare_och_rubriker_ar_inga_ledamoter(self):
        self.assertIsNone(kf_logg.ur_rad("Per Ås (S) ersätter Anna Berg"))
        self.assertIsNone(kf_logg.ur_rad("Närvarologg (-) 18:00"))
        self.assertIsNone(kf_logg.ur_rad("Ingen parentes"))

    def test_numrerad_logg_stannar_vid_61(self):
        text = "Närvarologg för ledamöter\n61 Eva Ek (M)\n62 Per Ås (S)\n"
        self.assertEqual(kf_logg.numrerad_logg(text), [{"namn": "Eva Ek", "parti": "M"}])

    def test_utan_numrerad_logg(self):
        self.assertEqual(kf_logg.numrerad_logg("1 Eva Ek (M)"), [])


class TestKfVal(unittest.TestCase):
    def test_tid_efter_rubriken(self):
        self.assertTrue(kf_val.ar_tid(", från bolagsstämman"))
        self.assertTrue(kf_val.ar_tid("2015–2018"))
        self.assertFalse(kf_val.ar_tid("Eva Ek (M)"))

    def test_rollrubrik_bara_som_helt_ord(self):
        self.assertEqual(kf_val.rollrubrik("Styrelseledamot Eva Ek"), ("Styrelseledamot", "styrelseledamot"))
        self.assertIsNone(kf_val.rollrubrik("Styrelseledamotens"))

    def test_brus(self):
        self.assertTrue(kf_val.ar_brus(""))
        self.assertTrue(kf_val.ar_brus("Sida 3"))
        self.assertTrue(kf_val.ar_brus("Listan fortsätter"))
        self.assertFalse(kf_val.ar_brus("Eva Ek (M)"))


class TestNarvaro(unittest.TestCase):
    def test_titel_normaliseras(self):
        self.assertEqual(narvaro.titel_och_rest(", förste vice ordförande x", ""), ("1:e vice ordförande", " x"))

    def test_titel_bruten_over_tva_rader(self):
        self.assertEqual(narvaro.titel_och_rest(", 2:e vice", "ordförande"), ("2:e vice ordförande", ""))
        self.assertEqual(narvaro.titel_och_rest(", 2:e vice", "Per Ås (S)"), (None, ", 2:e vice"))

    def test_ersattare_i_andra_kolumnen(self):
        rad = "Eva Ek (M) Per Ås (S) ersätter Anna Berg"
        self.assertEqual([p["namn"] for p in narvaro.ersattare_i_andra_kolumnen(" Per Ås (S) ersätter Anna", rad)],
                         ["Per Ås"])

    def test_motespost_utan_narvarolista(self):
        self.assertIsNone(narvaro.motespost("u", "2022-01-01", "Inget här"))


class TestKfErsattare(unittest.TestCase):
    def test_ersattarrad(self):
        rad = ["KF", "Kungsbacka", "FP", "12", " Eva Ek ", "1", "Ja"]
        self.assertEqual(ersattare.ersattarrad(rad, IX), ("L", "12", "Eva Ek"))

    def test_andra_val_kommuner_och_tomma_namn_hoppas_over(self):
        self.assertIsNone(ersattare.ersattarrad(["RF", "Kungsbacka", "M", "1", "Eva", "1", "Ja"], IX))
        self.assertIsNone(ersattare.ersattarrad(["KF", "Varberg", "M", "1", "Eva", "1", "Ja"], IX))
        self.assertIsNone(ersattare.ersattarrad(["KF", "Kungsbacka", "M", "1", " ", "1", "Ja"], IX))
        self.assertIsNone(ersattare.ersattarrad(["KF", "Kungsbacka"], IX))


class TestFullmaktige(unittest.TestCase):
    def test_lankar_bara_under_arsrubrik(self):
        html = ('<a href="https://qcnl.tv/p/A">överst</a><h2>2025</h2>'
                '<a href="https://qcnl.tv/p/B">3 mars</a><a href="https://annat.se/x">x</a>')
        self.assertEqual(list(fullmaktige.lankar_under_ar(html)),
                         [{"rubrik": "2025", "text": "3 mars", "url": "https://qcnl.tv/p/B"}])

    def test_kommunsida_utan_spellista_stoppar(self):
        with self.assertRaises(SystemExit):
            fullmaktige.kontrollera_kommunsidan("", [{"rubrik": "2025", "text": "", "url": ""}])


class TestUppdrag(unittest.TestCase):
    def test_sidans_tabell_med_lankar(self):
        s = sida.tolka('<h2>Ledamöter</h2><table id="t"><tr><th>Namn</th></tr>'
                       '<tr><td><a href="/person/1">Eva  Ek</a></td></tr></table>')
        self.assertEqual(s.rubriker, [("h2", "Ledamöter")])
        self.assertEqual(s.tabeller, [{"rubrik": "Ledamöter", "id": "t",
                                       "rader": [[("Namn", None)], [("Eva Ek", "/person/1")]]}])

    def test_uppdragsrad(self):
        pid = "0" * 8 + "-0000-0000-0000-" + "0" * 12
        rad = [("Ek", f"/person/{pid}"), ("Eva", None), ("", None), ("Ledamot", None), ("3", None)]
        self.assertEqual(uppdrag.uppdragsrad(rad), {
            "person_id": pid, "efternamn": "Ek", "fornamn": "Eva", "parti": None, "parti_id": None,
            "uppdrag": "Ledamot", "ordningsnummer": 3})

    def test_fel_antal_rader_stoppar(self):
        tabell = {"rader": [[(k, None) for k in uppdrag.ORG_KOLUMNER]]}
        with self.assertRaises(SystemExit):
            uppdrag.uppdragsrader(tabell, re.search(r"(\d)", "1"))


if __name__ == "__main__":
    unittest.main()
