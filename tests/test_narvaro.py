"""Närvarolistorna och kopplingarna till kandidaturerna."""

import json
import unittest

from stod import ROT, ladda

personer_kopplingar = ladda("personer_kopplingar")
hamta_narvaro = ladda("hamta_narvaro")


NARV_BLOCK = """Beslutande Ledamöter Tjänstgörande ersättare
Thure Sandén (M), Ordförande Richard Hansson (C) ersätter Mårten
Heinrich Kaufmann (C), Vice ordförande Carlquist (M)
Per Stenberg (M)
Thomas Lindqvist (L) ersätter Kenth
Daniel Hognert (M)
Wallin (SD)
Maj-Britt Rane Andersson (S), andra vice
ordförande
Eirik Langjord (L)"""



PARTI_AB = {"Moderaterna": "M", "Moderata Samlingspartiet": "M", "Arbetarepartiet-Socialdemokraterna": "S",
            "Centerpartiet": "C", "Liberalerna (tidigare Folkpartiet)": "L", "Folkpartiet liberalerna": "L",
            "Kristdemokraterna": "KD", "Miljöpartiet de gröna": "MP", "Sverigedemokraterna": "SD",
            "Vänsterpartiet": "V", "Kungsbackaborna": "KB"}


def listans_platser(lista: dict) -> dict:
    """{(parti, plats): (ålder, kön)} för partierna i PARTI_AB."""
    return {(PARTI_AB[p["namn"]], k["plats"]): (k["alder"], k["kon"])
            for p in lista["partier"] if p["namn"] in PARTI_AB
            for k in p["listor"][0]["kandidater"]}

class TestNarvarolista(unittest.TestCase):
    """Närvarolistan i två kolumner: facit räknat för hand."""

    def setUp(self):
        self.u = hamta_narvaro.utlasning(NARV_BLOCK)

    def namn(self, roll):
        return [x["namn"] for x in self.u if x["roll"] == roll]

    def test_ledamoter_och_ersattare(self):
        self.assertEqual(self.namn("ledamot"), ["Thure Sandén", "Heinrich Kaufmann", "Per Stenberg",
                                                "Daniel Hognert", "Maj-Britt Rane Andersson", "Eirik Langjord"])
        # Raden där bara högerkolumnen finns ("… ersätter …") är en tjänstgörande ersättare.
        self.assertIn("Thomas Lindqvist", self.namn("tjänstgörande ersättare"))
        self.assertIn("Richard Hansson", self.namn("tjänstgörande ersättare"))

    def test_titel_bara_nar_den_star_efter_namnet(self):
        titlar = {x["namn"]: x["titel"] for x in self.u}
        self.assertEqual(titlar["Thure Sandén"], "ordförande")
        self.assertEqual(titlar["Heinrich Kaufmann"], "vice ordförande")
        # Titeln "andra vice / ordförande" bryts över två rader och läses som hela titeln
        # (tidigare begränsning, rättad 2026-11-08 när hamta_narvaro fick stöd för brutna titlar).
        self.assertEqual(titlar["Maj-Britt Rane Andersson"], "2:e vice ordförande")

    def test_brutet_efternamn_blir_inte_en_person(self):
        self.assertNotIn("Wallin", [x["namn"] for x in self.u])

    def test_sparad_fil_stammer_med_valbeslut(self):
        d = json.loads((ROT / "data" / "uppdrag" / "narvaro.json").read_text(encoding="utf-8"))
        ks = next(p for p in d["poster"] if p["organ"] == "Kommunstyrelsen" and p["period"] == "2023–2026")
        self.assertEqual([x["namn"] for x in ks["utlasning"] if x["titel"] == "ordförande"], ["Lisa Andersson"])
        ks19 = next(p for p in d["poster"] if p["organ"] == "Kommunstyrelsen" and p["period"] == "2019–2022")
        self.assertTrue(ks19["datum"])
        self.assertEqual([x["namn"] for x in ks19["utlasning"] if x["titel"] == "ordförande"], ["Lisa Andersson"])


class TestKopplingar(unittest.TestCase):
    """Uttryckliga beslut om samma namn i olika partier."""

    def test_samma_olika_och_oavgjord(self):
        def post(i, namn):
            return {"id": i, "namn": namn}
        ut = {"M": {"personer": [post("m-1", "Eva Ek"), post("m-2", "Ola Ås"), post("m-3", "Nils Ny")]},
              "L": {"personer": [post("l-1", "Eva Ek"), post("l-2", "Ola Ås"), post("l-3", "Pia Pe")]},
              "C": {"personer": [post("c-1", "Nils Ny")]}}
        kopp = {"beslut_av": "test", "kopplingar": [
            {"id": "k1", "avgorande": "samma", "poster": [{"parti": "L", "namn": "Eva Ek"}, {"parti": "M", "namn": "Eva Ek"},
                                                         {"parti": "X", "namn": "Eva Ek", "anmarkning": "partiet saknar fil"}]},
            {"id": "k2", "avgorande": "olika", "poster": [{"parti": "L", "namn": "Ola Ås"}, {"parti": "M", "namn": "Ola Ås"}]}]}
        oavgjorda = personer_kopplingar.tillampa_kopplingar(ut, kopp)
        m1 = ut["M"]["personer"][0]["koppling"]
        self.assertEqual(m1["avgorande"], "samma")
        self.assertEqual(m1["samma_som"], [{"parti": "L", "id": "l-1", "namn": "Eva Ek"}])   # partiet utan fil hoppas över
        self.assertEqual(ut["L"]["personer"][1]["koppling"]["skild_fran"][0]["id"], "m-2")
        self.assertEqual(oavgjorda, ["Nils Ny"])   # M och C, inget beslut
        self.assertNotIn("koppling", ut["C"]["personer"][0])


class TestHistoriskaKandidaturer(unittest.TestCase):
    """Listor och valda 2010–2018: namnen är gallrade, platserna finns."""

    def test_valda_61_och_mandat_per_parti(self):
        fasit = {2010: {"M": 24, "S": 10, "L": 7, "C": 5, "MP": 4, "KB": 4, "KD": 3, "SD": 3, "V": 1},
                 2014: {"M": 21, "S": 10, "C": 7, "L": 6, "SD": 6, "MP": 4, "KB": 3, "KD": 2, "V": 2},
                 2018: {"M": 19, "S": 9, "SD": 9, "C": 8, "L": 6, "KD": 4, "MP": 2, "V": 2, "KB": 2}}
        for ar, per in fasit.items():
            d = json.loads((ROT / "data" / "valda" / f"{ar}.json").read_text(encoding="utf-8"))
            self.assertEqual(len(d["ledamoter"]), 61)
            antal = {}
            for r in d["ledamoter"]:
                antal[r["parti"]] = antal.get(r["parti"], 0) + 1
            self.assertEqual(antal, per, ar)

    def test_listor_2014_2018_har_plats_men_inte_namn(self):
        for ar in (2014, 2018):
            d = json.loads((ROT / "data" / "kandidater" / f"{ar}.json").read_text(encoding="utf-8"))
            m = next(p for p in d["partier"] if p["namn"] == "Moderaterna")
            kand = m["listor"][0]["kandidater"]
            self.assertEqual([k["plats"] for k in kand], list(range(1, len(kand) + 1)))
            self.assertTrue(all(k["namn"] is None for k in kand))   # gallrat, inte tomt
        # 2018 plats 2 på Moderaternas lista: 49 år, trädgårdsmästare i Onsala (= den som var 53 år 2022)
        d = json.loads((ROT / "data" / "kandidater" / "2018.json").read_text(encoding="utf-8"))
        m = next(p for p in d["partier"] if p["namn"] == "Moderaterna")
        k2 = m["listor"][0]["kandidater"][1]
        self.assertEqual((k2["alder"], k2["ort"]), (49, "Kungsbacka"))
        self.assertIn("Trädgårdsmästare", k2["uppgift"])


    def test_valda_stammer_med_listorna(self):
        """Varje vald har samma ålder och kön som kandidaten på sin plats på listan."""
        for ar in (2010, 2014, 2018):
            lista = json.loads((ROT / "data" / "kandidater" / f"{ar}.json").read_text(encoding="utf-8"))
            valda = json.loads((ROT / "data" / "valda" / f"{ar}.json").read_text(encoding="utf-8"))
            plats = listans_platser(lista)
            avvikande = [(r["parti"], r["listplats"]) for r in valda["ledamoter"]
                         if plats.get((r["parti"], r["listplats"])) != (r["alder"], r["kon"])]
            # Känd avvikelse 2010: SD:s tredje mandat (plats 3) finns inte på XML-filens
            # SD-valsedel, som bara har två platser (filen är tagen 2010-09-21).
            self.assertEqual(avvikande, [("SD", 3)] if ar == 2010 else [], ar)


class TestNarvarolistaBrutnaTitlar(unittest.TestCase):
    def test_titel_som_bryts_over_tva_rader(self):
        block = ("Beslutande Ledamöter Tjänstgörande ersättare\n"
                 "Lisa Andersson (M), Ordförande Tommy Rydfeldt (L) ersätter Monica\n"
                 "Fredrik Hansson (C), 1:e vice Neptun (L)\n"
                 "ordförande\n"
                 "Magdalena Sundqvist (S), 2:e vice\n"
                 "ordförande\n"
                 "Emanuel Forsell (M)")
        titlar = {x["namn"]: x["titel"] for x in hamta_narvaro.utlasning(block) if x["roll"] == "ledamot"}
        self.assertEqual(titlar, {"Lisa Andersson": "ordförande", "Fredrik Hansson": "1:e vice ordförande",
                                  "Magdalena Sundqvist": "2:e vice ordförande", "Emanuel Forsell": None})

    def test_ordforande_underskrift(self):
        text = "Underskrifter Sekreterare Eva Ek Paragrafer 1\nOrdförande Thure Sandén (M)\nProtokolljusterare Daniel Hognert (M)"
        self.assertEqual(hamta_narvaro.ordforande_underskrift(text), {"namn": "Thure Sandén", "parti": "M"})
