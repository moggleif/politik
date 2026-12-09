"""Stegen i hamta_kandidaturer_historik, ett i taget, med påhittade listor."""

import unittest

from stod import ladda

hist = ladda("hamta_kandidaturer_historik")


def rad(plats, krets="Norra", alder="40"):
    return {"plats": plats, "valkrets": krets, "listnummer": "1", "alder": alder, "kon": "K",
            "uppgift": None, "ort": "", "kandidatnummer": None}


class TestSteg(unittest.TestCase):
    def test_grupperad_behaller_ordningen(self):
        self.assertEqual(hist.grupperad([1, 2, 3, 4], lambda x: x % 2), {1: [1, 3], 0: [2, 4]})

    def test_listans_innehall_sorteras_pa_plats(self):
        kand = [rad(2), rad(1)]
        self.assertEqual(hist.listans_innehall(2014, "M", ("Norra", "1"), kand),
                         ((1, "40", "K", None), (2, "40", "K", None)))

    def test_lucka_i_listan_stannar(self):
        with self.assertRaises(SystemExit):
            hist.listans_innehall(2014, "M", ("Norra", "1"), [rad(1), rad(3)])

    def test_olika_valkretslistor_stannar(self):
        with self.assertRaises(SystemExit):
            hist.partipost(2014, ("M", "1"), [rad(1, "Norra"), rad(1, "Södra", alder="50")])

    def test_kandidatpost_utan_alder(self):
        post = hist.kandidatpost(rad(1, alder=""))
        self.assertEqual((post["alder"], post["ort"], post["namn"]), (None, None, None))


if __name__ == "__main__":
    unittest.main()
