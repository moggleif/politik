"""Efter valet: ersättare och ort."""

import importlib
import json
import unittest

from stod import ROT


class TestEfterValet(unittest.TestCase):
    def setUp(self):
        self.bev = importlib.import_module("build_efter_valet")
        self.uppdrag = importlib.import_module("efter_valet_uppdrag")
        self.kandidat = importlib.import_module("efter_valet_kandidat")

    def test_uppdrag_rad_ks_ordforande_och_vice(self):
        u = [
            {"organ": "Kommunstyrelsen", "roll": "ordförande", "kalla": {"typ": "beslut"}},
            {"organ": "Kommunstyrelsens arbetsutskott", "roll": "ersättare", "kalla": {"typ": "beslut"}},
            {"organ": "Nämnden för Teknik", "roll": "ordförande", "kalla": {"typ": "beslut"}},
            {"organ": "Nämnden för Kultur", "roll": "2:e vice ordförande",
             "kalla": {"typ": "närvarolista", "fran_forsta_motet": False}},
        ]
        r = self.uppdrag.uppdrag_rad(u)
        self.assertEqual(r["ks"], "ledamot")
        self.assertEqual(r["ksau"], "ersättare")
        self.assertEqual(r["ordforande"], [{"organ": "Kommunstyrelsen", "senare": False},
                                           {"organ": "Teknik", "senare": False}])
        self.assertEqual(r["vice"], [{"organ": "Kultur", "ordning": "2:e", "senare": True}])

    def test_sakerhetsord(self):
        self.assertIsNone(self.kandidat.sakerhetsord(None))
        self.assertEqual(self.kandidat.sakerhetsord("bestämd (protokoll)"), "bestämd")
        self.assertEqual(self.kandidat.sakerhetsord("möjlig"), "möjlig")

    def test_filen_ar_reproducerbar_och_listorna_i_ordning(self):
        fil = json.loads((ROT / "docs" / "data-efter-valet.json").read_text(encoding="utf-8"))
        personer = self.bev.personer_per_plats()
        styre = self.bev.las("styre.json")
        self.assertEqual([self.bev.bygg_val(v["ar"], personer, styre) for v in fil["val"]], fil["val"])
        for v in fil["val"]:
            for p in v["partier"]:
                platser = [r["plats"] for r in p["rader"]]
                self.assertEqual(platser, sorted(platser))
                self.assertEqual(sum(1 for r in p["rader"] if r["vald"]), p["mandat"])


class TestEfterValetErsattareOchOrt(unittest.TestCase):
    def setUp(self):
        self.bev = importlib.import_module("build_efter_valet")
        self.uppdrag = importlib.import_module("efter_valet_uppdrag")
        self.kandidat = importlib.import_module("efter_valet_kandidat")

    def test_ort_ur_uppgiftsraden(self):
        """Ordningen i uppgiftsraden skiljer mellan partier; orten känns igen på namnet."""
        self.assertEqual(self.kandidat.ort_ur({"ort": "Kungsbacka", "uppgift": "59, Kolla, Kommunalråd"}), "Kolla")
        self.assertEqual(self.kandidat.ort_ur({"uppgift": "undersköterska/omsorgsassistans, Vallda"}), "Vallda")
        self.assertEqual(self.kandidat.ort_ur({"uppgift": "kommunalråd, Kullavik, 55 år"}), "Kullavik")
        self.assertEqual(self.kandidat.ort_ur({"uppgift": "57 år, trädgårdsmästare, Onsala"}), "Onsala")
        self.assertEqual(self.kandidat.ort_ur({"uppgift": "72 år, Frillesås, Pensionär"}), "Frillesås")
        self.assertEqual(self.kandidat.ort_ur({"uppgift": "lärare. Frillesås"}), "Frillesås")
        self.assertIsNone(self.kandidat.ort_ur({"uppgift": "72 år, Lantbrukare"}))     # ingen ort angiven
        self.assertIsNone(self.kandidat.ort_ur({"uppgift": "54 år"}))
        self.assertIsNone(self.kandidat.ort_ur({"uppgift": "Systemutvecklare"}))    # bara yrke angivet
        self.assertEqual(self.kandidat.ort_ur({"uppgift": "Köpman, 80 år, Kullavik"}), "Kullavik")
        self.assertIsNone(self.kandidat.ort_ur({"uppgift": None}))

    def test_samma_organ_med_och_utan_ordning_blir_en_rad(self):
        u = [
            {"organ": "Valnämnden", "roll": "vice ordförande", "kalla": {"typ": "närvarolista", "fran_forsta_motet": True}},
            {"organ": "Valnämnden", "roll": "1:e vice ordförande", "kalla": {"typ": "närvarolista", "fran_forsta_motet": False}},
        ]
        self.assertEqual(self.uppdrag.uppdrag_rad(u)["vice"], [{"organ": "Valnämnden", "ordning": "1:e", "senare": False}])

    def test_ersattare_ur_valmyndighetens_fil(self):
        hke = importlib.import_module("hamta_kf_ersattare")
        csvtext = ("﻿;Valmyndigheten 2026-10-30 15:51:25\r"
                   "Valtyp;Val till;Länskod;Län;Kommunkod;Kommun;Valkretskod;Valkrets;Partikod;Partiförkortning;Partibeteckning;"
                   "Mandat (invalsordning);Ersättargrupp;Namn ledamot;Kandidatnummer ledamot;Personvald;Ersättarordning;"
                   "Kandidatnummer ersättare;Namn ersättare;Personvald ersättare;Valtillfälle\r"
                   "KF;Kommunfullmäktige i Kungsbacka kommun;13;Hallands län;84;Kungsbacka;;;0001;M;Moderaterna;1;1;Lisa Andersson;1;;1;41;Paul Blomdahl;;V\r"
                   "KF;Kommunfullmäktige i Kungsbacka kommun;13;Hallands län;84;Kungsbacka;;;0001;M;Moderaterna;2;1;Emanuel Forsell;2;;1;41;Paul Blomdahl;;V\r"
                   "KF;Kommunfullmäktige i Kungsbacka kommun;13;Hallands län;84;Kungsbacka;;;0001;M;Moderaterna;1;1;Lisa Andersson;1;;2;42;Ulrika Nyhlén;Ja;V\r"
                   "KF;Kommunfullmäktige i Varberg kommun;13;Hallands län;83;Varberg;;;0001;M;Moderaterna;1;1;Någon Annan;9;;1;99;Okänd Person;;V\r")
        per_parti = {"M": [{"plats": 1, "namn": "Lisa Andersson"}, {"plats": 23, "namn": "Paul Blomdahl"},
                           {"plats": 25, "namn": "Ulrika Nyhlen"}]}
        rader, per = hke.ersattare_ur_csv(csvtext.encode("utf-8"), per_parti)
        self.assertEqual(per, "2026-10-30")
        self.assertEqual([(r["ordning"], r["listplats"], r["personvald"]) for r in rader], [(1, 23, False), (2, 25, True)])

    def test_tjanstgorande_ersattare_i_ks_blir_ersattare(self):
        bvt = importlib.import_module("bygg_valdes_till")
        import unittest.mock as mock
        narvaro = {"poster": [{"period": "2019–2022", "slug": "ks", "organ": "Kommunstyrelsen", "datum": "2021-01-19",
                               "utlasning": [], "flera_moten": [{"datum": "2021-01-19", "utlasning": [
                                   {"namn": "Lisa Andersson", "parti": "M", "roll": "ledamot", "titel": "ordförande"},
                                   {"namn": "Franklin Eck", "parti": "M", "roll": "tjänstgörande ersättare", "titel": None}]}]},
                              {"period": "2019–2022", "slug": "vo", "organ": "Nämnden för Vård & Omsorg", "datum": "2019-02-01",
                               "utlasning": [], "flera_moten": [{"datum": "2019-02-01", "utlasning": [
                                   {"namn": "Någon Ersättare", "parti": "M", "roll": "tjänstgörande ersättare", "titel": None}]}]}]}
        with mock.patch("json.loads", return_value=narvaro):
            u = bvt.uppdrag_ur_narvaro("2019–2022")
        roller = {(x["namn"], x["organ"]): x["roll"] for x in u}
        self.assertEqual(roller, {("Lisa Andersson", "Kommunstyrelsen"): "ordförande",
                                  ("Franklin Eck", "Kommunstyrelsen"): "ersättare"})   # nämndens ersättare tas inte med
