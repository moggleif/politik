"""Nian–gymnasiet-byggets steg ett i taget: serierna, kedjan och programmen."""

import unittest

from stod import ladda

rader = ladda("nian_rader")
serier = ladda("nian_serier")
nian_program = ladda("nian_program")
pendling = ladda("nian_pendling")


def rad(program=None, huvudman="Samtliga", **falt):
    r = {"huvudman": huvudman, "program": program}
    r.update(falt)
    return r


class TestRader(unittest.TestCase):
    def test_samtliga_och_totalraden(self):
        d = {"rader": [rad("Nationella program", huvudman="Kommunal", antal=1),
                       rad("Nationella program", antal=2),
                       rad("Gymnasieskolan totalt (nationella program samt "
                           "introduktionsprogram)", antal=3)]}
        self.assertEqual(rader.samtliga(d, "Nationella program")["antal"], 2)
        self.assertEqual(rader.totalraden(d)["antal"], 3)

    def test_prickat_falt_blir_null(self):
        self.assertEqual(rader.plocka(None, ("antal",)), {"antal": None})


class TestKedjan(unittest.TestCase):
    def test_saknad_punkt_ar_framtid_eller_rapport_saknas(self):
        per_ar = {2020: {"ar": 2020}}
        self.assertEqual(serier.matpunkt(per_ar, 2020, 2020)["status"], "ok")
        self.assertEqual(serier.matpunkt(per_ar, 2021, 2020), {"status": "framtid"})
        self.assertEqual(serier.matpunkt(per_ar, 2019, 2020), {"status": "rapport_saknas"})
        self.assertEqual(serier.matpunkt({}, 2019, None), {"status": "rapport_saknas"})

    def test_kullen_far_examen_tre_ar_senare(self):
        nian = [{"ar": 2020, "lasar": "2019/20"}]
        kedja = serier.kullar(nian, [{"ar": 2020}], [{"ar": 2023, "antal": 5}])
        self.assertEqual(kedja[0]["examen"], {"ar": 2023, "antal": 5, "status": "ok"})
        self.assertEqual(serier.kompletta(kedja), 1)

    def test_start_utan_introduktion_ar_null(self):
        d = {"startLasar": "2020/21", "rader": [rad("Nationella program", antal=10)]}
        post = serier.startpost(2020, d)
        self.assertIsNone(post["introduktion"])
        self.assertIsNone(post["totalt"])
        self.assertEqual(post["antal"], 10)


class TestProgram(unittest.TestCase):
    def test_summeringsrader_och_andra_huvudman_hoppas_over(self):
        d = {"rader": [rad("Yrkesprogram"), rad("Teknikprogrammet", huvudman="Kommunal"),
                       rad("Teknikprogrammet")]}
        self.assertEqual([n for n, _ in nian_program.programrader(d)], ["Teknikprogrammet"])

    def test_kohort_utan_examen_ar_null(self):
        p = {"namn": "T", "typ": "x", "start": {"2024": {"examen3": None}}, "examen": {}}
        s = nian_program.programserie(p)
        self.assertIsNone(s["kohorter"][0]["examen"])
        self.assertEqual(s["antalMedVarde"], 0)


class TestPendling(unittest.TestCase):
    def test_summa_null_bara_nar_bada_saknas(self):
        self.assertIsNone(pendling.summa({}, "a", "b"))
        self.assertEqual(pendling.summa({"a": 5}, "a", "b"), 5)

    def test_stammer_inom_avrundningen(self):
        self.assertTrue(pendling.stammer(600, 390, 1000))
        self.assertFalse(pendling.stammer(600, 370, 1000))
        self.assertFalse(pendling.stammer(None, 400, 1000))


if __name__ == "__main__":
    unittest.main()
