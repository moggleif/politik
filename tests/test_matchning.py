"""Matchningen av kandidater mellan valen, och vad de valdes till."""

import ast
import json
import unittest

from stod import ROT, ladda

grund = ladda("matchning_grund")
lankar = ladda("matchning_lankar")
valdes_till_kallor = ladda("valdes_till_kallor")


class TestMatchning(unittest.TestCase):
    """Förslag till namn på platser där Valmyndigheten gallrat namnet."""

    def kand(self, plats, alder, uppgift, **falt):
        """En kandidat; kon och namn som nyckelord."""
        return {"val": 0, "parti": "M", "plats": plats, "namn": falt.get("namn"), "alder": alder,
                "kon": falt.get("kon"),
                "ord": grund.ord_ur({"uppgift": uppgift}), "uppgift": uppgift}

    def test_poang_alder_ort_och_kon(self):
        a = self.kand(1, 49, "49 år, Trädgårdsmästare, Onsala", kon="K")
        b = self.kand(2, 53, "53 år, trädgårdsmästare, Onsala")
        self.assertEqual(lankar.poang(a, b), 3 + 2 + 2)           # ålder +4, två gemensamma ord
        self.assertIsNone(lankar.poang(a, self.kand(3, 60, "60 år, Onsala")))   # fel ålder
        self.assertIsNone(lankar.poang(a, self.kand(4, 53, "53 år", kon="M")))      # fel kön
        self.assertEqual(lankar.poang(a, self.kand(5, 54, "54 år, Onsala")), 1 + 2)   # +5 år: avdrag

    def test_lanka_kraver_omsesidigt_basta_par_med_marginal(self):
        a = [self.kand(1, 40, "40 år, Lärare, Åsa"), self.kand(2, 40, "40 år, Lärare, Åsa")]
        b = [self.kand(1, 44, "44 år, Lärare, Åsa")]
        self.assertEqual(lankar.lanka(a, b, 5, 3), [])      # två lika bra: ingen länk
        a2 = [self.kand(1, 40, "40 år, Lärare, Åsa"), self.kand(2, 41, "41 år, Ingenjör, Onsala")]
        ut = lankar.lanka(a2, b, 5, 3)
        self.assertEqual([(x["plats"], y["plats"], g) for x, y, _, g in ut], [(1, 1, "stark")])

    def test_logg_med_och_utan_lopnummer(self):
        text = "Närvarologg för ledamöter\n1 Lisa Andersson (M)\n2 Emanuel Forsell (M)\n3 Ulrika Landergren (FP)\n"
        hamta_kf_logg = ladda("hamta_kf_logg")
        text = text.replace("Närvarologg för ledamöter", "Närvarologg för ledamöter")
        self.assertEqual([(p["namn"], p["parti"]) for p in hamta_kf_logg.logg(text)],
                         [("Lisa Andersson", "M"), ("Emanuel Forsell", "M"), ("Ulrika Landergren", "L")])

    def test_sparad_fil_kalibrering_och_avvisade(self):
        d = json.loads((ROT / "data" / "matchning" / "forslag.json").read_text(encoding="utf-8"))
        s = d["kalibrering"]["stark"]
        self.assertGreaterEqual(s["rätt"] / s["totalt"], 0.9)       # 'stark' ska ha minst 90 % rätt mot facit
        avvisade = {(r["parti"], r["listplats"]) for r in d["valda"]["2014"] if "avvisat_forslag" in r}
        self.assertEqual(avvisade, {("L", 5), ("M", 20)})   # V 2 var en stavningsskillnad (Thorbjörnson/Thorbjörnsson)
        for r in d["valda"]["2014"]:
            if r["grund"] == "spår + närvarologg":
                self.assertTrue(r["namn_forslag"])


    def test_bestamda_platser_sprids_langs_sparet(self):
        d = json.loads((ROT / "data" / "matchning" / "forslag.json").read_text(encoding="utf-8"))
        beslut = {(b["val"], b["parti"], b["plats"]): b["namn"] for b in d["bestamda_platser"]}
        self.assertEqual(beslut, {(2014, "M", 5): "Per Ödman", (2018, "M", 1): "Hans Forsberg",
                                  (2018, "S", 9): "Maj-Britt Rane-Andersson", (2018, "SD", 3): "Tommy Bech",
                                  (2018, "V", 1): "Maria Rasmussen", (2018, "V", 2): "Kristina Rasmussen",
                                  (2018, "M", 12): "Charlotte Wallenstein", (2018, "M", 7): "Ulric Björck",
                                  (2018, "M", 8): "Kalle Påsse Sundvall", (2018, "M", 15): "Franklin Eck"})
        hf = next(s for s in d["spar"] if s["namn"] == "Hans Forsberg")
        self.assertEqual([(p["val"], p["plats"], p["alder"]) for p in hf["platser"]],
                         [(2010, 2, 46), (2014, 1, 50), (2018, 1, 54)])     # +4 år per val
        self.assertEqual([p["sakerhet"] for p in hf["platser"]], ["möjlig", "möjlig", "bestämd"])
        v14 = next(r for r in d["valda"]["2014"] if r["parti"] == "M" and r["listplats"] == 5)
        self.assertEqual((v14["namn_forslag"], v14["sakerhet"]), ("Per Ödman", "bestämd"))


    def test_loggordning_2014_verifierad_och_komplett(self):
        d = json.loads((ROT / "data" / "matchning" / "forslag.json").read_text(encoding="utf-8"))
        k = d["loggordning_kontroll"]["2014"]
        self.assertGreaterEqual(k["kanda"], 30)
        self.assertEqual(k["stammer"], k["kanda"])             # regeln stämde för alla kända namn
        v = d["valda"]["2014"]
        self.assertEqual(sum(1 for r in v if r["namn_forslag"]), 61)
        m = {r["listplats"]: r["namn_forslag"] for r in v if r["parti"] == "M"}
        self.assertEqual((m[5], m[9], m[19]), ("Per Ödman", "Franklin Eck", "Thure Sandén"))


    def test_loggplats_2018_ersattare_ar_inte_valda(self):
        d = json.loads((ROT / "data" / "matchning" / "forslag.json").read_text(encoding="utf-8"))
        v = {(r["parti"], r["listplats"]): r for r in d["valda"]["2018"]}
        self.assertEqual(v[("S", 2)]["namn_forslag"], "Johan Tolinsson")
        self.assertEqual(v[("SD", 9)]["namn_forslag"], "Thord Brynielsson")
        for plats, innehavare in ((("C", 4), "Henrik Arnesson"), (("L", 2), "Max Ramström"), (("S", 6), "Kent Stenhammar")):
            self.assertIsNone(v[plats]["namn_forslag"])             # ersättare: ingen vald, bara innehavare
            self.assertEqual(v[plats]["innehavare_logg"], innehavare)
        kontroll = d["loggordning_kontroll"]["2018"]
        self.assertGreaterEqual(kontroll["stammer"] / kontroll["kanda"], 0.9)


    def test_2010_loggplats_och_oberoende_alderskontroll(self):
        d = json.loads((ROT / "data" / "matchning" / "forslag.json").read_text(encoding="utf-8"))
        v = {(r["parti"], r["listplats"]): r for r in d["valda"]["2010"]}
        self.assertEqual(v[("M", 1)]["namn_forslag"], "Per Ödman")
        self.assertEqual(v[("M", 5)]["namn_forslag"], "Per Stenberg")
        self.assertIsNone(v[("M", 19)]["namn_forslag"])
        self.assertEqual(v[("M", 19)]["innehavare_logg"], "Anders Ekström")
        k = d["loggordning_kontroll"]["2010"]
        self.assertEqual(k["stammer"], k["kanda"])
        # Samma person i 2010 och 2014: ålder +4 år (±1) – oberoende av hur namnen togs fram.
        a14 = {(r["parti"], r["namn_forslag"]): r["alder"] for r in d["valda"]["2014"] if r["namn_forslag"]}
        jamfort = 0
        for r in d["valda"]["2010"]:
            if r["namn_forslag"] and (r["parti"], r["namn_forslag"]) in a14:
                jamfort += 1
                self.assertLessEqual(abs(a14[(r["parti"], r["namn_forslag"])] - 4 - r["alder"]), 1, r)
        self.assertGreaterEqual(jamfort, 15)


    def test_oberoende_kontroller_hittar_inga_fel(self):
        d = json.loads((ROT / "data" / "matchning" / "kontroller.json").read_text(encoding="utf-8"))
        for ar, k in d.items():
            self.assertNotIn(False, [ast.literal_eval(x)[1] for x in k["resultat"]["B_kon"]], ar)       # inga könsavvikelser
            for a in k["avvikelser"]:
                self.assertEqual((a[0], a[4]), ("ålder", "Kenth Wallin"), a)                   # enda avvikelse: källfel hos Wallin
        # Renée Sylvan på S 48 2018 (man) togs bort efter kön-kontrollen
        b = json.loads((ROT / "data" / "matchning" / "bekraftade.json").read_text(encoding="utf-8"))["platser"]
        self.assertNotIn(("S", 2018, 48), {(x["parti"], x["val"], x["plats"]) for x in b})


class TestValdesTill(unittest.TestCase):
    """Kopplingen vald → uppdrag (KS, KSAU, nämndernas ordförande och vice)."""

    def test_organgrupper(self):
        g = valdes_till_kallor.organgrupp
        self.assertEqual(g("Kommunstyrelsen"), ("KS", "Kommunstyrelsen"))
        self.assertEqual(g("Kommunstyrelsens arbetsutskott 2015-2018")[0], "KSAU")
        self.assertEqual(g("Nämnden för Teknik")[0], "nämnd")
        self.assertIsNone(g("Teknik, arbetsutskott"))          # nämndernas egna utskott ingår inte
        self.assertIsNone(g("Patientnämnd Halland"))           # externa nämnder ingår inte
        self.assertIsNone(g("Eksta Bostadsaktiebolag"))

    def test_2022_ar_komplett_ur_besluten(self):
        d = json.loads((ROT / "data" / "valdes_till" / "2022.json").read_text(encoding="utf-8"))
        rader = [(p["parti"], p["namn"], u["organ"], u["roll"]) for p in d["personer"] for u in p["uppdrag"]]
        ks = [r for r in rader if r[2] == "Kommunstyrelsen"]
        self.assertEqual(sum(1 for r in ks if r[3] == "ledamot"), 15)
        self.assertEqual(sum(1 for r in ks if r[3] == "ersättare"), 15)   # Ermin Škorić föll tidigare bort
        self.assertIn(("M", "Lisa Andersson", "Kommunstyrelsen", "ordförande"), rader)
        self.assertIn(("M", "Lisa Andersson", "Kommunstyrelsens arbetsutskott", "ordförande"), rader)
        ordf_namnder = {r[2] for r in rader if r[3] == "ordförande" and r[2] not in ("Kommunstyrelsen", "Kommunstyrelsens arbetsutskott")}
        self.assertGreaterEqual(len(ordf_namnder), 11)
        self.assertEqual(d["luckor"]["utan_listplats"], [])      # alla är knutna till en plats på valsedeln
        lisa = next(p for p in d["personer"] if p["namn"] == "Lisa Andersson")
        self.assertEqual((lisa["listplats"], lisa["vald"]), (1, True))

    def test_2026_ur_fullmaktiges_beslut_utan_ksau(self):
        d = json.loads((ROT / "data" / "valdes_till" / "2026.json").read_text(encoding="utf-8"))
        rader = [(p["parti"], p["namn"], u["organ"], u["roll"]) for p in d["personer"] for u in p["uppdrag"]]
        ks = [r for r in rader if r[2] == "Kommunstyrelsen"]
        self.assertEqual(sum(1 for r in ks if r[3] == "ledamot"), 15)
        self.assertEqual(sum(1 for r in ks if r[3] == "ersättare"), 15)
        self.assertIn(("S", "Ermin Škorić", "Kommunstyrelsen", "ledamot"), rader)
        self.assertIn(("M", "Marianne Pleijel", "Nämnden Kultur & Fritid", "ordförande"), rader)
        self.assertFalse([r for r in rader if r[2] == "Kommunstyrelsens arbetsutskott"])   # väljs 2027-01-12
        self.assertEqual(d["luckor"]["utan_listplats"], [])

    def test_2018_narvaro_markerar_senare_byten(self):
        d = json.loads((ROT / "data" / "valdes_till" / "2018.json").read_text(encoding="utf-8"))
        rader = {(p["namn"], u["organ"], u["roll"]): u for p in d["personer"] for u in p["uppdrag"]}
        self.assertEqual(d["kalla"].split()[0], "närvarolistor")
        self.assertTrue(rader[("Lisa Andersson", "Kommunstyrelsen", "ordförande")]["kalla"]["fran_forsta_motet"])
        # Vård & Omsorg: Björck vid första mötet, Lisa Andersson först senare
        self.assertTrue(rader[("Ulric Björck", "Nämnden för Vård & Omsorg", "ordförande")]["kalla"]["fran_forsta_motet"])
        self.assertFalse(rader[("Lisa Andersson", "Nämnden för Vård & Omsorg", "ordförande")]["kalla"]["fran_forsta_motet"])
