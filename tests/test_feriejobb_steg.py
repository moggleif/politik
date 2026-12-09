"""Feriejobbsbyggets steg ett i taget: numreringen, delarna och kontrollerna."""

import unittest

from stod import ladda

delar = ladda("feriejobb_delar")
kontroll = ladda("feriejobb_kontroll")
sommar = ladda("feriejobb_kontroll_sommarjobb")


def uppgift(ar, matt, varde, kalla="a", **falt):
    """En uppgift; citatet är "<värde> ungdomar" om inget annat anges."""
    return {"ar": ar, "matt": matt, "varde": varde, "kalla": kalla,
            "citat": f"{varde} ungdomar", **falt}


class TestDelar(unittest.TestCase):
    def test_kallorna_numreras_i_forsta_anvandningen(self):
        n = delar.Numrering()
        self.assertEqual([n.nr("b"), n.nr("a"), n.nr("b")], [1, 2, 1])

    def test_ar_utan_uppgift_ar_null_och_olika_tal_markeras(self):
        n = delar.Numrering()
        v = delar.varden([uppgift(2020, "sokande", 10, "a"),
                          uppgift(2020, "sokande", 12, "b")], [2020, 2021], n.nr)
        self.assertIsNone(v["sokande"]["2021"])
        self.assertEqual((v["sokande"]["2020"]["lag"], v["sokande"]["2020"]["hog"],
                          v["sokande"]["2020"]["olika"]), (10, 12, True))

    def test_arsspannet_fyller_luckor(self):
        self.assertEqual(delar.arsspann([{"ar": 2020}, {"ar": 2023}]),
                         [2020, 2021, 2022, 2023])

    def test_noter_laggs_bara_till_nar_de_finns(self):
        noter = delar.Noter([{"ar": 2020, "matt": "platser", "text": "t", "kalla": "x"}],
                            delar.Numrering().nr)
        noter.lagg_till("platser", 2020)
        noter.lagg_till("platser", 2021)
        self.assertEqual(noter.per_matt["platser"], {"2020": [{"text": "t", "kalla": 1}]})

    def test_forvaltning_med_flest_forst(self):
        rader = [{"forvaltning": "A", "ar": 2020, "varde": 1, "kalla": "k"},
                 {"forvaltning": "B", "ar": 2020, "varde": 5, "kalla": "k"}]
        ut = delar.bygg_forvaltningar(rader, delar.Numrering().nr)
        self.assertEqual([r["namn"] for r in ut["rader"]], ["B", "A"])


class TestKontroll(unittest.TestCase):
    KALLOR = {"a": {}}

    def test_samma_kalla_tva_tal_samma_ar_stoppar(self):
        with self.assertRaises(SystemExit):
            kontroll.kontrollera_uppgifter([uppgift(2020, "sokande", 10),
                                            uppgift(2020, "sokande", 11)], self.KALLOR)

    def test_tal_som_inte_star_i_citatet_stoppar(self):
        with self.assertRaises(SystemExit):
            kontroll.kontrollera_uppgift(uppgift(2020, "sokande", 10, citat="tolv"),
                                         self.KALLOR)

    def test_talord_racker(self):
        kontroll.kontrollera_uppgift(uppgift(2020, "sokande", 4, citat="fyra"), self.KALLOR)

    def test_kalla_utan_https_stoppar(self):
        with self.assertRaises(SystemExit):
            kontroll.kontrollera_kalla({"id": "a", "url": "http://x", "original": None,
                                        "namnd": "N", "mote": "2020-01-01"})

    def test_sommarjobbets_falt_ska_sta_i_citatet(self):
        with self.assertRaises(SystemExit):
            sommar.kontrollera_falt("x", {"varde": 3, "behov": 9, "citat": "3 platser"})

    def test_alder_med_kalla_men_utan_citat_stoppar(self):
        with self.assertRaises(SystemExit):
            sommar.kontrollera_grupp({"id": "g", "alder_kalla": "a", "alder_citat": None},
                                     self.KALLOR)


if __name__ == "__main__":
    unittest.main()
