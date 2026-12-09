"""hamta_kullkedjan: rapporterna 109, 91, 89, 60 och 61 läses på sina
rubriker, ~100 och prickningen tolkas, och en ändrad layout stoppar."""

import unittest
from unittest import mock

from stod import csvtext, ladda

kedjan = ladda("hamta_kullkedjan")
kolumner = ladda("kullkedjan_kolumner")
radlasning = ladda("kullkedjan_rader")
KOMMUN = ["Kungsbacka", "1384"]
ANNAN = ["Varberg", "1383"]
SAMTLIGA = "Samtliga elever"
EXKL = "Samtl. elever, exklusive nyinvandrade och med okänd bakgr."
AK9 = ["Antal elever", "Andel (%) uppnått kunskapskraven i alla ämnen",
       "Andel (%) elever behöriga till yrkesprog.", "Genomsnittligt meritvärde (17 ämnen)"]


def ak9_csv(grupper=(SAMTLIGA, EXKL), rubriker=AK9):
    grupprad = ["", "", "", "", ""] + [g for g in grupper for _ in rubriker]
    rubrikrad = ["Kommun", "Kommun-kod", "Län", "Läns-kod", "Typ av huvudman"]
    rubrikrad += list(rubriker) * len(grupper)
    varden = ["1 000", "80,0", "90,0", "230,5"] + ["900", "85,0", "~100", "240,0"]
    return csvtext(["Valt läsår: 2024/25"], grupprad, rubrikrad,
                   KOMMUN + ["Hallands län", "13", "Samtliga"] + varden[:4 * len(grupper)],
                   ANNAN + ["Hallands län", "13", "Samtliga"] + varden[:4 * len(grupper)])


def kor(funktion, *texter):
    with mock.patch.object(kedjan, "hamta_csv", side_effect=list(texter)):
        return funktion(2025)


class TestArskurs9(unittest.TestCase):
    def test_urvalet_utan_nyinvandrade_och_tilde_antecknas(self):
        ut = kor(kedjan.las_arskurs9, ak9_csv())
        self.assertEqual((ut["urval"], ut["meritamnen"], ut["lasar"]), (EXKL, 17, "2024/25"))
        self.assertEqual(ut["rader"], [{"huvudman": "Samtliga", "antal": 900,
                                        "andelAllaAmnen": 85.0, "andelBehorigYrkes": 100.0,
                                        "meritvarde": 240.0}])
        self.assertEqual(ut["ungefarliga"], ["Samtliga: andelBehorigYrkes"])

    def test_sexton_amnen_lases_ur_rubriken(self):
        rubriker = AK9[:3] + ["Genomsnittligt meritvärde (16 ämnen)"]
        rader = kedjan.rader_i(ak9_csv(rubriker=rubriker))
        self.assertEqual(kolumner.ak9_kolumner(rader, 2)[2], 16)

    def test_inget_eller_flera_urval_stoppar(self):
        for grupper in ((SAMTLIGA,), (EXKL, "Totalt exklusive nyinvandrade elever")):
            with self.assertRaises(SystemExit):
                kolumner.ak9_kolumner(kedjan.rader_i(ak9_csv(grupper)), 2)

    def test_saknad_kolumn_i_urvalet_stoppar(self):
        rader = kedjan.rader_i(ak9_csv(rubriker=AK9[:3] + ["Annat mått"]))
        with self.assertRaises(SystemExit):
            kolumner.ak9_kolumner(rader, 2)


def genom_csv(utan=None):
    grupper = [g for _, g in kolumner.GENOM_FALT if g != utan]
    grupprad = ["", "", "", "", ""] + [g for g in grupper for _ in range(3)]
    rubrikrad = ["Kommun", "Kommun-kod", "Typ av huvudman", "Program", "Totalt antal"]
    rubrikrad += ["Inom 3 år", "Inom 4 år", "Inom 5 år"] * len(grupper)
    rad = ["Kommunal", "Ekonomiprogrammet", "120"] + ["70,0", "..", "."] * len(grupper)
    return csvtext(["Valt startläsår: 2021/22"], grupprad, rubrikrad,
                   KOMMUN + rad, KOMMUN + rad, ANNAN + rad)


class TestGenomstromning(unittest.TestCase):
    def test_upprepade_rader_raknas_en_gang_och_prickning_blir_none(self):
        ut = kor(kedjan.las_genomstromning, genom_csv())
        self.assertEqual(ut["startLasar"], "2021/22")
        [rad] = ut["rader"]
        self.assertEqual((rad["program"], rad["antal"], rad["examen3"], rad["examen4"],
                          rad["sammaProgram5"]), ("Ekonomiprogrammet", 120, 70.0, None, None))

    def test_saknat_matt_stoppar(self):
        with self.assertRaises(SystemExit):
            kor(kedjan.las_genomstromning, genom_csv(utan=kolumner.GENOM_FALT[1][1]))

    def test_programraderna_antecknar_tilde(self):
        kol = {"huvudman": 2, "program": 3, "antal": 4}
        rader = [KOMMUN + ["Kommunal", "NA", "~100"]]
        self.assertEqual(radlasning.programrader(rader, kol, ["antal"]),
                         ([{"huvudman": "Kommunal", "program": "NA", "antal": 100.0}],
                          ["Kommunal/NA: antal"]))


def avgang_csv(rubriker):
    rad = ["Kommunal", "Teknikprogrammet"] + ["50", "90,0", "..", "80,0", "14,1", "14,5"]
    return csvtext(["Valt läsår: 2024/25"],
                   ["Kommun", "Kommun-kod", "Typ av huvudman", "Program"] + rubriker,
                   KOMMUN + rad)


class TestAvgang(unittest.TestCase):
    def test_kolumnerna_pa_sina_rubriker(self):
        ut = kor(kedjan.las_avgang, avgang_csv(list(kolumner.AVGANG_FALT.values())))
        [rad] = ut["rader"]
        self.assertEqual((rad["antal"], rad["andelStudiebevis"], rad["betygspoangExamen"]),
                         (50, None, 14.5))

    def test_saknad_kolumn_stoppar(self):
        with self.assertRaises(SystemExit):
            kor(kedjan.las_avgang, avgang_csv(list(kolumner.AVGANG_FALT.values())[:-1]))


def pendel_csv(varde="120", kommun=KOMMUN):
    rubriker = list(kolumner.PENDEL_FALT.values())
    return csvtext(["Valt läsår: 2025/26"], ["Kommun", "Kommun-kod"] + rubriker,
                   kommun + [varde] * len(rubriker))


class TestPendling(unittest.TestCase):
    def test_gymnasiet_och_grundskolan(self):
        ut = kor(kedjan.las_pendling, pendel_csv(), pendel_csv(".."))
        self.assertEqual(ut["lasar"], "2025/26")
        self.assertEqual(ut["gymnasiet"]["inpendlingKom"], 120)
        self.assertIsNone(ut["grundskolan"]["inpendlingKom"])

    def test_utan_kommunens_rader_ger_none(self):
        self.assertIsNone(kor(kedjan.las_pendling, pendel_csv(kommun=ANNAN),
                              pendel_csv(kommun=ANNAN)))

    def test_saknad_kolumn_stoppar(self):
        text = csvtext(["Kommun", "Kommun-kod", "Folkbokförda elever"])
        with mock.patch.object(kedjan, "hamta_csv", return_value=text):
            with self.assertRaises(SystemExit):
                kedjan.las_pendling_del(61, 2025)


if __name__ == "__main__":
    unittest.main()
