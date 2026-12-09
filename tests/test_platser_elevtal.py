"""platser_elevtal.elevtal: elevtalen delade i programserier och summeringsrader."""

import unittest

from stod import ladda

platser = ladda("platser_elevtal")


def rad(program, arskurs1, huvudman="Kommunal"):
    return {"program": program, "huvudman": huvudman, "arskurs1": arskurs1}


class TestElevtal(unittest.TestCase):
    def setUp(self):
        self.per_program, self.summor, self.ar = platser.elevtal([
            {"ar": 2022, "rader": [
                rad("Handels- och administrationsprogrammet", 10),
                rad("Försäljnings- och serviceprogrammet", 15),
                rad("Teknikprogrammet", 40, huvudman="Enskild"),
                rad("Bygg– och anläggningsprogrammet", 30),
                rad("Nationella program", 200),
                rad("Nationella program", 500, huvudman="Samtliga"),
                rad("Yrkesprogram", 90, huvudman="Enskild")]},
            {"ar": 2023, "rader": [rad("Yrkesprogram", 80)]}])

    def test_gammalt_och_nytt_namn_summeras_i_samma_serie(self):
        self.assertEqual(self.per_program["Försäljnings- och serviceprogrammet"], {"2022": 25})

    def test_namnet_nycklas_oavsett_bindestreck(self):
        self.assertEqual(self.per_program["Bygg- och anläggningsprogrammet"], {"2022": 30})

    def test_bara_kommunala_skolor_blir_serier(self):
        self.assertEqual(set(self.per_program), {"Försäljnings- och serviceprogrammet",
                                                 "Bygg- och anläggningsprogrammet"})

    def test_summeringsraderna_per_huvudman(self):
        self.assertEqual(self.summor, {"2022": {"nationella": 200, "nationellaAllaHuvudman": 500},
                                       "2023": {"yrkesprogram": 80}})
        self.assertEqual(self.ar, [2022, 2023])


if __name__ == "__main__":
    unittest.main()
