"""kull_kohorter.kohorter_for: varje status en kull kan få på antagnings- och
avgångssidan, och vilka rader som behålls."""

import unittest

from stod import ladda

kull = ladda("kull_kohorter")


def merit(**varden):
    return {"varden": {a[1:]: v for a, v in varden.items()}}


def mv(medel):
    return {"medel": medel, "antal": 2, "skola": "Skolan"}


def kullar(mp, su, merit_ar, slut_ar):
    rader = kull.kohorter_for(mp, su, {"ar": merit_ar}, {"ar": slut_ar})
    return {r["antagningsar"]: (r["antagning"]["status"], r["examen"]["status"]) for r in rader}


class TestKohorter(unittest.TestCase):
    def test_varje_status_pa_bada_sidor(self):
        mp = merit(a2010=mv(200.0), a2011=mv(210.0), a2012=mv(220.0), a2013=mv(230.0),
                   a2015=mv(240.0))
        su = merit(a2013={"betygspoang": 14.0, "antal": 30},
                   a2014={"betygspoang": None, "antal": 8})
        ut = kullar(mp, su, [2010, 2011, 2012, 2013, 2015, 2016], [2013, 2014, 2016])
        self.assertEqual(ut, {2010: ("ok", "ok"), 2011: ("ok", "sekretess"),
                              2012: ("ok", "rapport_saknas"), 2013: ("ok", "ej_redovisad"),
                              2014: ("rapport_saknas", "framtid"),
                              2015: ("ok", "framtid")})

    def test_varden_foljer_med(self):
        su = merit(a2013={"betygspoang": 14.0, "antal": 30, "andelExamen": 90.0, "skola": "S"})
        [rad] = kull.kohorter_for(merit(a2010=mv(200.0)), su, {"ar": [2010]}, {"ar": [2013]})
        self.assertEqual(rad["antagning"], {"status": "ok", "medel": 200.0, "inriktningar": 2,
                                            "skola": "Skolan"})
        self.assertEqual((rad["examen"]["betygspoang"], rad["examen"]["andelExamen"],
                          rad["examen"]["betygspoangExamen"]), (14.0, 90.0, None))

    def test_tomma_rader_utanfor_serien_hoppas_over(self):
        mp = merit(a2011=mv(210.0))
        ut = kullar(mp, merit(), [2010, 2011, 2012], [2013, 2014, 2015])
        self.assertEqual(ut, {2011: ("ok", "ej_redovisad")})

    def test_sekretess_utan_antagning_behalls(self):
        su = merit(a2013={"betygspoang": None, "antal": 5})
        ut = kullar(merit(a2011=mv(1.0)), su, [2010, 2011], [2013, 2014])
        self.assertEqual(ut[2010], ("ingen_antagning", "sekretess"))


if __name__ == "__main__":
    unittest.main()
