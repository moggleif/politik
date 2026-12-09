"""Efter valet-byggets steg ett i taget: uppdragen, kandidaterna och partiet."""

import unittest

from stod import ladda

uppdrag = ladda("efter_valet_uppdrag")
kandidat = ladda("efter_valet_kandidat")
parti = ladda("efter_valet_parti")


def u(organ, roll, forsta=True):
    return {"organ": organ, "roll": roll, "kalla": {"fran_forsta_motet": forsta}}


class TestUppdrag(unittest.TestCase):
    def test_niva_ledamot_vinner_over_ersattare(self):
        lista = [u(uppdrag.KS, "ersättare"), u(uppdrag.KS, "ordförande")]
        self.assertEqual(uppdrag.niva(lista, uppdrag.KS), "ledamot")
        self.assertEqual(uppdrag.niva([u(uppdrag.KS, "ersättare")], uppdrag.KS), "ersättare")
        self.assertIsNone(uppdrag.niva(lista, uppdrag.KSAU))

    def test_samma_organ_slas_ihop_och_behaller_ordningen(self):
        rader = uppdrag.unika([{"organ": "X", "senare": True},
                               {"organ": "X", "ordning": "1:e", "senare": False}])
        self.assertEqual(rader, [{"organ": "X", "senare": False, "ordning": "1:e"}])

    def test_plats_utan_uppdrag_far_tomma_listor(self):
        a = uppdrag.uppdrag_for({}, ("M", 1))
        b = uppdrag.uppdrag_for({}, ("M", 2))
        self.assertEqual(a, {"ks": None, "ksau": None, "ordforande": [], "vice": []})
        self.assertIsNot(a["vice"], b["vice"])


class TestKandidat(unittest.TestCase):
    def test_sakerhetsord_prefix(self):
        self.assertEqual(kandidat.sakerhetsord("Mycket trolig"), "stark")
        self.assertIsNone(kandidat.sakerhetsord("okänd"))


class TestParti(unittest.TestCase):
    def valet(self, ar=2018):
        return parti.Valet(ar, {("M", ar, 1): ("Anna", "möjlig")},
                           [{"parti": "M", "listplats": 1, "alder": 40, "kon": "K"},
                            {"parti": "M", "listplats": 3, "alder": 50, "kon": "M"}],
                           ersattare={("M", 2): 1}, styrande=["M"])

    def test_vald_plats_som_saknas_pa_listan_laggs_till(self):
        rader = parti.partirader(self.valet(), "M", [{"plats": 1}, {"plats": 2}])
        self.assertEqual([r["plats"] for r in rader], [1, 2, 3])
        self.assertTrue(rader[2]["platsSaknasPaLista"])
        self.assertEqual(rader[1]["kfErsattare"], 1)

    def test_fran_2022_galler_listans_namn(self):
        r = parti.kandidatrad(self.valet(2022), "M", {"plats": 1, "namn": "Listan"})
        self.assertEqual((r["namn"], r["namnSakerhet"]), ("Listan", None))
        r = parti.kandidatrad(self.valet(), "M", {"plats": 1})
        self.assertEqual((r["namn"], r["namnSakerhet"]), ("Anna", "möjlig"))

    def test_partipost_raknar_mandat_och_styre(self):
        post = parti.partipost(self.valet(), "M", [{"plats": 1}])
        self.assertEqual((post["mandat"], post["styrande"]), (2, True))
        self.assertNotIn("utanPlats", post)


if __name__ == "__main__":
    unittest.main()
