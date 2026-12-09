"""Fullmäktigebyggets steg ett i taget: källorna, åren och partierna."""

import unittest

from stod import ladda

moten_modul = ladda("fullmaktige_moten")
ar_modul = ladda("fullmaktige_ar")
inlagg = ladda("fullmaktige_inlagg")


def sandning(titel, url="https://qcnl.tv/p/A", kapitel=()):
    return {"titel": titel, "url": url, "sekunder": 3600.4, "kapitel": list(kapitel)}


def video(titel, datumtext, langd="1:00:00", visningar=10):
    return {"id": "x", "titel": titel, "datumtext": datumtext,
            "langd": langd, "visningar": visningar}


class TestKallorna(unittest.TestCase):
    def test_mote_som_bara_finns_pa_youtube(self):
        moten = moten_modul.Moten()
        moten_modul.las_youtube(moten, {"videor": [
            video("Kommunfullmäktige 8 februari 2022", "Streamades live 8 feb. 2022")]})
        [m] = moten.lista()
        self.assertIsNone(m["screen9"])
        self.assertIsNone(m["kommunlank"])
        self.assertEqual((m["plattform"], m["sekunder"]), ("YouTube", 3600))
        self.assertEqual(moten.anmarkningar, [])

    def test_mote_som_bara_finns_pa_kommunens_sida_saknar_inspelning(self):
        moten = moten_modul.Moten()
        moten_modul.las_kommunlankar(moten, {"lankar": [
            {"rubrik": "2026", "text": "3 mars", "url": "u"}]}, {"u": "2026-03-04"})
        m = moten.per_datum["2026-03-03"]
        self.assertEqual(m["kommunlank"]["lederTill"], "2026-03-04")
        self.assertEqual(moten.anmarkningar, [{"datum": "2026-03-03", "slag": "kommunlank",
                                               "lederTill": "2026-03-04"}])

    def test_screen9_ger_datumet_per_adress(self):
        moten = moten_modul.Moten()
        per_url = moten_modul.las_screen9(moten, {"sandningar": [
            sandning("Kommunfullmäktige 11 augusti 2026")]})
        self.assertEqual(per_url, {"https://qcnl.tv/p/A": "2026-08-11"})
        self.assertEqual(moten.lista()[0]["plattform"], "Screen9")

    def test_youtube_utan_sandningsdatum_stoppar(self):
        with self.assertRaises(SystemExit):
            moten_modul.youtube_datum(video("Kommunfullmäktige 8 februari 2022", "igår"))


class TestAren(unittest.TestCase):
    def test_ar_utan_inspelning_har_null_i_stallet_for_noll(self):
        [a] = ar_modul.ar_for_ar([{"ar": 2020, "datum": "2020-01-01", "sekunder": None,
                                   "youtube": None, "screen9": None}])
        self.assertEqual((a["moten"], a["inspelade"]), (1, 0))
        self.assertIsNone(a["sekunder"])
        self.assertIsNone(a["snittVisningar"])

    def test_medel_avrundas(self):
        self.assertEqual(ar_modul.medel([1, 2]), 2)
        self.assertIsNone(ar_modul.medel([]))


class TestPartier(unittest.TestCase):
    def test_ar_utan_inlagg_kommer_inte_med(self):
        p = inlagg.partier([
            sandning("Kommunfullmäktige 1 mars 2024"),
            sandning("Kommunfullmäktige 1 mars 2025", kapitel=[
                {"niva": 1, "titel": "A (M)", "start": 0},
                {"niva": 1, "titel": "B (S) - Replik", "start": 1}])])
        self.assertEqual(p["ar"], [2025])
        self.assertEqual([r["parti"] for r in p["totalt"]], ["M", "S"])
        self.assertEqual(p["perAr"]["2025"][1]["repliker"], 1)


if __name__ == "__main__":
    unittest.main()
