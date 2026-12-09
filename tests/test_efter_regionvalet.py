"""Tester för sidan Efter regionvalet: valförteckningens tolkning, kopplingen
av namn till platser och bygget av docs/data-efter-regionvalet.json.

Indata är små och påhittade, så att facit går att räkna för hand. Det sista
testet stämmer av mot de riktiga filerna i data/regionfullmaktige/.

Körs: python3 -m unittest tests.test_efter_regionvalet
"""

import json
import sys
import unittest
from pathlib import Path

ROT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROT / "scripts"))

import build_efter_regionvalet as bygg  # noqa: E402
import rf_matchning  # noqa: E402
import valforteckning  # noqa: E402

FORTECKNING = """6 (22)
Styrelse/nämnder
Regionstyrelse
Antal ledamöter: 3 + 2
Mandatperiod: 2023-01-01 – 2026-12-31
Ordförade M Anna Ek
1:e vice ordförande S Bo Ås
Page 23 of 53
7 (22)
Ledamöter SD Cia Berg
Ersättare M Dan Lund
C Eva Sten
Gemensamma nämnden för Hjälpmedel, gemensam
med länets kommuner
Antal ledamöter: 11 +11
(5 + 5 från Region Halland
1 + 1 från respektive kommun i länet)
Ordförande L Fia Nord
Vice ordförande S Gun Salih, Halmstad
(nomineras av
kommunerna, väljs av
regionen)
"""


def kandidat(plats, namn, uppgift="40 år, Halmstad", samtycke=True):
    return {"plats": plats, "namn": namn, "uppgift": uppgift, "samtycke": samtycke}


def ledamot(mandat, namn, **falt):
    """En ledamot i partiet M; inval, avgang och personvald som nyckelord."""
    return {"parti": "M", "mandat": mandat, "namn": namn, "invalsdatum": falt.get("inval"),
            "avgangsdatum": falt.get("avgang"), "personvald": falt.get("personvald", False)}


class TestValforteckning(unittest.TestCase):
    def setUp(self):
        self.block = valforteckning.block_ur(valforteckning.rena_rader(FORTECKNING))

    def test_block_fortsatter_over_sidbrytningen(self):
        rs = self.block[0]
        self.assertEqual(rs["organ"], "Regionstyrelse")
        self.assertEqual(rs["antal"], [3, 2])
        self.assertEqual(valforteckning.raknade(rs), [3, 2])
        self.assertEqual([p["roll"] for p in rs["poster"]],
                         ["ordförande", "1:e vice ordförande", "ledamot", "ersättare", "ersättare"])
        self.assertEqual(rs["poster"][4], {"roll": "ersättare", "parti": "C", "namn": "Eva Sten"})

    def test_namn_pa_tva_rader_parentes_och_tillagg(self):
        gemensam = self.block[1]
        self.assertEqual(gemensam["organ"], "Gemensamma nämnden för Hjälpmedel, gemensam med länets kommuner")
        self.assertEqual(gemensam["antal"], [11, 11])
        self.assertEqual(gemensam["poster"][1],
                         {"roll": "vice ordförande", "parti": "S", "namn": "Gun Salih", "tillagg": "Halmstad"})
        self.assertEqual(gemensam["ej_tolkade"], [])

    def test_rad_utan_parti_ar_ingen_post(self):
        self.assertIsNone(valforteckning.tolka_rad("Mandatperiod: 2023-01-01 – 2026-12-31"))
        self.assertIsNone(valforteckning.tolka_rad("Antal ledamöter: 9 + 5"))


class TestUtvaldaOrgan(unittest.TestCase):
    def test_avvikande_antal_avbryter(self):
        import extrahera_rf_uppdrag as ex
        block = [{"organ": "Regionstyrelse", "antal": [15, 11], "ej_tolkade": [],
                  "poster": [{"roll": "ledamot", "parti": "M", "namn": "Ada Berg"}]}]
        with self.assertRaises(SystemExit):
            ex.valda_organ(block)

    def test_gemensam_namnd_kontrolleras_mot_regionens_del(self):
        import extrahera_rf_uppdrag as ex
        poster = [{"roll": "ledamot", "parti": "S", "namn": f"Person {i}"} for i in range(6)]
        poster += [{"roll": "ersättare", "parti": "S", "namn": f"Ersättare {i}"} for i in range(5)]
        namn = "Patientnämnden Halland, gemensam med länets kommuner"
        ut = ex.valda_organ([{"organ": namn, "antal": [11, 11], "ej_tolkade": [], "poster": poster}])
        self.assertEqual((ut[0]["kortnamn"], ut[0]["antal"]), ("Patientnämnden", [6, 5]))


class TestMatchning(unittest.TestCase):
    def setUp(self):
        self.platser = [
            {**kandidat(1, "Margit Bik"), "lista": "A"},
            {**kandidat(2, "Charlotta Jonson"), "lista": "A"},
            {**kandidat(3, "Bobbo Nilsson"), "lista": "A"},
            {**kandidat(4, "Anna Andersson", "30 år, Varberg"), "lista": "A"},
            {**kandidat(5, "inte lämnat förklaring", "", samtycke=False), "lista": "A"},
            {**kandidat(1, "Anna Andersson", "60 år, Laholm"), "lista": "B"},
            {**kandidat(2, "Lars Larsson", "31år, Statsvetare"), "lista": "B"},
            {**kandidat(1, "Lars Larsson", "31 år, Statsvetare"), "lista": "C"},
        ]

    def test_fler_fornamn_i_valmyndighetens_fil_ar_sakert(self):
        self.assertEqual(rf_matchning.koppla("Anna Margit Bik", self.platser),
                         {"sakerhet": "säker", "platser": [("A", 1)]})

    def test_namnvariation_kopplas_som_osaker(self):
        self.assertEqual(rf_matchning.koppla("Charlotta Jonsson", self.platser),
                         {"sakerhet": "osäker", "platser": [("A", 2)]})

    def test_tilltalsnamn_som_inte_star_pa_valsedeln_kopplas_inte(self):
        self.assertEqual(rf_matchning.koppla("Lars-Göran Nilsson", self.platser)["skal"], "saknas")

    def test_samma_namn_med_olika_uppgift_ar_tvetydigt(self):
        self.assertEqual(rf_matchning.koppla("Anna Andersson", self.platser),
                         {"sakerhet": None, "skal": "tvetydig"})

    def test_samma_person_pa_tva_valsedlar_far_bada_platserna(self):
        self.assertEqual(rf_matchning.koppla("Lars Larsson", self.platser)["platser"], [("B", 2), ("C", 1)])

    def test_plats_utan_samtycke_kopplas_aldrig(self):
        self.assertEqual(rf_matchning.koppla("inte lämnat förklaring", self.platser)["skal"], "saknas")


class TestByggParti(unittest.TestCase):
    """Ett parti med två valsedlar, ett byte, en personvald och ett okopplat namn."""

    def setUp(self):
        self.parti = {"namn": "Moderaterna", "listor": [
            {"listnummer": "1", "listnamn": "Halland (Varberg)", "kandidater": [
                kandidat(1, "Ada Berg"), kandidat(2, "Bo Eklund"), kandidat(3, "Cia Holm"), kandidat(4, "Dan Lind")]},
            {"listnummer": "2", "listnamn": "Halland (Kungsbacka)", "kandidater": [
                kandidat(1, "Eva Ström"), kandidat(2, "Ada Berg")]},
        ]}
        self.kalla = {
            "led": [ledamot(1, "Ada Berg"), ledamot(2, "Bo Eklund", avgang="2023-05-09"),
                    ledamot(2, "Dan Lind", inval="2023-05-09"), ledamot(3, "Eva Ström", personvald=True),
                    ledamot(4, "Lars-Göran Nilsson")],
            "ers": [{"parti": "M", "grupp": 2, "ordning": 1, "namn": "Cia Holm"}],
            "uppdrag": {"beslut": [{"valda_organ": [
                {"kortnamn": "Regionstyrelsen", "slag": "styrelse", "poster": [
                    {"roll": "ordförande", "parti": "M", "namn": "Ada Berg"},
                    {"roll": "ersättare", "parti": "M", "namn": "Bo Ecklund"}]},
                {"kortnamn": "Psykiatri", "slag": "namnd", "poster": [
                    {"roll": "2:e vice ordförande", "parti": "M", "namn": "Eva Ström"},
                    {"roll": "ersättare", "parti": "M", "namn": "Per Okänd"}]}]}]},
        }
        self.p = bygg.bygg_parti(self.parti, self.kalla)
        self.varberg, self.kungsbacka = self.p["listor"]

    def test_valsedlarna_visas_var_for_sig(self):
        self.assertEqual([len(lista["rader"]) for lista in self.p["listor"]], [4, 2])
        self.assertEqual(self.p["mandat"], 4)

    def test_vald_som_inte_foljer_listordningen(self):
        """Plats 1 på Kungsbackas valsedel personvaldes; plats 3 på Varbergs blev ersättare."""
        self.assertEqual([r["vald"] for r in self.varberg["rader"]], [True, True, False, False])
        self.assertTrue(self.kungsbacka["rader"][0]["vald"])
        self.assertTrue(self.kungsbacka["rader"][0]["personvald"])

    def test_bytet_under_perioden(self):
        bo, dan = self.varberg["rader"][1], self.varberg["rader"][3]
        self.assertEqual(bo["avgick"], {"datum": "2023-05-09", "eftertradare": "Dan Lind"})
        self.assertEqual(dan["intradde"], {"datum": "2023-05-09", "efter": "Bo Eklund"})
        self.assertFalse(dan["vald"])

    def test_ersattare_med_grupp(self):
        self.assertEqual(self.varberg["rader"][2]["ersattare"], [{"grupp": 2, "ordning": 1}])

    def test_samma_person_pa_tva_valsedlar(self):
        ada_v, ada_k = self.varberg["rader"][0], self.kungsbacka["rader"][1]
        for ada in (ada_v, ada_k):
            self.assertEqual(ada["styrelse"], "ledamot")
            self.assertEqual(ada["ordforande"], [{"organ": "Regionstyrelsen"}])
        self.assertEqual(ada_v["ocksaPa"], [{"lista": "2", "plats": 2}])

    def test_osaker_koppling_marks_och_okopplade_listas(self):
        self.assertEqual(self.varberg["rader"][1]["styrelse"], "ersättare")
        self.assertEqual(self.varberg["rader"][1]["osakra"], ["Regionstyrelsen, ersättare: »Bo Ecklund« i källan"])
        self.assertEqual(self.kungsbacka["rader"][0]["vice"], [{"organ": "Psykiatri", "ordning": "2:e"}])
        self.assertEqual(self.p["okopplade"], [
            {"namn": "Lars-Göran Nilsson", "skal": "saknas", "som": "ledamot i regionfullmäktige"}])

    def test_utan_beslut_ar_uppdragen_tomma_inte_nej(self):
        p = bygg.bygg_parti(self.parti, {**self.kalla, "uppdrag": None})
        rad = p["listor"][0]["rader"][0]
        self.assertEqual((rad["styrelse"], rad["au"], rad["ordforande"]), (None, None, []))


class TestDatafilen(unittest.TestCase):
    def test_filen_ar_reproducerbar(self):
        fil = json.loads((ROT / "docs" / "data-efter-regionvalet.json").read_text(encoding="utf-8"))
        self.assertEqual([bygg.bygg_val(v["ar"]) for v in fil["val"]], fil["val"])
        fixtur = json.loads((ROT / "tests" / "fixtures" / "data" / "data-efter-regionvalet.json").read_text("utf-8"))
        self.assertEqual(fixtur["val"], fil["val"])

    def test_mandaten_ar_71_och_uppdragen_beslutade_bara_2022(self):
        fil = json.loads((ROT / "docs" / "data-efter-regionvalet.json").read_text(encoding="utf-8"))
        for v in fil["val"]:
            self.assertEqual(sum(p["mandat"] for p in v["partier"]), 71)
            self.assertEqual(v["uppdragStatus"], "komplett" if v["ar"] == 2022 else "ejBeslutat")
            for p in v["partier"]:
                for lista in p["listor"]:
                    platser = [r["plats"] for r in lista["rader"]]
                    self.assertEqual(platser, list(range(1, len(platser) + 1)))


if __name__ == "__main__":
    unittest.main()
