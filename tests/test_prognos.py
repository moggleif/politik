"""Prognoserna mot utfallet, befolkningen efter ålder och kohortframskrivningen."""

import json
import unittest

from stod import ladda

build_data = ladda("build_data")
kohort = ladda("kohortframskrivning")
build_befolkning = ladda("build_befolkning")


class TestPrognosberakningar(unittest.TestCase):
    """build_data: avvikelser, träffsäkerhet per horisont och skevhet."""

    def setUp(self):
        self.scb = {
            "kommun": "Testköping",
            "matt": "Folkmängd",
            "kalla": "SCB",
            "kallaUrl": "https://example.org",
            "hamtad": "2026-01-01",
        }
        # Utfall: 2020=1000, 2021=1100, 2022=1200
        self.utfall = {2020: 1000, 2021: 1100, 2022: 1200}
        self.rapporter = [
            {
                "prognosAr": 2020,
                "rapportTitel": "Prognos 2020",
                # 2020: träff (0 år), 2021: +110 = +10 % (1 år),
                # 2023: utanför utfallet -> ingen avvikelse
                "prognos": {"2020": 1000, "2021": 1210, "2023": 9999},
            },
            {
                "prognosAr": 2021,
                "rapportTitel": "Prognos 2021",
                # 2022: -120 = -10 % (1 år)
                "prognos": {"2022": 1080},
            },
        ]

    def bygg(self):
        return build_data.bygg(
            self.scb, self.rapporter, self.utfall, build_data.Serie("Test"))

    def test_avvikelser(self):
        ut = self.bygg()
        avv = ut["prognoser"][0]["avvikelser"]
        self.assertEqual(set(avv), {"2020", "2021"})  # 2023 saknar utfall
        self.assertEqual(avv["2021"]["diff"], 110)
        self.assertAlmostEqual(avv["2021"]["pct"], 10.0)
        self.assertEqual(avv["2021"]["avstand"], 1)
        self.assertEqual(avv["2020"]["avstand"], 0)

    def test_per_avstand(self):
        ut = self.bygg()
        per = {r["avstand"]: r for r in ut["perAvstand"]}
        # Ett års sikt: +10 % och -10 % -> absolut medel 10, medel 0
        self.assertAlmostEqual(per[1]["medelAbsPct"], 10.0)
        self.assertAlmostEqual(per[1]["medelPct"], 0.0)
        self.assertEqual(per[1]["antal"], 2)
        self.assertEqual(per[1]["antalOver"], 1)
        # Samma år: en träff
        self.assertAlmostEqual(per[0]["medelAbsPct"], 0.0)

    def test_skevhet_och_argangar(self):
        ut = self.bygg()
        # Tre jämförelser: 0 %, +10 %, -10 %
        self.assertEqual(ut["skevhet"]["antal"], 3)
        self.assertAlmostEqual(ut["skevhet"]["medelPct"], 0.0)
        self.assertAlmostEqual(ut["skevhet"]["medelAbsPct"], 6.67)
        # Årgångarna lutar åt olika håll -> riktningen har bytt
        self.assertTrue(ut["skevhet"]["bytterRiktning"])
        ettar = {r["prognosAr"]: r["ettArPct"] for r in ut["perArgang"]}
        self.assertAlmostEqual(ettar[2020], 10.0)
        self.assertAlmostEqual(ettar[2021], -10.0)

    def test_pct_ar_relativt_utfallet(self):
        ut = self.bygg()
        avv = ut["prognoser"][1]["avvikelser"]["2022"]
        self.assertEqual(avv["diff"], 1080 - 1200)
        self.assertAlmostEqual(avv["pct"], 100.0 * (1080 - 1200) / 1200, 2)


class TestBefolkningEfterAlder(unittest.TestCase):
    """Andel, förändring och index räknas för hand på små tal."""

    SCB = {
        "kommun": "Testköping",
        "folkmangd": {"2000": "100", "2001": "110", "2002": "120"},
        "aldersgrupper": {
            "0-15": {"2000": "20", "2001": "22", "2002": "18"},
            "16-19": {"2000": "10", "2001": "11", "2002": "12"},
        },
    }

    def setUp(self):
        self.ut = build_befolkning.bygg(self.SCB)
        self.serier = {s["nyckel"]: s for s in self.ut["serier"]}

    def test_andel_ar_gruppen_delad_med_folkmangden(self):
        v = self.serier["0-15"]["varden"]
        self.assertEqual(v[2000]["andel"], 20.0)   # 20/100
        self.assertEqual(v[2002]["andel"], 15.0)   # 18/120

    def test_forandring_saknas_forsta_aret(self):
        v = self.serier["0-15"]["varden"]
        self.assertIsNone(v[2000]["forandring"])
        self.assertEqual(v[2001]["forandring"], 2)    # 22 - 20
        self.assertEqual(v[2002]["forandring"], -4)   # 18 - 22

    def test_index_utgar_fran_forsta_aret(self):
        v = self.serier["0-15"]["varden"]
        self.assertEqual(v[2000]["index"], 100.0)
        self.assertEqual(v[2001]["index"], 110.0)   # 22/20
        self.assertEqual(v[2002]["index"], 90.0)    # 18/20

    def test_hogsta_och_lagsta_ar(self):
        s = self.serier["0-15"]
        self.assertEqual((s["hogsta"], s["hogstaAr"]), (22, 2001))
        self.assertEqual((s["lagsta"], s["lagstaAr"]), (18, 2002))

    def test_inga_prognoser_i_utdatan(self):
        """Sidan ska bara innehålla utfall – aldrig prognossiffror."""
        text = json.dumps(self.ut, ensure_ascii=False).lower()
        self.assertNotIn("prognos", text)


class TestKohortframskrivning(unittest.TestCase):
    """build_data: barnen blir ett år äldre varje år.

    Underlaget är påhittat men gjort så att facit går att räkna för hand:
    varje ålder a år 2025 har exakt 100 + a personer."""

    def setUp(self):
        self.pa = {2025: {a: 100 + a for a in range(0, 20)}}
        self.scb = {
            "kommun": "Testköping",
            "matt": "Folkmängd",
            "kalla": "SCB",
            "kallaUrl": "https://example.org",
            "hamtad": "2026-01-01",
            "perAlder": {"2025": {str(a): 100 + a for a in range(0, 20)}},
        }

    def test_framskrivning_summerar_ratt_aldrar(self):
        """Om ett år är 16–19-åringarna dagens 15–18-åringar."""
        self.assertEqual(
            kohort.framskriv(self.pa[2025], 1, (16, 19)),
            115 + 116 + 117 + 118)
        self.assertEqual(
            kohort.framskriv(self.pa[2025], 16, (16, 19)),
            100 + 101 + 102 + 103)

    def test_ar_utanfor_underlaget_ger_inget_varde(self):
        """Ett halvt svar vore värre än inget: det skulle rita en tvär
        nedgång som bara beror på att åldrarna tagit slut."""
        self.assertIsNone(kohort.framskriv(self.pa[2025], 17, (16, 19)))
        self.assertIsNone(kohort.framskriv(self.pa[2025], 0, (16, 19)))

    def test_bygget_gar_sa_langt_underlaget_racker(self):
        ut = kohort.bygg_kohort(self.scb, [], {2025: 466}, (16, 19))
        self.assertEqual(ut["basAr"], 2025)
        self.assertEqual(ut["sistaAr"], 2041)          # 2025 + 16
        self.assertEqual(len(ut["framskrivning"]), 16)
        self.assertEqual(ut["framskrivning"]["2026"], 466)
        self.assertEqual(ut["ursprung"]["2026"][0], {"alder": 15, "antal": 115})

    def test_ingen_kohort_utan_aldersspann(self):
        """Totalsidan har inget åldersspann och ska inte få någon
        framskrivning – bara 16–19-serien."""
        self.assertIsNone(kohort.bygg_kohort(self.scb, [], {}, None))

    def test_argangarna_borjar_dar_prognoserna_borjar(self):
        """En prognos gjord år P hade folkmängden t.o.m. P−1 att utgå
        från, så första jämförbara årgången är basåret P−1. Annars
        jämförs modellerna på olika underlag."""
        pa = {"2024": {str(a): 100 + a for a in range(0, 20)},
              "2025": {str(a): 100 + a for a in range(0, 20)}}
        scb = dict(self.scb, perAlder=pa)
        prognoser = [{"prognosAr": 2025, "prognos": {}}]
        ut = kohort.bygg_kohort(scb, prognoser, {}, (16, 19))
        self.assertEqual(ut["forstaBasAr"], 2024)
        self.assertEqual([a["basAr"] for a in ut["argangar"]], [2024, 2025])

    def test_en_argang_per_basar_med_egna_avvikelser(self):
        rader = kohort.kohortargangar(
            self.pa, {2026: 500, 2027: 480}, (16, 19), 2025)
        self.assertEqual(len(rader), 1)
        arg = rader[0]
        self.assertEqual(arg["basAr"], 2025)
        self.assertEqual(arg["sistaAr"], 2041)
        self.assertEqual(arg["framskrivning"]["2026"], 466)   # 115+116+117+118
        self.assertEqual(arg["avvikelser"]["2026"]["diff"], -34)
        self.assertEqual(arg["avvikelser"]["2026"]["avstand"], 1)
        self.assertEqual(arg["antal"], 2)
        self.assertEqual(arg["ettArPct"], -6.8)

    def test_argang_utan_facit_far_inga_matt(self):
        """Den senaste årgången har inget att jämföras mot ännu – den ska
        finnas i diagrammet men inte räknas in i något medelvärde."""
        arg = kohort.kohortargangar(self.pa, {}, (16, 19), 2025)[0]
        self.assertEqual(arg["antal"], 0)
        self.assertIsNone(arg["medelAbsPct"])
        self.assertIsNone(arg["ettArPct"])
        self.assertIsNone(arg["maxAvstand"])

    def test_traffsakerheten_mater_avvikelsen_mot_utfallet(self):
        # Framskrivet 2026 = 466. Sätt utfallet till 500 -> -6,8 %.
        rader = kohort.kohortfel(self.pa, {2026: 500}, (16, 19))
        self.assertEqual(len(rader), 1)
        self.assertEqual(rader[0]["avstand"], 1)
        self.assertEqual(rader[0]["antal"], 1)
        self.assertAlmostEqual(rader[0]["medelPct"], -6.8)
        self.assertAlmostEqual(rader[0]["medelAbsPct"], 6.8)

    def test_jamforelsen_ger_kommunen_samma_utgangspunkt(self):
        """En prognos gjord 2026 har folkmängden t.o.m. 2025 att utgå
        från, så framskrivningen ska utgå från just 2025 – inte 2026."""
        prognoser = [{"prognosAr": 2026, "prognos": {"2026": 480}}]
        rader = kohort.kohortjamforelse(
            self.pa, prognoser, {2026: 500}, (16, 19))
        self.assertEqual(len(rader), 1)
        self.assertEqual(rader[0]["avstand"], 0)
        self.assertAlmostEqual(rader[0]["kommunAbsPct"], 4.0)   # 480 mot 500
        self.assertAlmostEqual(rader[0]["kohortAbsPct"], 6.8)   # 466 mot 500

    def test_jamforelsen_hoppar_over_ar_utan_facit(self):
        prognoser = [{"prognosAr": 2026, "prognos": {"2026": 480, "2027": 470}}]
        rader = kohort.kohortjamforelse(
            self.pa, prognoser, {2026: 500}, (16, 19))
        self.assertEqual([r["avstand"] for r in rader], [0])
