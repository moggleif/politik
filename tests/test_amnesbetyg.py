"""Ämnesbetygen i årskurs 9."""

import unittest

from stod import ladda

build_amnesbetyg = ladda("build_amnesbetyg")


class TestAmnesbetyg(unittest.TestCase):
    """Det fasta ämnesurvalet och dubbelprickningen."""

    def arsfil(self, ar, lasar, rader):
        return {
            "ar": ar, "lasar": lasar, "kommun": "Testköping",
            "niva": "Skolkommun", "rapportTitel": "T", "kalla": "T",
            "kallaUrl": "u", "statistikUrl": "s", "hamtad": "2026-01-01",
            "amnen": rader,
        }

    def rad(self, amne, poang, **falt):
        """En ämnesrad; ae, antal, flickor och pojkar som nyckelord."""
        return {
            "amne": amne, "huvudman": "Samtliga",
            "markor": ".." if poang is None else None,
            "antal": falt.get("antal", 100), "antalFlickor": None, "antalPojkar": None,
            "betygspoang": poang, "andelAE": falt.get("ae"),
            "betygspoangFlickor": falt.get("flickor"), "andelAEFlickor": None,
            "betygspoangPojkar": falt.get("pojkar"), "andelAEPojkar": None,
        }

    def setUp(self):
        # Matematik finns båda åren, Slöjd bara det första:
        # bara Matematik hör till kärnurvalet.
        self.ut = build_amnesbetyg.bygg([
            self.arsfil(2024, "2023/24", [
                self.rad("Matematik", 12.0, ae=90.0, flickor=13.0, pojkar=11.0),
                self.rad("Slöjd", 16.0, ae=100.0),
            ]),
            self.arsfil(2025, "2024/25", [
                self.rad("Matematik", 14.0, ae=94.0),
                self.rad("Slöjd", None, ae=None),
            ]),
        ])
        self.amnen = {a["namn"]: a for a in self.ut["amnen"]}

    def test_karnamnen_ar_de_som_finns_alla_ar(self):
        self.assertEqual(self.ut["karnamnen"], ["Matematik"])

    def test_arssnittet_raknas_bara_over_karnamnen(self):
        """Slöjd (16,0) får inte lyfta 2024 – annars driver
        sammansättningen serien i stället för betygen."""
        s = {r["ar"]: r for r in self.ut["sammanfattning"]}
        self.assertEqual(s[2024]["betygspoang"], 12.0)
        self.assertEqual(s[2025]["betygspoang"], 14.0)

    def test_dubbelprickat_ar_ger_inget_varde(self):
        slojd = self.amnen["Slöjd"]
        self.assertIsNone(slojd["varden"][2025]["betygspoang"])
        self.assertTrue(slojd["varden"][2025]["dolt"])
        self.assertEqual(slojd["arMedPoang"], 1)
        self.assertIsNone(slojd["forandring"])  # går inte att mäta på ett år

    def test_forandring_over_hela_serien(self):
        self.assertEqual(self.amnen["Matematik"]["forandring"], 2.0)

    def test_konsskillnad_kraver_bada_talen(self):
        m = self.amnen["Matematik"]["varden"]
        self.assertEqual(m[2024]["konsskillnad"], 2.0)   # 13,0 - 11,0
        self.assertIsNone(m[2025]["konsskillnad"])       # kön saknas 2025
