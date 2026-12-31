"""Uppdragen, fullmäktiges val och personfilen."""

import json
import unittest

from stod import ROT, ladda

hamta_uppdrag = ladda("hamta_uppdrag")
hamta_kf_val = ladda("hamta_kf_val")
bygg_personer = ladda("bygg_personer")
personer_grund = ladda("personer_grund")


ORG_HTML = """
<h1>Kommunstyrelse</h1>
<p><strong>Mandatperiod: </strong> 2023-01-01 - 2026-12-31 </p>
<h2>Uppdrag <small>(2 st)</small></h2>
<table id="engagementTable"><thead><tr>
<th>Efternamn</th><th>Förnamn</th><th>Parti</th><th>Uppdrag</th><th>Ordningsnummer</th>
</tr></thead><tbody>
<tr><td><a href="/person/aaaaaaaa-aaaa-aaaa-aaaa-aaaaaaaaaaaa">Ek</a></td>
<td><a href="/person/aaaaaaaa-aaaa-aaaa-aaaa-aaaaaaaaaaaa">Eva</a></td>
<td><a href="/parti/bbbbbbbb-bbbb-bbbb-bbbb-bbbbbbbbbbbb">M</a></td>
<td>Ordförande</td><td>1</td></tr>
<tr><td><a href="/person/cccccccc-cccc-cccc-cccc-cccccccccccc">Lind</a></td>
<td><a href="/person/cccccccc-cccc-cccc-cccc-cccccccccccc">Lars</a></td>
<td></td><td>Ledamot</td><td>2</td></tr>
</tbody></table>
"""


class TestUppdragParsning(unittest.TestCase):
    """Troman-sidorna: facit räknat för hand ur påhittad HTML."""

    def test_organisationssida(self):
        s = hamta_uppdrag.organisationssida(ORG_HTML)
        self.assertEqual(s["mandatperiod"], ["2023-01-01", "2026-12-31"])
        self.assertEqual(s["antal_enligt_sidan"], 2)
        self.assertEqual(s["uppdrag"][0]["uppdrag"], "Ordförande")
        self.assertEqual(s["uppdrag"][0]["parti"], "M")
        self.assertEqual(s["uppdrag"][0]["person_id"], "aaaaaaaa-aaaa-aaaa-aaaa-aaaaaaaaaaaa")
        # Tomt är inte noll: en person utan parti får None, inte en tom sträng.
        self.assertIsNone(s["uppdrag"][1]["parti"])
        self.assertEqual(s["uppdrag"][1]["ordningsnummer"], 2)

    def test_antalet_rader_maste_stamma_med_sidans_egna_siffra(self):
        with self.assertRaises(SystemExit):
            hamta_uppdrag.organisationssida(ORG_HTML.replace("(2 st)", "(3 st)"))

    def test_oväntade_kolumner_avbryter(self):
        with self.assertRaises(SystemExit):
            hamta_uppdrag.organisationssida(ORG_HTML.replace("Förnamn", "Tilltalsnamn"))

    def test_personsida(self):
        html = """<h1>Eva Ek</h1>
        <table><tr><th>Organisation</th><th>Uppdrag</th><th>Start</th><th>Slut</th></tr>
        <tr><td>Kommunstyrelse</td><td>Ordförande</td><td>2023-01-01</td><td>2026-12-31</td></tr></table>
        <table><tr><th>Organisation</th><th>Uppdrag</th><th>Parti</th><th>Start</th><th>Slut</th></tr>
        <tr><td>Kommunfullmäktige</td><td>Ledamot</td><td>M</td><td>2018-10-15</td><td>2022-10-14</td></tr></table>"""
        p = hamta_uppdrag.personsida(html)
        self.assertEqual(p["namn"], "Eva Ek")
        self.assertEqual(p["uppdrag"][0]["organisation"], "Kommunstyrelse")
        self.assertEqual(p["uppdragshistorik"][0]["slut"], "2022-10-14")

    def test_sparad_fil_har_ordforande_i_ks(self):
        filer = sorted((ROT / "data" / "uppdrag").glob("troman_*.json"))
        self.assertTrue(filer)
        d = json.loads(filer[-1].read_text(encoding="utf-8"))
        ks = next(o for o in d["organisationer"] if o["namn"] == "Kommunstyrelse")
        self.assertEqual(ks["antal_enligt_sidan"], len(ks["uppdrag"]))
        self.assertIn("Ordförande", {r["uppdrag"] for r in ks["uppdrag"]})
        for o in d["organisationer"]:
            for r in o["uppdrag"]:
                self.assertIn(r["person_id"], d["personer"])


KF_TEXT = """§ 7 Dnr 2022-1
Val av ledamöter, ersättare, ordförande och vice ordförande till
byggnadsnämnden 2023-01-01–2026-12-31
Beslut
Ledamöter Eva Ek M
Lars Lind S
Daniel Hogner
Justerare Expedierat/bestyrkt
Sida 2
Kommunfullmäktige
Datum
2022-12-06
Ersättare Kim Ås C
Ordförande Eva Ek M
Förste vice ordförande Lars Lind S
Beslutsunderlag
Valberedningens förslag 2022-11-22, § 3
§ 8 Dnr 2022-2
Redovisning av inkomna skrivelser
Beslut
Ordförande Anders Ekström (M) prövar om fullmäktige kan notera
"""


class TestKfValProtokoll(unittest.TestCase):
    """Valbeslut ur fullmäktiges protokoll: facit räknat för hand."""

    def test_roller_namn_och_parti(self):
        b = hamta_kf_val.valbeslut(KF_TEXT)
        self.assertEqual(len(b), 1)   # § 8 är brödtext, inget valbeslut
        p = [(x["roll"], x["namn"], x["parti"], x["ordning"]) for x in b[0]["poster"]]
        self.assertEqual(p, [
            ("ledamot", "Eva Ek", "M", 1),
            ("ledamot", "Lars Lind", "S", 2),
            ("ledamot", "Daniel Hogner", None, 3),   # parti saknas: None, inte ""
            ("ersättare", "Kim Ås", "C", 1),          # sidbrytningen stör inte
            ("ordförande", "Eva Ek", "M", 1),
            ("1:e vice ordförande", "Lars Lind", "S", 1),
        ])
        self.assertEqual(b[0]["paragraf"], 7)
        self.assertEqual(b[0]["dnr"], "2022-1")

    def test_flera_ordforande_avbryter(self):
        b = hamta_kf_val.valbeslut(KF_TEXT.replace("Förste vice ordförande Lars Lind S",
                                                   "Ordförande Lars Lind S"))
        with self.assertRaises(SystemExit):
            hamta_kf_val.granska("2022-12-06", b)

    def test_sparade_filer(self):
        def ordf(datum, org):
            d = json.loads((ROT / "data" / "uppdrag" / f"kf_val_{datum}.json").read_text(encoding="utf-8"))
            b = next(x for x in d["beslut"] if org in x["rubrik"])
            return [(p["namn"], p["parti"]) for p in b["poster"] if p["roll"] == "ordförande"]
        self.assertEqual(ordf("2022-12-06", "kommunstyrelsen"), [("Lisa Andersson", "M")])
        self.assertEqual(ordf("2014-12-09", "Kommunstyrelsen"), [("Hans Forsberg", "M")])
        self.assertEqual(ordf("2026-12-08", "kommunstyrelsen"), [("Lisa Andersson", "M")])

    def test_versal_med_hacek_i_efternamnet(self):
        # "Ermin Škorić S" föll tidigare bort ur KS-listorna 2022 och 2026.
        self.assertEqual(hamta_kf_val.namn_och_parti("Ermin Škorić S"), ("Ermin Škorić", "S"))


class TestPersonfil(unittest.TestCase):
    """Personfilen: ihopparning på namn inom partiet, facit för hand."""

    KAND = {2022: {"partier": [{"namn": "Moderaterna", "listor": [{
        "listnamn": "Kungsbacka", "listnummer": "1", "kandidater": [
            {"plats": 1, "namn": "Eva Ek", "samtycke": True, "uppgift": "50 år"},
            {"plats": 2, "namn": "Ermin Škorić", "samtycke": True, "uppgift": "40 år"}]}]}]}}
    BESLUT = {"kf/2022-12-06": {"beslut": [{
        "paragraf": 194, "dnr": "x",
        "rubrik": "Val av ledamöter, ersättare, ordförande och vice ordförande till kommunstyrelsen 2023-01-01–2026-12-31",
        "poster": [
            {"roll": "ledamot", "ordning": 1, "namn": "Eva Ek", "parti": "M"},
            {"roll": "ordförande", "ordning": 1, "namn": "Eva Ek", "parti": "M"},
            {"roll": "ledamot", "ordning": 2, "namn": "Ermin Skoric", "parti": "M"},
            {"roll": "ledamot", "ordning": 3, "namn": "Eva Ek", "parti": "S"}],
        "ej_tolkade": []}]}}
    TROMAN = {"organisationer": [{"uppdrag": [
        {"fornamn": "Eva", "efternamn": "Ek", "person_id": "id-ek-s", "parti": "S"},
        {"fornamn": "Ermin", "efternamn": "Skoric", "person_id": "id-skoric", "parti": "M"}]}]}

    def setUp(self):
        self.ut = bygg_personer.bygg(personer_grund.Parti("Moderaterna", "M"),
                                      personer_grund.Kallor(self.KAND, self.BESLUT, self.TROMAN))
        self.p = {p["namn"]: p for p in self.ut["personer"]}

    def test_stavningsvarianter_ar_en_person(self):
        sk = self.p["Ermin Škorić"]
        self.assertEqual(sk["namnvarianter"], ["Ermin Škorić", "Ermin Skoric"])
        self.assertEqual(len(sk["kandidaturer"]), 1)
        self.assertEqual(len(sk["uppdrag"]), 1)

    def test_andra_partier_tas_inte_med(self):
        self.assertEqual(len(self.p["Eva Ek"]["uppdrag"]), 2)   # M-raderna, inte S-raden

    def test_organisation_och_period(self):
        u = self.p["Eva Ek"]["uppdrag"][0]
        self.assertEqual(u["organisation"], "Kommunstyrelsen")
        self.assertEqual(u["mandatperiod"], "2023–2026")

    def test_troman_bekraftar_bara_samma_parti(self):
        self.assertTrue(self.p["Ermin Škorić"]["troman"]["funnen"])
        ek = self.p["Eva Ek"]["troman"]
        self.assertFalse(ek["funnen"])
        self.assertEqual(ek["annan_med_samma_namn"]["parti"], ["S"])

    def test_perioder_med_luckor_syns(self):
        per = {p["val"]: p for p in self.ut["perioder"]}
        self.assertEqual(per[2018]["valbeslut"], "saknas")
        self.assertEqual(per[2022]["valbeslut"], "saknas")   # ks/2023-01-10 saknas i testdatat
        self.assertIn("2018", per[2018]["anledning"])
        self.assertEqual(per[2026]["valbeslut"], "saknas")   # kf/2026-12-08 saknas i testdatat

    def test_organisation_ur_rubriker(self):
        o = personer_grund.organisation
        self.assertEqual(o("Val av ledamöter, ersättare, ordförande och vice ordförande till nämnden för Teknik 2023-01-01–2026-12-31"), "Nämnden för Teknik")
        self.assertEqual(o("Kommunstyrelsen 2015-01-01-2018-12-31"), "Kommunstyrelsen")
        self.assertEqual(o("Val av ledamöter, ersättare, ordförande och vice ordförande till nämnden Kultur & Fritid för 2027-01-01–2030-12-31"), "Nämnden Kultur & Fritid")
        self.assertEqual(o("Val av ledamöter, suppleanter och ordförande till Tempohus Kungsbacka AB"), "Tempohus Kungsbacka AB")
        self.assertIsNone(o("Val av revisorer i donationsstiftelser som förvaltas av kommunen 2023-01-01–2026-12-31"))

    def test_sparad_fil(self):
        d = json.loads((ROT / "data" / "personer" / "moderaterna.json").read_text(encoding="utf-8"))
        lisa = next(p for p in d["personer"] if p["namn"] == "Lisa Andersson")
        # 2010–2018 kommer ur matchningen (bekräftad), 2022/2026 ur Valmyndighetens lista; alla fem valdes.
        self.assertEqual({k["val"] for k in lisa["kandidaturer"]}, {2010, 2014, 2018, 2022, 2026})
        self.assertTrue(all(k["vald"] for k in lisa["kandidaturer"]))
        self.assertEqual({k["val"]: k["plats"] for k in lisa["kandidaturer"]},
                         {2010: 4, 2014: 2, 2018: 2, 2022: 1, 2026: 1})
        self.assertIn(("Kommunstyrelsen", "ordförande", "2023–2026"),
                      {(u["organisation"], u["roll"], u["mandatperiod"]) for u in lisa["uppdrag"]})
