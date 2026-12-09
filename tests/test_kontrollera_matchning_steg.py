"""Stegen i kontrollera_matchning, ett i taget, med påhittade indata."""

import unittest
from unittest import mock

from stod import ladda

matchning = ladda("kontrollera_matchning")

FORSLAG = {"namn_forslag": "Anna Ek", "parti": "M", "listplats": 3, "alder": 48, "kon": "K"}


class TestSteg(unittest.TestCase):
    def test_listans_alder(self):
        self.assertEqual(matchning.listans_alder("52 år, lärare"), 52)
        self.assertEqual(matchning.listans_alder(" 56, lärare"), 56)
        self.assertIsNone(matchning.listans_alder("lärare"))
        self.assertIsNone(matchning.listans_alder(None))

    def test_utfall_mot_val_utan_kon(self):
        self.assertEqual(list(matchning.utfall_mot_val(FORSLAG, 2014, (2022, 57, None))), [
            ("A_alder", True, ("ålder", 2014, "M", 3, "Anna Ek", 48, 2022, 57))])

    def test_samma_val_raknas_inte(self):
        kallor = matchning.Kallor({("M", "anna ek"): [(2014, 1, "M")]}, {}, None)
        self.assertEqual(list(matchning.forslagets_utfall(FORSLAG, 2014, kallor)), [])

    def test_i_protokollen(self):
        self.assertTrue(matchning.i_protokollen("Anna Ek", {"anna ek": "Anna Ek"}))
        self.assertFalse(matchning.i_protokollen("Dan Ny", {"anna ek": "Anna Ek"}))

    def test_utan_andra_logg_lases_forsta_inte(self):
        with mock.patch.object(matchning, "json_") as json_:
            self.assertEqual(matchning.logg_utfall([]), {})
        json_.assert_not_called()


if __name__ == "__main__":
    unittest.main()
