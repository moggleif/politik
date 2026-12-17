"""Kursbetygen mot de riktiga filerna: ombyggnaden och nämndens egna tal."""

import json
import unittest

from stod import ROT, ladda

bygg_kursbetyg = ladda("bygg_kursbetyg")
NAMNDEN = json.loads((ROT / "tests" / "fixtures" / "kursbetyg_namnden.json")
                     .read_text(encoding="utf-8"))


def las(vag):
    return json.loads((ROT / vag).read_text(encoding="utf-8"))


def kommunal(ar, program):
    rader = las(f"data/kursbetyg/kursbetyg_{ar}.json")["rader"]
    return next(r for r in rader if r["huvudman"] == "Kommunal" and r["program"] == program)


class TestKursbetygFiler(unittest.TestCase):

    def test_datafilen_gar_att_bygga_om(self):
        filer = sorted((ROT / "data" / "kursbetyg").glob("kursbetyg_*.json"))
        ombyggd = bygg_kursbetyg.bygg([json.loads(f.read_text(encoding="utf-8")) for f in filer],
                                      las("docs/data-amnesbetyg.json"))
        self.assertEqual(json.loads(json.dumps(ombyggd)), las("docs/data-kursbetyg.json"))

    def avvikelser(self, ar):
        ut = []
        for program, varden in NAMNDEN["ar"][ar]["rader"].items():
            andelar = kommunal(ar, program)["andelar"]
            for kurs, namnden in zip(NAMNDEN["kurser"], varden):
                skolverket = andelar[kurs]
                if namnden is not None and skolverket is not None and namnden != skolverket:
                    ut.append(abs(namnden - skolverket))
        return ut

    def test_namndens_programgrupper_ar_skolverkets_2024_och_2026(self):
        """Huvudmannarapporterna 2024 och 2026 återger Skolverkets tal för
        kommunala skolor exakt, rad för rad i programgrupperna."""
        for ar in ("2024", "2026"):
            with self.subTest(ar=ar):
                self.assertEqual(self.avvikelser(ar), [])

    def test_rapporten_2025_skiljer_hogst_en_dryg_procentenhet(self):
        """2025 års rapport skiljer sig i 12 värden, som mest 1,1 enheter
        (Samhällskunskap 1, alla nationella program). Sidan säger det."""
        avv = self.avvikelser("2025")
        self.assertEqual(len(avv), 12)
        self.assertAlmostEqual(max(avv), 1.1, places=6)


if __name__ == "__main__":
    unittest.main()
