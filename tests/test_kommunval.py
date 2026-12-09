"""Kommunvalet: partierna och valdistrikten."""

import json
import unittest

from stod import ladda, valdistrikt, valkalla

build_valresultat = ladda("build_valresultat")
Valindata = build_valresultat.Valindata
hamta_valresultat = ladda("hamta_valresultat")
val = ladda("val")


class TestPartinormalisering(unittest.TestCase):
    """Partierna skrivs olika i de fem kommunvalen: förkortning 2010, 2014
    och 2018, hela partibeteckningen 2022, och båda 2026."""

    def test_folkpartiet_och_liberalerna_ar_samma_serie(self):
        """Folkpartiet bytte namn till Liberalerna 2015. Samma parti, och
        måste bli samma kod – annars bryts serien mitt i."""
        for skrivning in ("FP", "L", "Liberalerna",
                          "Liberalerna (tidigare Folkpartiet)"):
            self.assertEqual(val.normalisera_parti(skrivning), "L", skrivning)

    def test_lokala_partier_kanns_igen_i_alla_skrivsatt(self):
        self.assertEqual(val.normalisera_parti("Kbabo"), "Kbabo")
        self.assertEqual(val.normalisera_parti("Kungsbackaborna"), "Kbabo")
        self.assertEqual(val.normalisera_parti("Medborgerlig Samling"), "MED")

    def test_socialdemokraterna_bada_skrivningarna(self):
        for skrivning in ("S", "Arbetarepartiet-Socialdemokraterna"):
            self.assertEqual(val.normalisera_parti(skrivning), "S", skrivning)

    def test_icke_partier_hamnar_for_sig(self):
        self.assertEqual(val.normalisera_parti("blanka röster"), val.BLANKA)
        self.assertEqual(val.normalisera_parti("BLANK"), val.BLANKA)
        self.assertEqual(val.normalisera_parti("övriga ogiltiga"), val.OGILTIGA)
        self.assertEqual(val.normalisera_parti("ÖVR"), val.OVRIGA)
        self.assertEqual(val.normalisera_parti("övriga anmälda partier"),
                         val.OVRIGA)

    def test_summeringsrader_last_inte_in(self):
        """Summan räknas ut ur delarna; läses den också in blir den
        dubbelräknad."""
        self.assertIsNone(val.normalisera_parti("Summa giltiga röster"))
        self.assertIsNone(val.normalisera_parti("Valdeltagande"))

    def test_okant_parti_ger_none(self):
        self.assertIsNone(val.normalisera_parti("Partiet Som Inte Finns"))

    def test_ett_stort_okant_parti_ar_inte_forsumbart(self):
        """Ett otolkat parti får bli ÖVR så länge det är småsmulor, men
        ett stort måste larma: då har källan bytt skrivsätt."""
        self.assertTrue(val.okand_ar_forsumbar(3, 50000))
        self.assertFalse(val.okand_ar_forsumbar(5000, 50000))


class TestKommunval(unittest.TestCase):
    """build_valresultat: rösterna, de saknade åren, uppsamlingsdistriktet
    och jämförbarheten mellan valen."""

    # Tre val. "Norr" finns hela vägen. "Söder" tillkommer först 2018.
    # "Gamla" läggs ned efter 2014. Dessutom ett uppsamlingsdistrikt.
    KALLOR = {
        2010: valkalla(2010, [
            valdistrikt("13840101", "Norr", {"M": 100, "S": 60, "ÖVR": 40}, 200),
            valdistrikt("13840102", "Gamla", {"M": 40, "S": 60}, 100),
            valdistrikt("13840000", "Uppsamlingsdistrikt", {"M": 10, "S": 10},
                      20, uppsamling=True)]),
        2014: valkalla(2014, [
            valdistrikt("13840101", "Norr", {"M": 120, "S": 80}, 200),
            valdistrikt("13840102", "Gamla", {"M": 50, "S": 50}, 100),
            valdistrikt("13840000", "Uppsamlingsdistrikt", {"M": 5, "S": 5},
                      10, uppsamling=True)]),
        2018: valkalla(2018, [
            valdistrikt("13840101", "Norr", {"M": 150, "S": 50}, 200),
            valdistrikt("13840103", "Söder", {"M": 200, "S": 600}, 800),
            valdistrikt("13840000", "Uppsamlingsdistrikt", {"M": 1, "S": 9},
                      10, uppsamling=True)]),
    }
    JAMFORBARHET = {
        "kalla": {"2010-2014": {"kalla": "k", "kallaUrl": None,
                                "sidaUrl": "http://x"}},
        "overgangar": {
            "2010-2014": {"13840101": {"jamforbart": True, "foregaende": [],
                                       "indelning": "O"},
                          "13840102": {"jamforbart": True, "foregaende": [],
                                       "indelning": "O"}},
            # Norr ritades om mellan 2014 och 2018.
            "2014-2018": {"13840101": {"jamforbart": False, "foregaende": [],
                                       "indelning": "M"}},
        },
    }

    def setUp(self):
        self.d = build_valresultat.bygg(Valindata(self.KALLOR, self.JAMFORBARHET))
        self.rader = {r["namn"]: r for r in self.d["distrikt"]}

    def test_raderna_ar_distrikten_i_senaste_valet(self):
        self.assertEqual(sorted(self.rader), ["Norr", "Söder"])

    def test_uppsamlingsdistriktet_blir_ingen_egen_rad(self):
        self.assertNotIn("Uppsamlingsdistrikt", self.rader)

    def test_uppsamlingsdistriktet_rakans_in_i_kommunen(self):
        """Rösterna där är riktiga röster och måste finnas i totalen."""
        self.assertEqual(self.d["kommunTotalt"]["giltiga"]["2010"], 320)
        self.assertEqual(self.d["kommunTotalt"]["roster"]["M"]["2010"], 150)

    def test_ar_som_distriktet_inte_fanns_ar_null_inte_noll(self):
        """Skillnaden mellan "fanns inte" och "fick inga röster" är hela
        poängen när indelningen ändrats."""
        soder = self.rader["Söder"]
        self.assertIsNone(soder["roster"]["M"]["2010"])
        self.assertIsNone(soder["giltiga"]["2010"])
        self.assertEqual(soder["roster"]["M"]["2018"], 200)

    def test_parti_utan_roster_ett_ar_ar_noll_inte_null(self):
        """Norr fick ÖVR-röster 2010 men inga 2014 – och fanns båda åren."""
        self.assertEqual(self.rader["Norr"]["roster"]["ÖVR"]["2010"], 40)
        self.assertEqual(self.rader["Norr"]["roster"]["ÖVR"]["2014"], 0)

    def test_filen_innehaller_roster_inte_andelar(self):
        """Andelen räknas i webbläsaren, så att en fritt vald grupp
        distrikt kan summeras före andelen räknas."""
        text = json.dumps(self.d)
        self.assertNotIn("andel", text)
        self.assertEqual(self.rader["Norr"]["roster"]["M"]["2018"], 150)

    def test_jamforbarheten_foljer_valmyndigheten(self):
        self.assertTrue(self.rader["Norr"]["jamforbart"]["2010-2014"])
        self.assertFalse(self.rader["Norr"]["jamforbart"]["2014-2018"])

    def test_saknat_ar_gor_overgangen_ojamforbar(self):
        """Söder fanns inte 2014, så det finns ingen övergång att bedöma."""
        self.assertFalse(self.rader["Söder"]["jamforbart"]["2014-2018"])
        self.assertFalse(self.rader["Söder"]["jamforbart"]["2010-2014"])

    def test_nedlagt_distrikt_redovisas_for_sig(self):
        self.assertEqual(self.d["nedlagda"],
                         [{"kod": "13840102", "namn": "Gamla",
                           "sistaVal": 2014}])

    def test_partierna_ordnas_efter_senaste_valet_med_ovriga_sist(self):
        """S är störst 2018 trots att M var störst 2010; ÖVR är ingen
        politisk riktning utan en restpost och hamnar sist."""
        koder = [p["kod"] for p in self.d["partier"]]
        self.assertEqual(koder, ["S", "M", "ÖVR"])

    def test_partinamnen_skrivs_ut(self):
        namn = {p["kod"]: p["namn"] for p in self.d["partier"]}
        self.assertEqual(namn["M"], "Moderaterna")
        self.assertEqual(namn["S"], "Socialdemokraterna")

    def test_slug_och_overgangar(self):
        self.assertEqual(self.rader["Söder"]["slug"], "soder")
        self.assertEqual(self.d["overgangar"], ["2010-2014", "2014-2018"])

    def test_namnbyte_bevaras(self):
        """Heter distriktet något annat i ett äldre val ska det stå kvar,
        så att den som letar efter det gamla namnet hittar raden."""
        kallor = json.loads(json.dumps(self.KALLOR))
        kallor = {int(a): v for a, v in kallor.items()}
        kallor[2010]["distrikt"][0]["namn"] = "Norra distriktet"
        d = build_valresultat.bygg(Valindata(kallor, self.JAMFORBARHET))
        rad = [r for r in d["distrikt"] if r["namn"] == "Norr"][0]
        self.assertEqual(rad["tidigareNamn"], {"2010": "Norra distriktet"})


class TestKommunvalGranskning(unittest.TestCase):
    """hamta_valresultat kontrollerar varje år mot källans egna summor och
    avbryter hellre än att spara siffror som inte går ihop."""

    def rader(self, giltiga, rostande=0, roster=None):
        return [valdistrikt("13840101", "Norr", roster or {"M": 60, "S": 40},
                          giltiga, rostande=rostande)]

    def test_partisumma_som_inte_stammer_avbryter(self):
        with self.assertRaises(SystemExit):
            hamta_valresultat.granska(2018, self.rader(999), {})

    def test_rostande_som_inte_stammer_avbryter(self):
        with self.assertRaises(SystemExit):
            hamta_valresultat.granska(2018, self.rader(100, rostande=999), {})

    def test_ratt_summor_gar_igenom(self):
        hamta_valresultat.granska(2018, self.rader(100, rostande=100), {})

    def test_stort_otolkat_parti_avbryter(self):
        with self.assertRaises(SystemExit):
            hamta_valresultat.granska(2018, self.rader(100, rostande=100),
                                    {"Okänt parti": 40})

    def test_litet_otolkat_parti_gar_igenom(self):
        """Enstaka röster på ett parti som inte går att tolka blir ÖVR;
        granskningen antecknar det men avbryter inte."""
        import contextlib
        import io
        with contextlib.redirect_stdout(io.StringIO()) as ut:
            hamta_valresultat.granska(
                2018,
                self.rader(10000, rostande=10000,
                           roster={"M": 6000, "S": 4000}),
                {"Okänt parti": 3})
        self.assertIn("Okänt parti", ut.getvalue())
