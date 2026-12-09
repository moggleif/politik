"""rodalinjer_kontroll.kontrollera: källorna som stoppar bygget, och att ett
regera-ja går igenom när samarbetet är ja eller saknas."""

import unittest

from stod import ladda

rodalinjer = ladda("rodalinjer_kontroll")


def kalla(id_="a", **falt):
    return dict({"id": id_, "url": "https://a.se", "datum": "2026-01-01"}, **falt)


def besked(fraga="regera", svar="ja", om="v"):
    return {"parti": "c", "om": om, "fraga": fraga, "svar": svar, "kallor": ["a"]}


class TestKallorna(unittest.TestCase):
    def test_kallor_som_inte_haller(self):
        for kallor in ([kalla(), kalla()], [kalla(url="http://a.se")], [kalla(url=None)],
                       [kalla(datum="2026-1-1")], [kalla(), kalla("b")]):
            with self.subTest(kallor=kallor), self.assertRaises(SystemExit):
                rodalinjer.kontrollera({"kallor": kallor, "besked": [besked()]})

    def test_datum_far_saknas(self):
        kallor, _ = rodalinjer.kontrollera({"kallor": [kalla(datum=None)], "besked": [besked()]})
        self.assertEqual(list(kallor), ["a"])


class TestRegeraOchSamarbeta(unittest.TestCase):
    def kontrollera(self, *besked_):
        return rodalinjer.kontrollera({"kallor": [kalla()], "besked": list(besked_)})[1]

    def test_regera_ja_utan_samarbetsbesked(self):
        self.assertEqual(list(self.kontrollera(besked())), [("c", "v", "regera")])

    def test_regera_ja_och_samarbeta_ja(self):
        self.assertEqual(len(self.kontrollera(besked(), besked("samarbeta"))), 2)

    def test_regera_nej_och_samarbeta_nej(self):
        self.assertEqual(len(self.kontrollera(besked(svar="nej"), besked("samarbeta", "nej"))), 2)

    def test_regera_ja_om_ett_parti_och_samarbeta_nej_om_ett_annat(self):
        self.assertEqual(len(self.kontrollera(besked(), besked("samarbeta", "nej", om="m"))), 2)


if __name__ == "__main__":
    unittest.main()
