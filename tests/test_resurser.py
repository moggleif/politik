"""Resurserna till skolan mot referenskostnaden."""

import json
import unittest

from stod import ROT, ladda

build_resurser = ladda("build_resurser")



def las_data(*delar):
    return json.loads((ROT / "data").joinpath(*delar).read_text(encoding="utf-8"))


def riktiga_serier() -> tuple:
    """(Kungsbackas serier per nyckel, referensjämförelsen) ur de riktiga filerna."""
    kolada = las_data("kolada", "resurser_grundskola.json")
    per = {p["nyckel"]: p["omraden"]["1384"] for p in kolada["nyckeltal"]}
    scb = las_data("scb", "folkmangd_kungsbacka.json")
    jf = build_resurser.bygg(kolada, scb, las_data("scb", "bnp.json"))["referensJamforelse"]
    return per, jf

class TestResurser(unittest.TestCase):
    """build_resurser: skolålderns andel, indexjämförelsen och att
    ingenting prisomräknas."""

    BNP = {
        "kalla": "SCB NR", "kallaUrl": "https://example.org",
        "hamtad": "2026-01-01",
        # 1000 invånare, BNP 1000 mnkr => 1 mnkr per invånare
        "bnpLopandePriser": {"2020": 1000.0, "2021": 2000.0},
        "folkmangd": {"2020": 1000, "2021": 1000},
    }

    SCB = {
        "kalla": "SCB", "kallaUrl": "https://example.org", "hamtad": "2026-01-01",
        "folkmangd": {"2020": 1000, "2021": 1000},
        # Bara 6–15 ska räknas: 5-åringen och 16-åringen ligger utanför
        "perAlder": {
            "2020": dict({str(a): 10 for a in range(6, 16)}, **{"5": 99, "16": 99}),
            "2021": dict({str(a): 12 for a in range(6, 16)}, **{"5": 99, "16": 99}),
        },
    }

    def kolada(self, andel=None):
        def post(nyckel, kolada, varden, riket=None):
            kod, enhet = kolada
            return {"nyckel": nyckel, "kolada": kod, "etikett": nyckel,
                    "enhet": enhet, "koladaTitel": nyckel,
                    "definition": "påhittad",
                    "omraden": {"1384": varden, "0000": riket or {}}}
        return {
            "omraden": [{"kod": "1384", "namn": "Kungsbacka"},
                        {"kod": "0000", "namn": "Riket"}],
            "matt": "Resurser", "kalla": "Kolada",
            "kallaUrl": "https://example.org",
            "apiUrl": "https://example.org/api", "hamtad": "2026-01-01",
            "nyckeltal": [
                post("avvikelseProcent", ("N15001", "procent"),
                     {"2020": -5.04, "2021": -2.96}),
                post("andelDrift", ("N10103", "procent"),
                     andel if andel is not None else {"2020": 20.0, "2021": 22.0}),
                post("faktisk", ("N15027", "kronor per elev"),
                     {"2020": 100000.4, "2021": 110000.6}),
                post("perInvanare", ("N15025", "kronor per invånare"),
                     {"2020": 9000.0},
                     riket={"2020": 10000.0, "2021": 10000.0}),
            ],
        }

    def test_skolaldern_ar_6_till_15(self):
        """Åldersgruppen 0–15 i SCB-filen duger inte – den innehåller
        förskolebarnen, och referenskostnaden avser F–9."""
        ut = build_resurser.bygg(self.kolada(), self.SCB, self.BNP)
        self.assertEqual(ut["befolkning"][2020]["antal"], 100)   # 10 åldrar × 10
        self.assertEqual(ut["befolkning"][2020]["andel"], 10.0)  # av 1000
        self.assertEqual(ut["befolkning"][2021]["antal"], 120)

    def test_ofullstandigt_ar_raknas_inte(self):
        scb = json.loads(json.dumps(self.SCB))
        del scb["perAlder"]["2021"]["9"]
        ut = build_resurser.bygg(self.kolada(), scb, self.BNP)
        self.assertIn(2020, ut["befolkning"])
        self.assertNotIn(2021, ut["befolkning"])

    def test_decimaler_foljer_matten(self):
        """Kronor per elev redovisas i hela kronor, procent med en decimal."""
        ut = build_resurser.bygg(self.kolada(), self.SCB, self.BNP)
        per = {s["nyckel"]: s for s in ut["serier"]}
        self.assertEqual(per["faktisk"]["omraden"]["1384"]["varden"][2020], 100000)
        self.assertEqual(per["avvikelseProcent"]["omraden"]["1384"]["varden"][2020], -5.0)

    def test_tom_riketserie_utelamnas(self):
        """Rikets avvikelse är noll per konstruktion och saknas i Kolada.
        Den ska inte bli en tom serie som sidan försöker rita."""
        ut = build_resurser.bygg(self.kolada(), self.SCB, self.BNP)
        per = {s["nyckel"]: s for s in ut["serier"]}
        self.assertNotIn("0000", per["avvikelseProcent"]["omraden"])
        self.assertIn("1384", per["avvikelseProcent"]["omraden"])

    def test_jamforelsen_har_gemensamt_basar(self):
        """Två index med var sitt basår mäter inte samma period."""
        ut = build_resurser.bygg(self.kolada(), self.SCB, self.BNP)
        j = ut["jamforelse"]
        self.assertEqual(j["basAr"], 2020)
        self.assertEqual(j["budgetandel"][2020], 100.0)
        self.assertEqual(j["barnandel"][2020], 100.0)
        # 20 -> 22 procent är +10 %, 10 -> 12 procent av folkmängden är +20 %
        self.assertEqual(j["budgetandel"][2021], 110.0)
        self.assertEqual(j["barnandel"][2021], 120.0)

    def test_jamforelsen_bara_over_gemensamma_ar(self):
        ut = build_resurser.bygg(self.kolada(andel={"2021": 22.0}), self.SCB, self.BNP)
        self.assertEqual(ut["jamforelse"]["ar"], [2021])

    def test_andel_av_bnp_raknas_pa_riket(self):
        """10 000 kr/inv × 1000 invånare = 10 mnkr, av 1000 mnkr BNP = 1 %."""
        ut = build_resurser.bygg(self.kolada(), self.SCB, self.BNP)
        b = ut["andelAvBnp"]
        self.assertEqual(b[2020]["totalMnkr"], 10)
        self.assertEqual(b[2020]["andel"], 1.0)
        # 2021: samma kostnad, dubbel BNP -> halva andelen
        self.assertEqual(b[2021]["andel"], 0.5)

    def test_ar_utan_bnp_utelamnas(self):
        """En lucka ska förbli en lucka, inte överbryggas."""
        bnp = json.loads(json.dumps(self.BNP))
        del bnp["bnpLopandePriser"]["2021"]
        b = build_resurser.bygg(self.kolada(), self.SCB, bnp)["andelAvBnp"]
        self.assertIn(2020, b)
        self.assertNotIn(2021, b)

    def test_andelen_avser_riket_inte_kommunen(self):
        """Måttet finns för att se den nationella nivån. Räknas det på
        Kungsbacka svarar det på fel fråga."""
        ut = build_resurser.bygg(self.kolada(), self.SCB, self.BNP)
        # Kungsbacka har 9000 kr/inv, riket 10000 – andelen ska följa riket
        self.assertEqual(ut["andelAvBnp"][2020]["perInvanare"], 10000)

    def test_ingen_kpi_i_bygget(self):
        """Sidans poäng är att inget prisindex behövs. Smyger sig en
        KPI-omräkning in är måtten inte längre samma-år-jämförelser."""
        for namn in ("build_resurser.py", "resurser_serier.py", "resurser_jamforelser.py"):
            kod = (ROT / "scripts" / namn).read_text(encoding="utf-8")
            self.assertNotIn("kpi.json", kod, namn)
            self.assertNotIn("prisniva", kod, namn)

    def test_natverket_mellan_serierna_haller(self):
        """Nettokostnad delad med referenskostnad ska ge avvikelsen.

        Det här är sidans inre sammanhang, och det gick sönder en gång:
        avvikelsen är definierad mot *nettokostnaden*, men bruttokostnaden
        per elev ritades först. Kungsbackas bruttokostnad ligger över
        referenskostnaden samtidigt som nettokostnaden ligger under den,
        så sidan visade staplar under noll bredvid en linje över
        referensen. Går kvoten isär igen har fel serie hämtats.
        """
        per, jf = riktiga_serier()

        # De år bygget släpper igenom ska hålla kvoten exakt …
        for ar in jf["ar"]:
            self.assertAlmostEqual(
                100.0 * (per["faktisk"][str(ar)] / per["referens"][str(ar)] - 1),
                per["avvikelseProcent"][str(ar)], places=1, msg=str(ar))
        self.assertGreater(len(jf["ar"]), 5, "för få år kunde stämmas av")

    def test_utelamnade_ar_haller_inte_kvoten(self):
        """De utelämnade åren ska verkligen inte hålla kvoten, annars
        sållar bygget bort år i onödan."""
        per, jf = riktiga_serier()
        for ar in jf["utelamnade"]:
            kvot = 100.0 * (per["faktisk"][str(ar)] / per["referens"][str(ar)] - 1)
            self.assertGreater(abs(kvot - per["avvikelseProcent"][str(ar)]),
                               jf["tolerans"], str(ar))

    def test_reformaren_har_kalla(self):
        """Ett utmärkt brott är ett påstående om verkligheten och ska
        kunna slås upp."""
        ut = build_resurser.bygg(self.kolada(), self.SCB, self.BNP)
        self.assertTrue(ut["reformer"])
        for r in ut["reformer"]:
            self.assertIn(r["ar"], (2014, 2020))
            self.assertTrue(r["kalla"])
            self.assertTrue(r["kallaUrl"].startswith("https://"))
