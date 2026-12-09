"""Stegen i build_rodalinjer.py var för sig: kontrollerna och matrisens delar."""

import unittest

from stod import ladda

kontroll = ladda("rodalinjer_kontroll")
rodalinjer = ladda("build_rodalinjer")


def besked(**andrat):
    return {"parti": "s", "om": "m", "fraga": "regera", "svar": "nej",
            "kallor": ["a"], **andrat}


class TestKontrollerna(unittest.TestCase):
    def test_besked_fel_i_ordning(self):
        self.assertIsNone(kontroll.besked_fel(besked()))
        self.assertEqual(kontroll.besked_fel(besked(parti="x", fraga="z")), "okänt parti")
        self.assertEqual(kontroll.besked_fel(besked(om="s")),
                         "ett parti kan inte svara om sig självt")
        self.assertEqual(kontroll.besked_fel(besked(fraga="z")), "okänd fråga")
        self.assertEqual(kontroll.besked_fel(besked(svar="kanske")),
                         "svaret ska vara ja, nej eller oklart")

    def test_oanvand_kalla_stoppar(self):
        with self.assertRaisesRegex(SystemExit, "Källan b används inte"):
            kontroll.kontrollera_anvanda({"besked": [besked()]}, {"a": {}, "b": {}})

    def test_motsagelse_stoppar(self):
        sedda = {("s", "m", "regera"): besked(svar="ja"),
                 ("s", "m", "samarbeta"): besked(fraga="samarbeta")}
        with self.assertRaisesRegex(SystemExit, "ja till att regera men nej"):
            kontroll.kontrollera_motsagelser(sedda)


class TestMatrisen(unittest.TestCase):
    def test_rutor_utan_egna_partiet(self):
        rutor = rodalinjer.rutor()
        antal = len(kontroll.KODER)
        self.assertEqual(len(rutor), len(kontroll.FRAGEKODER) * antal * (antal - 1))
        self.assertEqual(rutor[0], ("v", "s", "regera"))

    def test_cell_numrerar_kallor_i_forsta_anvandning(self):
        nummer = {"x": 1}
        c = rodalinjer.cell(("s", "m", "regera"), besked(kallor=["a", "x"]), nummer)
        self.assertEqual(c["kallor"], [2, 1])
        self.assertIsNone(c["not"])

    def test_cell_utan_besked_ar_oklart(self):
        c = rodalinjer.cell(("s", "m", "regera"), None, {})
        self.assertEqual((c["svar"], c["kallor"]), ("oklart", []))

    def test_rakna(self):
        celler = [{"fraga": "regera", "svar": "ja"}, {"fraga": "regera", "svar": "ja"}]
        self.assertEqual(rodalinjer.rakna(celler)["regera"],
                         {"ja": 2, "nej": 0, "oklart": 0})


if __name__ == "__main__":
    unittest.main()
