"""kontrollera_matchning: kända platser ur listor, valda och kopplingar, och
kontrollerna av namnförslagen mot ålder, kön, protokoll och andra loggen."""

import unittest
from unittest import mock

from stod import ladda

matchning = ladda("kontrollera_matchning")


def lista(*kandidater, namn="Moderaterna"):
    return {"partier": [{"namn": namn, "listor": [{"kandidater": list(kandidater)}]}]}


FILER = {
    "kandidater/2022.json": lista({"plats": 1, "namn": "Anna Ek", "uppgift": "52 år, lärare"},
                                  {"plats": 2, "namn": "Bo Ek", "uppgift": "ingen ålder"}),
    "kandidater/2026.json": lista({"plats": 1, "namn": "Anna Ek", "uppgift": "56, lärare"},
                                  namn="Okänt parti"),
    "kandidater/2014.json": lista({"plats": 3, "alder": 44, "kon": "K"},
                                  {"plats": 4, "alder": None, "kon": None}),
    "valda/2022.json": {"ledamoter": [{"parti": "S", "namn": "Cia Al", "alder": 40, "kon": "K"}]},
    "valda/2026.json": {"ledamoter": []},
    "matchning/bekraftade.json": {"platser": [
        {"val": 2014, "parti": "M", "plats": 3, "namn": "Anna Ek"},
        {"val": 2014, "parti": "M", "plats": 9, "namn": "Saknas"}]},
    "kopplingar_platser.json": {"platser": [
        {"val": 2014, "parti": "M", "plats": 4, "namn": "Utan uppgift"}]},
    "uppdrag/kf_logg_2013-10-08.json": {"ledamoter": [
        {"parti": "M", "namn": "Anna Ek"}, {"parti": "M", "namn": "Bo Ek"}]},
}


def forslag(namn="Anna Ek", alder=48, kon="K", sakerhet="hög"):
    return {"namn_forslag": namn, "parti": "M", "listplats": 3, "alder": alder,
            "kon": kon, "sakerhet": sakerhet}


class TestKandaPlatser(unittest.TestCase):
    def test_platser_ur_listor_valda_och_bekraftade(self):
        with mock.patch.object(matchning, "json_", side_effect=FILER.__getitem__):
            kanda = matchning.kanda_platser()
        self.assertEqual(kanda, {("M", "anna ek"): [(2022, 52, None), (2014, 44, "K")],
                                 ("S", "cia al"): [(2022, 40, "K")]})


class TestKontrollera(unittest.TestCase):
    def kontrollera(self, forslagen, kanda, **val):
        """Val: pn (protokollnamnen), logg2 (andra loggen) och ar (2014)."""
        with mock.patch.object(matchning, "json_", side_effect=FILER.__getitem__):
            kallor = matchning.Kallor(kanda, val.get("pn", {}), val.get("logg2"))
            return matchning.kontrollera(val.get("ar", 2014), forslagen, kallor)

    def test_alder_och_kon_stammer_inom_ett_ar(self):
        kanda = {("M", "anna ek"): [(2022, 55, "K"), (2014, 99, "M")]}
        res, avvik = self.kontrollera([forslag(alder=48)], kanda)
        self.assertEqual((res["A_alder"], res["B_kon"], avvik),
                         ({"('hög', True)": 1}, {"('hög', True)": 1}, []))

    def test_avvikande_alder_och_kon(self):
        kanda = {("M", "anna ek"): [(2022, 60, "M")]}
        res, avvik = self.kontrollera([forslag(alder=48, sakerhet=None)], kanda)
        self.assertEqual(res["A_alder"], {"('-', False)": 1})
        self.assertEqual(avvik, [("ålder", 2014, "M", 3, "Anna Ek", 48, 2022, 60),
                                 ("kön", 2014, "M", 3, "Anna Ek", "K", 2022, "M")])

    def test_forslag_utan_namn_hoppas_over(self):
        res, avvik = self.kontrollera([forslag(namn=None)], {})
        self.assertEqual((res["A_alder"], avvik), ({}, []))

    def test_protokollnamnen_for_perioden(self):
        pn = {("M", "2015–2018"): {"anna ek": "Anna Ek"}}
        res, _ = self.kontrollera([forslag(), forslag(namn="Dan Ny")], {}, pn=pn)
        self.assertEqual(res["D_protokoll"], {"('hög', True)": 1, "('hög', False)": 1})

    def test_andra_loggen_jamfors_i_ordning_bara_2010(self):
        logg2 = [{"parti": "M", "namn": "Anna Ek"}, {"parti": "M", "namn": "Eva Ny"}]
        res, _ = self.kontrollera([], {}, logg2=logg2, ar=2010)
        self.assertEqual(res["C_logg"], {"('M', True)": 1, "('M', False)": 1})


if __name__ == "__main__":
    unittest.main()
