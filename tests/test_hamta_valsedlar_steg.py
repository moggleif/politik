"""granska_sedel i hamta_valsedlar, med påhittade valsedlar."""

import unittest

from stod import ladda

valsedlar = ladda("hamta_valsedlar")
PARTI = {"namn": "M"}


def sedel(*rader):
    return {"listnummer": "1", "rader": [{"ordning": o, "namn": n} for o, n in rader]}


class TestGranskaSedel(unittest.TestCase):
    def test_raderna_sorteras_numeriskt(self):
        s = sedel(("1", "A"), ("10", "J"), *((str(i), "X") for i in range(2, 10)))
        valsedlar.granska_sedel(2022, PARTI, s)
        self.assertEqual([r["ordning"] for r in s["rader"]], [str(i) for i in range(1, 11)])

    def test_lucka_stannar(self):
        with self.assertRaises(SystemExit):
            valsedlar.granska_sedel(2022, PARTI, sedel(("1", "A"), ("3", "C")))

    def test_kandidat_utan_namn_stannar(self):
        with self.assertRaises(SystemExit):
            valsedlar.granska_sedel(2022, PARTI, sedel(("1", "A"), ("2", " ")))


if __name__ == "__main__":
    unittest.main()
