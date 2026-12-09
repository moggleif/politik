"""nian_pendling och nian_program: pendlingen och programserierna i grenarna som
dagens data inte går igenom."""

import unittest

from stod import ladda

nian_pendling = ladda("nian_pendling")
nian_program = ladda("nian_program")


def pendel(**falt):
    rad = {"folkbokforda": 1000, "studerandeKom": 600, "studerandeEnsk": 300,
           "folkbokfordaStuderandeKom": 500, "folkbokfordaStuderandeEnsk": 200,
           "inpendlingKom": 100, "inpendlingEnsk": 100,
           "utpendlingKom": 250, "utpendlingEnsk": 50}
    rad.update(falt)
    return {"gymnasiet": rad}


class TestPendeltal(unittest.TestCase):
    def test_kommunal_och_enskild_summeras(self):
        g = nian_pendling.pendeltal(pendel(), "gymnasiet")
        self.assertEqual((g["studerarHar"], g["folkbokfordaSomStuderarHar"], g["inpendling"],
                          g["utpendling"], g["netto"], g["andelUt"], g["andelInAvEleverna"]),
                         (900, 700, 200, 300, -100, 30.0, 22.2))
        self.assertTrue(g["stammer"])

    def test_saknad_del_eller_folkbokforda_ger_none(self):
        self.assertIsNone(nian_pendling.pendeltal({}, "gymnasiet"))
        self.assertIsNone(nian_pendling.pendeltal(pendel(folkbokforda=None), "gymnasiet"))

    def test_en_huvudman_saknas_raknas_som_noll_bada_saknas_som_tomt(self):
        g = nian_pendling.pendeltal(pendel(inpendlingEnsk=None, utpendlingKom=None,
                                  utpendlingEnsk=None), "gymnasiet")
        self.assertEqual((g["inpendling"], g["utpendling"], g["netto"], g["andelUt"]),
                         (100, None, None, None))
        self.assertFalse(g["stammer"])

    def test_summa_som_inte_gar_ihop_marks(self):
        self.assertTrue(nian_pendling.pendeltal(pendel(utpendlingKom=270), "gymnasiet")["stammer"])
        self.assertFalse(nian_pendling.pendeltal(pendel(utpendlingKom=271), "gymnasiet")["stammer"])

    def test_noll_i_namnaren_ger_ingen_andel(self):
        g = nian_pendling.pendeltal(pendel(folkbokforda=0, studerandeKom=0, studerandeEnsk=0), "gymnasiet")
        self.assertEqual((g["andelUt"], g["andelInAvEleverna"]), (None, None))


def rad(program, huvudman="Samtliga", **falt):
    return dict({"huvudman": huvudman, "program": program}, **falt)


class TestByggProgram(unittest.TestCase):
    def setUp(self):
        start = {2014: {"rader": [
            rad("Handels- och administrationsprogrammet", examen3=60.0),
            rad("Naturvetenskapsprogrammet", examen3=None),
            rad("Påhittade programmet", examen3=50.0),
            rad("Naturvetenskapsprogrammet", huvudman="Kommunal", examen3=1.0),
            rad("Nationella program", examen3=70.0),
            rad("Gymnasieskolan totalt (nationella program samt introduktionsprogram)")]},
            2015: {"rader": [rad("Försäljnings- och serviceprogrammet", examen3=65.0)]}}
        examen = {2017: {"rader": [rad("Handels- och administrationsprogrammet", betygspoang=12.0)]}}
        self.ut = nian_program.bygg_program(start, examen)
        self.per = {p["namn"]: p for p in self.ut}

    def test_hogskoleforberedande_forst_okant_sist(self):
        self.assertEqual([p["namn"] for p in self.ut],
                         ["Naturvetenskapsprogrammet", "Försäljnings- och serviceprogrammet",
                          "Påhittade programmet"])
        self.assertEqual(self.per["Påhittade programmet"]["typ"], "okant")

    def test_namnbyte_blir_en_serie_med_examen_tre_ar_senare(self):
        p = self.per["Försäljnings- och serviceprogrammet"]
        self.assertEqual([(k["startAr"], k["examensar"], k["start"]["examen3"],
                           (k["examen"] or {}).get("betygspoang")) for k in p["kohorter"]],
                         [(2014, 2017, 60.0, 12.0), (2015, 2018, 65.0, None)])
        self.assertEqual(p["antalMedVarde"], 2)
        self.assertNotIn("start", p)

    def test_bara_samtliga_och_tomt_varde_raknas_inte(self):
        p = self.per["Naturvetenskapsprogrammet"]
        self.assertEqual(p["kohorter"][0]["start"]["examen3"], None)
        self.assertEqual(p["antalMedVarde"], 0)


if __name__ == "__main__":
    unittest.main()
