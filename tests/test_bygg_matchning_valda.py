"""bygg_matchning: de valda ett år, namngivna ur spåren och fullmäktiges
närvarologg, och loggplatsen i en senare logg."""

import unittest

from matchningsstod import PahittadData, kand, loggmodul, valdamodul

STARK = "närvarologgens namn + ålder utesluter övriga platser"


def vald(plats, alder, parti="M", **falt):
    return dict({"parti": parti, "listplats": plats, "alder": alder, "kon": "K",
                 "mandat": None, "personvald": False}, **falt)


def spar(namn, plats, ar=2014, sakerhet="stark"):
    return {"parti": "M", "namn": namn, "avvisad_av_protokoll": False,
            "platser": [{"val": ar, "plats": plats, "sakerhet": sakerhet}]}


class TestValdaVal(PahittadData, unittest.TestCase):
    def setUp(self):
        super().setUp()
        self.skriv("valda/2014.json", {"ledamoter": [vald(1, 50), vald(2, 30)]})
        self.skriv("valda/2018.json", {"ledamoter": [vald(1, 54), vald(2, 34)]})

    def logg(self, period, *namn, forsta=True):
        self.skriv(f"uppdrag/kf_logg_{period[:4]}.json", {
            "mandatperiod": period, "forsta_motet_efter_valet": forsta,
            "ledamoter": [{"parti": "M", "namn": n} for n in namn]})

    def forslag(self, ut):
        return [(r["listplats"], r["namn_forslag"], r["grund"]) for r in ut]

    def test_utan_logg_for_perioden_inga_valda(self):
        self.assertEqual(valdamodul.valda_val(2014, [], {}), [])

    def test_aldern_ur_senare_val_fordelar_namnen(self):
        self.logg("2015–2018", "Bo Ung", "Anna Ek")
        kand_ = {2022: {"M": [kand(2022, 1, 58, namn="Anna Ek")]}}
        self.assertEqual(self.forslag(valdamodul.valda_val(2014, [], kand_)),
                         [(1, "Anna Ek", STARK), (2, "Bo Ung", STARK)])

    def test_bekraftad_plats_ger_alder(self):
        self.logg("2015–2018", "Bo Ung", "Anna Ek")
        self.skriv("matchning/bekraftade.json", {"platser": [
            {"val": 2018, "parti": "M", "plats": 7, "namn": "Bo Ung"}]})
        kand_ = {2018: {"M": [kand(2018, 7, 34)]}}
        self.assertEqual(self.forslag(valdamodul.valda_val(2014, [], kand_)),
                         [(1, "Anna Ek", STARK), (2, "Bo Ung", STARK)])

    def test_lika_mojliga_ger_inget_namn(self):
        self.logg("2015–2018", "Bo Ung", "Anna Ek")
        ut = valdamodul.valda_val(2014, [], {})
        self.assertEqual(self.forslag(ut), [(1, None, "flera möjliga namn"), (2, None, "flera möjliga namn")])
        self.assertEqual(ut[0]["mojliga_namn"], ["Anna Ek", "Bo Ung"])

    def test_spar_i_loggen_och_avvisat_spar(self):
        self.logg("2015–2018", "Bo Ung", "Anna Ek")
        ut = valdamodul.valda_val(2014, [spar("Anna Ek", 1), spar("Cia Fel", 2)], {})
        self.assertEqual(self.forslag(ut), [(1, "Anna Ek", "spår + närvarologg"), (2, "Bo Ung", STARK)])
        self.assertEqual(ut[1]["avvisat_forslag"], "Cia Fel")

    def test_senare_logg_avvisar_inte_spar_som_saknas(self):
        self.logg("2019–2022", "Bo Ung", "Anna Ek", forsta=False)
        ut = valdamodul.valda_val(2018, [spar("Cia Kvar", 1, ar=2018)], {})
        self.assertEqual(self.forslag(ut)[0], (1, "Cia Kvar", "spår, ej i loggen (kan ha lämnat)"))
        self.assertNotIn("avvisat_forslag", ut[0])

    def test_kopplad_person_delar_alder_mellan_partier(self):
        self.logg("2015–2018", "Bo Ung", "Anna Ek")
        self.skriv("kopplingar.json", {"kopplingar": [{"avgorande": "samma", "poster": [
            {"parti": "M", "namn": "Anna Ek"}, {"parti": "KD", "namn": "Anna Ek"}]}]})
        kand_ = {2022: {"KD": [kand(2022, 1, 58, namn="Anna Ek", parti="KD")]}}
        self.assertEqual(self.forslag(valdamodul.valda_val(2014, [], kand_))[0], (1, "Anna Ek", STARK))


def post(plats, namn=None, parti="M"):
    return {"parti": parti, "listplats": plats, "namn_forslag": namn, "sakerhet": None,
            "grund": "flera möjliga namn", "mojliga_namn": []}


class TestLoggplats(PahittadData, unittest.TestCase):
    def kor(self, ut, logg, alder_senare=None):
        valda = [vald(r["listplats"], 40, parti=r["parti"]) for r in ut]
        logg = [{"parti": p, "namn": n} for p, n in logg]
        fall = loggmodul.Loggfall(2018, valda, logg, lambda n, _r: n != "Cia",
                                  alder_senare or {}, lambda r: r["listplats"])
        return loggmodul.tillampa_loggplats(fall, ut)

    def test_nte_i_loggen_sitter_pa_nte_platsen(self):
        ut = self.kor([post(1, "Anna"), post(2), post(3)], [("M", "Anna"), ("M", "Bo"), ("M", "Cia")],
                      {("M", "bo"): [(2022, 44)]})
        self.assertEqual([(r["namn_forslag"], r["sakerhet"], r["grund"]) for r in ut[1:]],
                         [("Bo", "stark", "loggplats (senare logg) + ålder"),
                          (None, None, "ersättare på platsen (ålder stämmer inte)")])
        self.assertEqual(ut[2]["innehavare_logg"], "Cia")
        self.assertNotIn("mojliga_namn", ut[1])
        self.assertEqual(loggmodul.LOGGORDNING_KONTROLL[2018]["stammer"], 1)

    def test_utan_kand_alder_blir_det_mojligt(self):
        ut = self.kor([post(1, "Anna"), post(2)], [("M", "Anna"), ("M", "Bo")])
        self.assertEqual((ut[1]["namn_forslag"], ut[1]["sakerhet"]), ("Bo", "möjlig"))

    def test_regeln_galler_inte_nar_kanda_namn_inte_stammer(self):
        ut = self.kor([post(1, "Eva"), post(2)], [("M", "Anna"), ("M", "Bo")])
        self.assertIsNone(ut[1]["namn_forslag"])

    def test_osorterad_logg_paras_per_parti(self):
        ut = self.kor([post(1, "Anna"), post(2), post(1, "Dan", parti="S")],
                      [("M", "Anna"), ("S", "Dan"), ("M", "Bo")])
        self.assertEqual(ut[1]["namn_forslag"], "Bo")

    def test_olika_antal_i_loggen_lamnar_forslagen(self):
        ut = self.kor([post(1, "Anna"), post(2), post(1, "Dan", parti="S")],
                      [("M", "Anna"), ("S", "Dan"), ("S", "Eva"), ("M", "Bo")])
        self.assertIsNone(ut[1]["namn_forslag"])


if __name__ == "__main__":
    unittest.main()
