"""Feriejobben år för år."""

import json
import unittest

from stod import ROT, ladda

build_feriejobb = ladda("build_feriejobb")
feriejobb_kontroll = ladda("feriejobb_kontroll")


class TestFeriejobb(unittest.TestCase):
    """Feriejobben år för år: påhittade uppgifter där facit går att räkna
    för hand, och de riktiga mot handlingarnas egna tal."""

    def indata(self, uppgifter=None, enkat=None, **falt):
        """Påhittat indata; sommarjobb, noter och forvaltningar som nyckelord."""
        sommarjobb = falt.get("sommarjobb")
        noter = falt.get("noter")
        forvaltningar = falt.get("forvaltningar")
        return {
            "hamtad": "2026-10-22",
            "kallor": [
                {"id": "a", "namnd": "N", "rubrik": "A", "mote": "2025-01-01", "sida": 1,
                 "url": "https://a.se", "original": None},
                {"id": "b", "namnd": "N", "rubrik": "B", "mote": "2025-02-01", "sida": 2,
                 "url": "https://b.se", "original": "https://b.se/b.pdf#page=2"},
            ],
            "uppgifter": uppgifter if uppgifter is not None else [
                {"ar": 2022, "matt": "sokande", "varde": 300, "kalla": "b",
                 "citat": "300 sökte"},
                {"ar": 2020, "matt": "sokande", "varde": 210, "kalla": "a",
                 "citat": "totalt 210 sökande"},
                {"ar": 2022, "matt": "sokande", "varde": 280, "kalla": "a",
                 "citat": "280 ungdomar ansökte"},
                {"ar": 2022, "matt": "tillsatta", "varde": 224, "delar": [200, 24],
                 "kalla": "b", "citat": "200 samt 24 extra platser"},
            ],
            "enkat": enkat if enkat is not None else {
                "fragor": [{"id": "positivt", "fraga": "Positivt?"}],
                "ar": [{"ar": 2022, "kalla": "a", "medel": {"positivt": 4.2}}],
            },
            "sommarjobb": sommarjobb if sommarjobb is not None else {
                "grupper": [
                    {"id": "unga", "namn": "Unga", "forklaring": "", "alder": "17 år",
                     "alder_kalla": "a", "alder_citat": "17 år"},
                    {"id": "vik", "namn": "Vikarier", "forklaring": "", "alder": "Anges inte",
                     "alder_kalla": None, "alder_citat": None},
                ],
                "uppgifter": [
                    {"ar": 2024, "grupp": "vik", "varde": 375, "behov": 380, "kalla": "b",
                     "citat": "beställda 380, tillsatta 375"},
                    {"ar": 2022, "grupp": "unga", "varde": 40, "kalla": "b",
                     "citat": "anställt 40 stycken 17-åringar"},
                ],
            },
            "noter": noter if noter is not None else [
                {"ar": 2022, "matt": "platser", "text": "Budget för 200.", "kalla": "b",
                 "citat": "budget för 200 platser"},
            ],
            "forvaltningar": forvaltningar if forvaltningar is not None else [
                {"forvaltning": "Teknik", "ar": 2024, "varde": 4, "kalla": "a",
                 "citat": "tog emot fyra feriearbetare"},
                {"forvaltning": "Service", "ar": 2022, "varde": 50, "kalla": "b",
                 "citat": "50 feriearbetare"},
                {"forvaltning": "Service", "ar": 2024, "varde": 58, "ungefar": True, "kalla": "b",
                 "citat": "ett sextiotal, 58"},
            ],
        }

    def test_ett_ar_utan_uppgift_ar_null_och_inte_noll(self):
        ut = build_feriejobb.bygg(self.indata())
        self.assertEqual(ut["ar"], [2020, 2021, 2022])
        self.assertIsNone(ut["varden"]["sokande"]["2021"])
        self.assertIsNone(ut["varden"]["tillsatta"]["2020"])
        self.assertIsNone(ut["varden"]["platser"]["2022"])

    def test_kallor_som_sager_olika_ger_ett_spann_och_inget_valt_tal(self):
        v = build_feriejobb.bygg(self.indata())["varden"]["sokande"]["2022"]
        self.assertEqual((v["lag"], v["hog"], v["olika"]), (280, 300, True))
        self.assertEqual([u["varde"] for u in v["uppgifter"]], [280, 300])

    def test_samma_tal_ur_flera_kallor_ar_en_uppgift(self):
        ut = build_feriejobb.bygg(self.indata([
            {"ar": 2020, "matt": "sokande", "varde": 210, "kalla": "a", "citat": "210"},
            {"ar": 2020, "matt": "sokande", "varde": 210, "kalla": "b", "citat": "210"},
        ], {"fragor": [], "ar": []}))
        v = ut["varden"]["sokande"]["2020"]
        self.assertFalse(v["olika"])
        self.assertEqual(v["uppgifter"], [{"varde": 210, "kallor": [1, 2]}])

    def test_kallorna_numreras_i_den_ordning_de_forst_anvands(self):
        ut = build_feriejobb.bygg(self.indata())
        # 2020 använder a först, 2022 b efter
        self.assertEqual([k["rubrik"] for k in ut["kallor"]], ["A", "B"])
        self.assertEqual(ut["varden"]["sokande"]["2022"]["uppgifter"][1]["kallor"], [2])
        self.assertEqual(ut["enkat"]["ar"][0]["kalla"], 1)

    def test_summan_av_delar_ar_talet(self):
        v = build_feriejobb.bygg(self.indata())["varden"]["tillsatta"]["2022"]
        self.assertEqual((v["lag"], v["hog"]), (224, 224))

    def test_bygget_stannar_vid_uppgifter_som_inte_haller(self):
        def u(**kw):
            bas = {"ar": 2020, "matt": "sokande", "varde": 210, "kalla": "a",
                   "citat": "totalt 210 sökande"}
            return [bas | kw, {"ar": 2020, "matt": "tillsatta", "varde": 2,
                               "kalla": "b", "citat": "2"}]
        for uppgifter in [
            u(citat="totalt 2100 sökande"),          # talet står inte i citatet
            u(matt="ansokningar"),                   # okänt mått
            u(kalla="c"),                            # okänd källa
            u(varde=224, delar=[200, 20], citat="200 och 20"),  # delarna blir inte talet
            u(varde=224, delar=[200, 24], citat="200 platser"), # en del saknas i citatet
            u() + [{"ar": 2020, "matt": "sokande", "varde": 211, "kalla": "a",
                    "citat": "211"}],                # samma källa, två tal
        ]:
            with self.assertRaises(SystemExit, msg=uppgifter):
                build_feriejobb.bygg(self.indata(uppgifter))

    def test_bygget_stannar_vid_enkat_som_inte_haller(self):
        for ar in [
            [{"ar": 2022, "kalla": "a", "medel": {"positivt": 5.5}}],   # utanför skalan
            [{"ar": 2022, "kalla": "a", "medel": {"annat": 4}}],        # okänd fråga
            [{"ar": 2022, "kalla": "x", "medel": {"positivt": 4}}],     # okänd källa
        ]:
            with self.assertRaises(SystemExit, msg=ar):
                build_feriejobb.bygg(self.indata(enkat={
                    "fragor": [{"id": "positivt", "fraga": "?"}], "ar": ar}))

    def test_oanvand_kalla_stoppar_bygget(self):
        sj = self.indata()["sommarjobb"]
        bara_a = {"grupper": sj["grupper"][:1], "uppgifter": [sj["uppgifter"][1] | {"kalla": "a"}]}
        with self.assertRaises(SystemExit):
            build_feriejobb.bygg(self.indata(self.indata()["uppgifter"][1:2], sommarjobb=bara_a,
                                             noter=[], forvaltningar=self.indata()["forvaltningar"][:1]))

    def test_sommarjobben_ar_grupp_for_grupp_och_tomt_ar_null(self):
        sj = build_feriejobb.bygg(self.indata())["sommarjobb"]
        self.assertEqual(sj["ar"], [2022, 2023, 2024])
        self.assertIsNone(sj["varden"]["unga"]["2023"])
        self.assertIsNone(sj["varden"]["vik"]["2022"])
        v = sj["varden"]["vik"]["2024"]
        self.assertEqual((v["varde"], v["behov"], v["tillganglighet"]), (375, 380, None))
        # Feriejobben använder a och b; åldern står efter tabellens tal
        self.assertEqual(sj["grupper"][0]["alder_kalla"], 1)
        self.assertIsNone(sj["grupper"][1]["alder_kalla"])

    def test_bygget_stannar_vid_sommarjobb_som_inte_haller(self):
        bas = self.indata()["sommarjobb"]

        def med(**kw):
            return {"grupper": bas["grupper"], "uppgifter": [bas["uppgifter"][0] | kw]}
        for sj in [
            med(varde=370),                          # talet står inte i citatet
            med(behov=390),                          # behovet står inte i citatet
            med(grupp="okand"),                      # okänd grupp
            med(kalla="c"),                          # okänd källa
            {"grupper": bas["grupper"],
             "uppgifter": bas["uppgifter"] + [bas["uppgifter"][0] | {"varde": 380}]},  # två uppgifter samma år
            {"grupper": [bas["grupper"][0] | {"alder_citat": None}],
             "uppgifter": [bas["uppgifter"][1]]},    # ålderskälla utan citat
        ]:
            with self.assertRaises(SystemExit, msg=sj):
                build_feriejobb.bygg(self.indata(sommarjobb=sj))

    def test_noten_hamnar_pa_ar_och_matt_med_sin_kalla(self):
        ut = build_feriejobb.bygg(self.indata())
        self.assertEqual(ut["noter"]["platser"], {"2022": [{"text": "Budget för 200.", "kalla": 2}]})
        self.assertEqual(ut["noter"]["sokande"], {})

    def test_tal_med_bokstaver_star_i_citatet(self):
        self.assertTrue(feriejobb_kontroll.star_i(4, "tog emot fyra feriearbetare"))
        self.assertTrue(feriejobb_kontroll.star_i(4, "4 feriearbetare"))
        self.assertFalse(feriejobb_kontroll.star_i(4, "40 feriearbetare"))
        self.assertFalse(feriejobb_kontroll.star_i(4, "fyrtio feriearbetare"))
        self.assertFalse(feriejobb_kontroll.star_i(14, "fjorton"))

    def test_forvaltningarna_flest_forst_och_tomt_ar_null(self):
        f = build_feriejobb.bygg(self.indata())["forvaltningar"]
        self.assertEqual(f["ar"], [2022, 2023, 2024])
        self.assertEqual([r["namn"] for r in f["rader"]], ["Service", "Teknik"])
        service, teknik = f["rader"]
        self.assertIsNone(service["varden"]["2023"])
        self.assertIsNone(teknik["varden"]["2022"])
        self.assertEqual((service["varden"]["2024"]["varde"], service["varden"]["2024"]["ungefar"]),
                         (58, True))
        self.assertFalse(teknik["varden"]["2024"]["ungefar"])

    def test_bygget_stannar_vid_noter_och_forvaltningar_som_inte_haller(self):
        not_ = self.indata()["noter"][0]
        fv = self.indata()["forvaltningar"]
        for kw in [
            {"noter": [not_ | {"text": "Budget för 300."}]},      # talet står inte i citatet
            {"noter": [not_ | {"matt": "annat"}]},                # okänt mått
            {"noter": [not_ | {"kalla": "c"}]},                   # okänd källa
            {"forvaltningar": fv + [fv[0] | {"varde": 4}]},       # två tal samma år
            {"forvaltningar": [fv[0] | {"varde": 5}]},            # talet står inte i citatet
            {"forvaltningar": [fv[0] | {"kalla": "c"}]},          # okänd källa
        ]:
            with self.assertRaises(SystemExit, msg=kw):
                build_feriejobb.bygg(self.indata(**kw))

    def test_arskullen_ar_aldern_vid_arsskiftet_fore_sommaren(self):
        kolada = {"matt": "M", "kalla": "Kolada", "kallaUrl": "https://kolada.se", "hamtad": "2026-01-01",
                  "nyckeltal": [
                      {"kolada": "N01832", "omraden": {"1384": {"2023": 1200.0, "2024": 1300.0}}},
                      {"kolada": "N01833", "omraden": {"1384": {"2023": 1100.0, "2024": 1250.0}}}]}
        ut = build_feriejobb.arskullar(kolada, [2024, 2025, 2026])
        # Sommaren 2025: 15-åringarna och 16-åringarna den 31 december 2024
        self.assertEqual(ut["varden"]["feriejobb"], {"2024": 1200, "2025": 1300, "2026": None})
        self.assertEqual(ut["varden"]["sjuttonaringar"]["2025"], 1250)

    def test_de_riktiga_talen(self):
        ut = json.loads((ROT / "docs" / "data-feriejobb.json").read_text(encoding="utf-8"))
        # Kolada N01832: 15-åringar i Kungsbacka 31 december 2024 och 2025
        self.assertEqual(ut["arskullar"]["varden"]["feriejobb"]["2025"], 1310)
        self.assertEqual(ut["arskullar"]["varden"]["feriejobb"]["2026"], 1303)
        sj = ut["sommarjobb"]["varden"]
        # Vård & Omsorgs 17-åringar och sommarvikarier, ur nämndens egna handlingar
        self.assertEqual([sj["17-aringar"][a]["varde"] for a in ["2023", "2024", "2025"]], [40, 58, 50])
        self.assertEqual((sj["vikarier"]["2025"]["varde"], sj["vikarier"]["2025"]["behov"]), (515, 522))
        self.assertIsNone(sj["17-aringar"]["2026"])
        v = ut["varden"]
        # Tillsatta: 281 med statliga medel 2021, 200 per år sedan 2024
        self.assertEqual(v["tillsatta"]["2021"]["lag"], 281)
        self.assertEqual([v["tillsatta"][a]["lag"] for a in ["2024", "2025", "2026"]], [200, 200, 224])
        self.assertIsNone(v["tillsatta"]["2022"])
        # Där handlingarna säger olika står båda talen kvar
        self.assertEqual({(m, a) for m in v for a in v[m] if v[m][a] and v[m][a]["olika"]},
                         {("tillsatta", "2020"), ("sokande", "2023"), ("sokande", "2024"),
                          ("sokande", "2025")})
        self.assertEqual((v["sokande"]["2025"]["lag"], v["sokande"]["2025"]["hog"]), (403, 422))
        # 2023: kvalitetsberättelsen 310 sökande, initiativet 419 och 321 platser
        self.assertEqual((v["sokande"]["2023"]["lag"], v["sokande"]["2023"]["hog"]), (310, 419))
        self.assertEqual(v["platser"]["2023"]["lag"], 321)
        # Platser finns bara där handlingarna säger anmälda, erbjudna eller tillgängliga platser
        self.assertEqual({a for a in v["platser"] if v["platser"][a]}, {"2023", "2024", "2025"})
        # Servicens egna feriearbetare, ur nämndens delårsrapporter och årsredovisningar
        service = next(r for r in ut["forvaltningar"]["rader"] if r["namn"] == "Service")
        self.assertEqual([service["varden"][a]["varde"] for a in ["2023", "2024", "2025", "2026"]],
                         [50, 58, 72, 59])
        self.assertEqual(ut["noter"]["sokande"]["2021"][0]["text"], "75 tackade nej till erbjudandet.")
