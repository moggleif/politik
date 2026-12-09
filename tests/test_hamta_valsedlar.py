"""hamta_valsedlar: Valmyndighetens kandidatlistor granskade och förenklade."""

import unittest

from stod import ladda

valsedlar = ladda("hamta_valsedlar")


def rad(ordning, namn="Namn"):
    return {"ordning": str(ordning), "namn": namn, "samtycke": True, "uppgift": "50 år"}


def fil(*rader, nyckel="KF_1384", valsedlar_=None):
    sedel = {"listnamn": "Kungsbacka", "listnummer": "11", "rader": list(rader)}
    tom = {"kod": "99", "namn": "Utan lista", "valsedlar": []}
    return {"fileKey": nyckel, "partier": [
        {"kod": "1", "namn": "Moderaterna",
         "valsedlar": [sedel] if valsedlar_ is None else valsedlar_}, tom]}


class TestGranska(unittest.TestCase):
    def test_raderna_sorteras_numeriskt(self):
        data = fil(*(rad(n) for n in (1, 10, 11, 2, 3, 4, 5, 6, 7, 8, 9)))
        valsedlar.granska(2022, data, "KF_1384")
        ordning = [r["ordning"] for r in data["partier"][0]["valsedlar"][0]["rader"]]
        self.assertEqual(ordning, [str(n) for n in range(1, 12)])

    def test_fel_filnyckel_avbryter(self):
        with self.assertRaises(SystemExit):
            valsedlar.granska(2022, fil(rad(1), nyckel="KF_1380"), "KF_1384")

    def test_hopp_i_listplatserna_avbryter(self):
        with self.assertRaises(SystemExit):
            valsedlar.granska(2022, fil(rad(1), rad(3)), "KF_1384")

    def test_dubbletter_avbryter(self):
        with self.assertRaises(SystemExit):
            valsedlar.granska(2022, fil(rad(1), rad(1)), "KF_1384")

    def test_tomt_namn_avbryter(self):
        with self.assertRaises(SystemExit):
            valsedlar.granska(2022, fil(rad(1, namn="  ")), "KF_1384")


class TestForenkla(unittest.TestCase):
    def test_partier_utan_valsedel_sparas_inte(self):
        ut = valsedlar.forenkla(2026, fil(rad(1, namn="A"), rad(2, namn="B")))
        self.assertEqual((ut["val"], ut["valtyp"], ut["kommun"]), (2026, "KF", "1384"))
        self.assertTrue(ut["kalla"].endswith("val2026/valdata/partier/kandidatur_KF_1384.json"))
        [parti] = ut["partier"]
        [lista] = parti["listor"]
        self.assertEqual((parti["namn"], lista["listnummer"]), ("Moderaterna", "11"))
        self.assertEqual(lista["kandidater"][1],
                         {"plats": 2, "namn": "B", "samtycke": True, "uppgift": "50 år"})


if __name__ == "__main__":
    unittest.main()
