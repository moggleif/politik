"""Tröskeln för vilka partier som redovisas för sig."""

import json
import unittest

from stod import ladda, valdistrikt, valkalla

build_valresultat = ladda("build_valresultat")
Valindata = build_valresultat.Valindata


class TestTroskelnOverValen(unittest.TestCase):
    """Tröskeln gäller de tre valen tillsammans, och ett parti som inte
    stod på valsedeln ett år får null och inte noll."""

    def kallor(self, per_ar):
        """Ett val med ett valdistrikt och de partiröster som anges,
        {år: {parti: röster}}."""
        return {ar: valkalla(ar, [valdistrikt("13840101", "Norr", roster,
                                          sum(roster.values()))])
                for ar, roster in per_ar.items()}

    JAMFORBARHET = {"kalla": {}, "overgangar": {}}

    def test_troskeln_lyfts_ur_det_andra_valet(self):
        """Lokalt: 10 % i det ena valet, 1 % i det andra. Unionen ska ge
        partiet en egen rad i båda."""
        kommun = self.kallor({2022: {"M": 900, "Lokalt": 100},
                              2026: {"M": 900, "Lokalt": 100}})
        region = self.kallor({2022: {"M": 990, "Lokalt": 10},
                              2026: {"M": 990, "Lokalt": 10}})
        stora = build_valresultat.stora_over_valen(
            {"kommun": kommun, "region": region})
        self.assertIn("Lokalt", stora)
        d = build_valresultat.bygg(Valindata(region, self.JAMFORBARHET,
                                             valnyckel="region", stora=stora))
        self.assertIn("Lokalt", [p["kod"] for p in d["partier"]])
        self.assertEqual(d["kommunTotalt"]["roster"]["Lokalt"]["2026"], 10)

        # Utan unionen hade partiet legat i ÖVR i regionvalet.
        ensamt = build_valresultat.bygg(Valindata(region, self.JAMFORBARHET,
                                                  valnyckel="region"))
        self.assertNotIn("Lokalt", [p["kod"] for p in ensamt["partier"]])

    def test_ar_utan_roster_blir_null(self):
        """Partiet ställde upp 2022 men inte 2026."""
        kallor = self.kallor({2022: {"M": 900, "Lokalt": 100},
                              2026: {"M": 1000}})
        d = build_valresultat.bygg(Valindata(kallor, self.JAMFORBARHET,
                                             valnyckel="kommun", stora={"M", "Lokalt"}))
        self.assertEqual(d["kommunTotalt"]["roster"]["Lokalt"]["2022"], 100)
        self.assertIsNone(d["kommunTotalt"]["roster"]["Lokalt"]["2026"])
        rad = d["distrikt"][0]
        self.assertIsNone(rad["roster"]["Lokalt"]["2026"])

    def test_noll_i_ett_distrikt_ar_en_riktig_nolla(self):
        """Partiet ställde upp båda åren och fick röster i kommunen, men
        inga i Söder 2026. Då är nollan sann och ska stå kvar – det är
        bara år utan röster i *hela* kommunen som blir null."""
        kallor = {
            2022: valkalla(2022, [
                valdistrikt("13840101", "Norr", {"M": 900, "Lokalt": 100}, 1000),
                valdistrikt("13840102", "Söder", {"M": 900, "Lokalt": 100}, 1000)]),
            2026: valkalla(2026, [
                valdistrikt("13840101", "Norr", {"M": 900, "Lokalt": 100}, 1000),
                valdistrikt("13840102", "Söder", {"M": 1000}, 1000)]),
        }
        d = build_valresultat.bygg(Valindata(kallor, self.JAMFORBARHET,
                                             valnyckel="kommun", stora={"M", "Lokalt"}))
        soder = [r for r in d["distrikt"] if r["namn"] == "Söder"][0]
        self.assertEqual(soder["roster"]["Lokalt"]["2022"], 100)
        self.assertEqual(soder["roster"]["Lokalt"]["2026"], 0)
        self.assertEqual(d["kommunTotalt"]["roster"]["Lokalt"]["2026"], 100)

    def test_ovr_nollas_aldrig_bort(self):
        """Restposten är ingen rad på en valsedel: ett år utan övriga
        röster är en riktig nolla, och summan av partierna ska fortfarande
        bli antalet giltiga."""
        kallor = self.kallor({2022: {"M": 900, "ÖVR": 100},
                              2026: {"M": 1000}})
        d = build_valresultat.bygg(Valindata(kallor, self.JAMFORBARHET,
                                             valnyckel="kommun", stora={"M"}))
        self.assertEqual(d["kommunTotalt"]["roster"]["ÖVR"]["2026"], 0)


class TestKommunvalTroskel(unittest.TestCase):
    """Bara partier som någon gång nått över tröskeln redovisas för sig.
    Resten läggs i ÖVR – samma restpost som källorna själva använder – så
    att partiernas röster fortfarande summerar till antalet giltiga."""

    # Stort fick 40 %, Litet 2 % båda åren, Ibland 1 % ena året och 6 %
    # det andra. Tröskeln ska släppa igenom Ibland men inte Litet.
    KALLOR = {
        2022: valkalla(2022, [
            valdistrikt("13840101", "Norr",
                      {"M": 400, "S": 570, "Litet": 20, "Ibland": 10}, 1000)]),
        2026: valkalla(2026, [
            valdistrikt("13840101", "Norr",
                      {"M": 400, "S": 520, "Litet": 20, "Ibland": 60}, 1000)]),
    }
    JAMFORBARHET = {"kalla": {}, "overgangar": {
        "2022-2026": {"13840101": {"jamforbart": True, "foregaende": [],
                                   "indelning": "O"}}}}

    def setUp(self):
        self.d = build_valresultat.bygg(Valindata(self.KALLOR, self.JAMFORBARHET))
        self.norr = self.d["distrikt"][0]

    def test_troskeln_ar_tre_procent(self):
        self.assertEqual(self.d["troskelProcent"], 3.0)

    def test_parti_over_troskeln_nagot_ar_redovisas_for_sig(self):
        """Ibland låg under tröskeln 2022 men över den 2026, och ska
        därför synas båda åren – annars går serien inte att läsa."""
        koder = [p["kod"] for p in self.d["partier"]]
        self.assertIn("Ibland", koder)
        self.assertEqual(self.norr["roster"]["Ibland"],
                         {"2022": 10, "2026": 60})

    def test_parti_under_troskeln_alla_ar_hamnar_i_ovriga(self):
        self.assertNotIn("Litet", [p["kod"] for p in self.d["partier"]])
        self.assertNotIn("Litet", self.norr["roster"])
        self.assertEqual(self.norr["roster"]["ÖVR"], {"2022": 20, "2026": 20})

    def test_summan_ar_oforandrad_efter_hopvikningen(self):
        """Det springande: andelarna räknas på giltiga röster, så om
        hopvikningen tappade röster skulle varje andel på sidan bli fel."""
        for a in ("2022", "2026"):
            self.assertEqual(
                sum(v[a] for v in self.norr["roster"].values()),
                self.norr["giltiga"][a], a)
            self.assertEqual(
                sum(v[a] for v in self.d["kommunTotalt"]["roster"].values()),
                self.d["kommunTotalt"]["giltiga"][a], a)

    def test_ovriga_ligger_sist_i_partilistan(self):
        self.assertEqual([p["kod"] for p in self.d["partier"]][-1], "ÖVR")

    def test_troskeln_mats_pa_kommunen_inte_pa_distriktet(self):
        """Ett parti som är stort i ett enda litet distrikt men litet i
        kommunen ska inte få egen serie – annars fylls listan av partier
        som bara finns på ett ställe."""
        kallor = json.loads(json.dumps(self.KALLOR))
        kallor = {int(a): v for a, v in kallor.items()}
        for a in (2022, 2026):
            kallor[a]["distrikt"].append(
                valdistrikt("13840102", "Söder", {"M": 5, "Litet": 5}, 10))
        d = build_valresultat.bygg(Valindata(kallor, self.JAMFORBARHET))
        self.assertNotIn("Litet", [p["kod"] for p in d["partier"]])
        soder = [r for r in d["distrikt"] if r["namn"] == "Söder"][0]
        self.assertEqual(soder["roster"]["ÖVR"]["2026"], 5)
