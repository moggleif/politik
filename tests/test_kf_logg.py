"""hamta_kf_logg.logg: ledamöterna ur fullmäktiges närvarologg, i båda
formaten, med påhittade stycken där facit går att läsa av för hand."""

import unittest

from stod import ladda

kf_logg = ladda("hamta_kf_logg")

GAMMAL = """Närvarolista
Ledamot | Logg
Eva Ek (M) 18:00
* Lars Lind (FP) 18:00
Per Ås (S) ersätter Anna Berg
Närvarologg (-) 18:00
Ersättare | Logg
Kim Bo (C) 18:00
Ledamot
Logg
Olle Ny (KD)
§ 1 Upprop
Sara Sist (V)
"""

NY = """Inledning
Närvarologg för ledamöter
1 Eva Ek (M) närvarande
2 Lars Lind (FP) närvarande
62 Utanför Listan (S) närvarande
"""


class TestLogg(unittest.TestCase):
    def test_gammalt_format_med_flera_loggtabeller(self):
        self.assertEqual(kf_logg.logg(GAMMAL), [
            {"namn": "Eva Ek", "parti": "M"},
            {"namn": "Lars Lind", "parti": "L"},
            {"namn": "Olle Ny", "parti": "KD"},
        ])

    def test_ersattare_och_narvarorader_raknas_inte(self):
        namn = [p["namn"] for p in kf_logg.logg(GAMMAL)]
        self.assertNotIn("Per Ås", namn)
        self.assertNotIn("Kim Bo", namn)
        self.assertNotIn("Sara Sist", namn)

    def test_nytt_format_med_lopnummer_till_61(self):
        self.assertEqual(kf_logg.logg(NY), [{"namn": "Eva Ek", "parti": "M"},
                                            {"namn": "Lars Lind", "parti": "L"}])

    def test_utan_logg_blir_listan_tom(self):
        self.assertEqual(kf_logg.logg("Protokoll utan närvaro"), [])


if __name__ == "__main__":
    unittest.main()
