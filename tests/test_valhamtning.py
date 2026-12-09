"""Hämtningens tre läsare, med tre påhittade rader per format."""

import io
import json
import unittest
import zipfile

from stod import ladda

bred = ladda("valhamtning_bred")
lang = ladda("valhamtning_lang")
hamtning_2026 = ladda("valhamtning_2026")
kallor = ladda("valhamtning_kallor")

SMAL = dict(kallor.SMAL, steg=1, parti_slut="ÖVR", falt=kallor.SUMMOR_GAMLA)
RUBRIKER_BRED = ["LAN", "KOM", "VD", "", "KOMMUN", "NAMN", "M", "S", "ÖVR",
                 "BLANK", "OG", "Rost Giltiga", "Rostande", "Rostb"]


class TestBredForm(unittest.TestCase):

    def setUp(self):
        self.distrikt, self.okanda = bred.tolka_bred([
            RUBRIKER_BRED,
            ["13", "84", "1", "", "Kungsbacka", "Norr",
             "60", "30", "10", "2", "1", "100", "103", "120"],
            ["13", "84", "X", "", "Kungsbacka", "Uppsamlingsdistrikt",
             "5", "0", "0", "0", "0", "5", "5", "0"],
            ["14", "80", "1", "", "Göteborg", "Centrum",
             "9", "9", "9", "9", "9", "27", "45", "50"],
        ], SMAL)

    def test_bara_kungsbackas_rader(self):
        self.assertEqual([d["namn"] for d in self.distrikt],
                         ["Norr", "Uppsamlingsdistrikt"])

    def test_koden_nollutfylls_och_uppsamlingen_kanns_igen(self):
        self.assertEqual(self.distrikt[0]["kod"], "13840001")
        self.assertFalse(self.distrikt[0]["uppsamling"])
        self.assertEqual(self.distrikt[1]["kod"], "1384X")
        self.assertTrue(self.distrikt[1]["uppsamling"])

    def test_partier_och_summor_ur_sina_kolumner(self):
        d = self.distrikt[0]
        self.assertEqual(d["roster"], {"M": 60, "S": 30, "ÖVR": 10})
        self.assertEqual((d["blanka"], d["ogiltiga"], d["giltiga"],
                          d["rostande"], d["rostberattigade"]), (2, 1, 100, 103, 120))
        self.assertEqual(self.okanda, {})

    def test_antal_och_procent_laser_bara_antalet(self):
        kalla = dict(SMAL, steg=2)
        rubriker = RUBRIKER_BRED[:6] + ["M tal", "M proc", "ÖVR tal"] + RUBRIKER_BRED[9:]
        rad = ["13", "84", "1", "", "Kungsbacka", "Norr", "90", "90,0", "10",
               "0", "0", "100", "100", "120"]
        [d], _ = bred.tolka_bred([rubriker, rad], kalla)
        self.assertEqual(d["roster"], {"M": 90, "ÖVR": 10})


class TestLangForm(unittest.TestCase):

    RUBRIKER = ["Valdistriktskod", "Valdistriktnamn", "Kommun", "Parti",
                "Röster", "Röstberättigade"]

    def test_en_rad_per_parti_blir_ett_distrikt(self):
        distrikt, okanda = lang.tolka_lang([
            self.RUBRIKER,
            ["13840101", "Norr", "Kungsbacka", "M", "60", "120"],
            ["13840101", "Norr", "Kungsbacka", "Okänt parti", "1", "120"],
            ["13840101", "Norr", "Kungsbacka", "Summa giltiga röster", "61", "120"],
            ["14800101", "Centrum", "Göteborg", "M", "9", "50"],
        ])
        [d] = distrikt
        self.assertEqual(d["roster"], {"M": 60, "ÖVR": 1})
        self.assertEqual((d["giltiga"], d["rostberattigade"]), (61, 120))
        self.assertEqual(okanda, {"Okänt parti": 1})


class Test2026(unittest.TestCase):

    def zip_med(self, distrikt):
        rymd = io.BytesIO()
        with zipfile.ZipFile(rymd, "w") as z:
            z.writestr("Val_2026_slutlig_rostfordelning_1384_KF.json",
                       json.dumps({"valdistrikt": distrikt}))
        return rymd.getvalue()

    def distrikt(self, kod, partier, **extra):
        v = {"valdistriktskod": kod, "kommunkod": kod[:4], "namn": kod,
             "valdistriktstyp": "valdistrikt", "antalRostberattigade": 200,
             "totaltAntalRoster": 110,
             "rostfordelning": {
                 "rosterPaverkaMandat": {
                     "antalRoster": sum(partier.values()) + 5,
                     "partiRoster": [{"partiforkortning": p, "antalRoster": n}
                                     for p, n in partier.items()],
                     "rosterOvrigaPartier": {"antalRoster": 5}},
                 "rosterEjPaverkaMandat": {"blankaRoster": {"antalRoster": 4},
                                           "ovrigaOgiltiga": {"antalRoster": 1}}}}
        v.update(extra)
        return v

    def test_tre_distrikt_kungsbackas_las(self):
        distrikt, okanda, rader = hamtning_2026.las_2026(self.zip_med([
            self.distrikt("13840101", {"M": 60, "S": 40}),
            self.distrikt("138400", {"M": 1}, valdistriktstyp="uppsamlingsdistrikt"),
            self.distrikt("14800101", {"M": 9}),
        ]), {})
        self.assertEqual(rader, 3)
        self.assertEqual([d["kod"] for d in distrikt], ["13840101", "138400"])
        d = distrikt[0]
        self.assertEqual(d["roster"], {"M": 60, "S": 40, "ÖVR": 5})
        self.assertEqual((d["giltiga"], d["blanka"], d["ogiltiga"], d["ejAnmalt"]),
                         (105, 4, 1, 0))
        self.assertTrue(distrikt[1]["uppsamling"])
        self.assertEqual(okanda, {})


if __name__ == "__main__":
    unittest.main()
