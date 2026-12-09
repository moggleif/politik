"""Förtidsröstningen: områden, dagar kvar och vilka dagar som räknas."""

import unittest

from stod import ladda

build_fortidsroster = ladda("build_fortidsroster")
fortidsroster_val = ladda("fortidsroster_val")


def bygg(*filer):
    """bygg med indatafilerna i samma ordning som Indata tar dem."""
    return build_fortidsroster.bygg(build_fortidsroster.Indata(*filer))


def fortid_csv(datum, rader):
    """En fil som Valmyndigheten skriver den, tolkad som tolka_csv ger
    den: (datum, rader). `rader` är (län, länsnamn, kommun, kommunnamn,
    lokalid, lokal, [antal per datum])."""
    ut = []
    for lan, lannamn, kom, komnamn, lokalid, lokal, varden in rader:
        ut.append({"LÄNSKOD": lan, "LÄN": lannamn, "KOMMUNKOD": kom,
                   "KOMMUN": komnamn, "LOKALID": lokalid, "LOKAL": lokal,
                   "perDag": dict(zip(datum, varden)), "TOTAL": sum(varden)})
    summa = [sum(v) for v in zip(*[r[6] for r in rader])]
    ut.append({"LÄNSKOD": "", "LÄN": "", "KOMMUNKOD": "", "KOMMUN": "",
               "LOKALID": "", "LOKAL": "SUMMA",
               "perDag": dict(zip(datum, summa)), "TOTAL": sum(summa)})
    return datum, ut


class TestFortidsroster(unittest.TestCase):
    """build_fortidsroster: områden, dagar kvar, vilka dagar som tas med,
    lokallistan och nämnaren – för kommun, län och rike."""

    # 2022: fyra dagar, valdag söndag 2022-09-11, allt klart.
    # Två kommuner i Halland (13) och en i Skåne (12).
    DA = fortid_csv(
        ["2022-09-08", "2022-09-09", "2022-09-10", "2022-09-11"],
        [("13", "Hallands län", "84", "Kungsbacka", "1", "Torget", [100, 200, 150, 50]),
         ("13", "Hallands län", "84", "Kungsbacka", "2", "Boendet", [0, 10, 0, 0]),
         ("13", "Hallands län", "80", "Halmstad", "3", "Biblioteket", [50, 50, 50, 50]),
         ("12", "Skåne län", "80", "Malmö", "4", "Stadshuset", [500, 500, 500, 500])])
    # 2026: samma fyra veckodagar, valdag söndag 2026-09-13; hämtat mitt
    # på fredagen -> lördag och söndag står som 0 och ska inte finnas med.
    NU = fortid_csv(
        ["2026-09-10", "2026-09-11", "2026-09-12", "2026-09-13"],
        [("13", "Halland", "84", "Kungsbacka", "1", "Torget", [120, 80, 0, 0]),
         ("13", "Halland", "84", "Kungsbacka", "2", "Boendet", [0, 0, 0, 0]),
         ("13", "Halland", "80", "Halmstad", "3", "Biblioteket", [60, 60, 0, 0]),
         ("12", "Skåne", "80", "Malmö", "4", "Stadshuset", [600, 600, 0, 0])])
    HAMTAD = {"2022": "2022-09-12T06:30+02:00", "2026": "2026-09-11T14:40+02:00"}
    RB = {"val": {
        "2026": {"kvalifikationsdag": "2026-08-14", "kalla": "T", "kallaUrl": "u",
                 "sidaUrl": "s", "hamtad": "2026-09-01",
                 "omraden": {"1384": {"riksdag": 1000, "valdistrikt": 2},
                             "1380": {"riksdag": 500, "valdistrikt": 1},
                             "13": {"riksdag": 1500, "valdistrikt": 3},
                             "1280": {"riksdag": 4000, "valdistrikt": 4},
                             "12": {"riksdag": 4000, "valdistrikt": 4},
                             "00": {"riksdag": 5500, "valdistrikt": 7}}},
        "2022": {"kvalifikationsdag": "2022-08-12", "kalla": "T", "kallaUrl": "u",
                 "sidaUrl": "s", "hamtad": "2026-09-01",
                 "omraden": {"1384": {"riksdag": 800, "valdistrikt": 2},
                             "00": {"riksdag": 5000, "valdistrikt": 7}}}}}

    def setUp(self):
        self.filer, self.index = bygg(
            {2022: self.DA, 2026: self.NU}, self.HAMTAD, self.RB, {"val": {}})
        self.kb = self.filer["1384"]
        self.nu = self.kb["val"]["2026"]
        self.da = self.kb["val"]["2022"]

    def test_omraden(self):
        self.assertEqual(set(self.filer), {"00", "12", "13", "1280", "1380", "1384"})
        self.assertEqual(self.filer["13"]["omrade"], "Hallands län")   # inte "Halland"
        self.assertEqual(self.filer["00"]["typ"], "riket")
        self.assertEqual(self.kb["lan"], "13")
        self.assertEqual(self.index["standard"], "1384")
        self.assertEqual([o["slug"] for o in self.index["omraden"]],
                         ["hela-riket", "hallands-lan", "skane-lan",
                          "halmstad", "kungsbacka", "malmo"])

    def test_summa_raden_raknas_inte(self):
        """Riket är summan av lokalerna – SUMMA-raden får inte dubbla den."""
        self.assertEqual(self.filer["00"]["val"]["2022"]["total"], 510 + 200 + 2000)
        self.assertEqual(self.filer["13"]["val"]["2022"]["total"], 510 + 200)
        self.assertEqual(self.da["total"], 510)

    def test_dagar_kvar_raknas_fran_valdagen(self):
        self.assertEqual([d["kvar"] for d in self.da["dagar"]], [3, 2, 1, 0])
        self.assertEqual([d["veckodag"] for d in self.da["dagar"]],
                         ["tor", "fre", "lör", "sön"])
        # Samma veckodagar 2026 – det är poängen med skalan
        self.assertEqual([d["veckodag"] for d in self.nu["dagar"]], ["tor", "fre"])

    def test_dagar_som_inte_intraffat_utelamnas(self):
        """Nollorna för lördag och söndag ska inte bli nollvärden."""
        self.assertEqual([d["datum"] for d in self.nu["dagar"]],
                         ["2026-09-10", "2026-09-11"])
        self.assertFalse(self.nu["klart"])
        self.assertTrue(self.da["klart"])

    def test_hamtningsdagen_tas_med_om_den_har_roster(self):
        """Vilken dag som pågår avgörs i webbläsaren; bygget tar bara med
        dagen om den har röster."""
        self.assertEqual(self.nu["total"], 200)
        self.assertEqual(self.nu["dagar"][-1]["ack"], 200)

    def test_hamtningsdag_utan_roster_tas_inte_med(self):
        """Morgonkörningen kl. 06: dagens kolumn är 0 och ska inte synas."""
        hamtad = dict(self.HAMTAD, **{"2026": "2026-09-12T06:40+02:00"})
        filer, _ = bygg(
            {2022: self.DA, 2026: self.NU}, hamtad, None)
        self.assertEqual([d["datum"] for d in filer["1384"]["val"]["2026"]["dagar"]],
                         ["2026-09-10", "2026-09-11"])
        self.assertEqual(filer["1384"]["val"]["2026"]["total"], 200)

    def test_ackumulerat(self):
        self.assertEqual([d["ack"] for d in self.da["dagar"]], [100, 310, 460, 510])

    def test_rostberattigade_foljer_med_per_omrade(self):
        self.assertEqual(self.nu["rostberattigade"]["riksdag"], 1000)
        self.assertEqual(self.da["rostberattigade"]["riksdag"], 800)
        self.assertEqual(self.filer["13"]["val"]["2026"]["rostberattigade"]["riksdag"], 1500)
        # Halland 2022 saknar nämnare i stubben -> None, inte en gissning
        self.assertIsNone(self.filer["13"]["val"]["2022"]["rostberattigade"])

    def test_utan_rostberattigade_utelamnas_namnaren(self):
        """Hellre inget nyckeltal än en gissad nämnare."""
        filer, _ = bygg({2022: self.DA, 2026: self.NU}, self.HAMTAD, None)
        self.assertIsNone(filer["1384"]["val"]["2026"]["rostberattigade"])

    def test_topplistan_raknar_bara_intraffade_dagar(self):
        lok = {l["namn"]: l for l in self.nu["lokaler"]}
        self.assertEqual(lok["Torget"]["total"], 200)
        self.assertEqual(lok["Torget"]["dagarMedRoster"], 2)
        self.assertEqual(lok["Torget"]["andel"], 100.0)
        self.assertEqual(lok["Boendet"]["total"], 0)
        self.assertEqual([l["namn"] for l in self.nu["lokaler"]], ["Torget", "Boendet"])
        self.assertFalse(self.nu["lokalerKapad"])
        self.assertEqual(self.nu["antalLokaler"], 2)

    def test_lokallistan_kapas_for_lan_och_rike(self):
        gammalt = fortidsroster_val.LOKALER_VISADE
        fortidsroster_val.LOKALER_VISADE = 2
        try:
            filer, _ = bygg(
                {2022: self.DA, 2026: self.NU}, self.HAMTAD, None)
        finally:
            fortidsroster_val.LOKALER_VISADE = gammalt
        riket = filer["00"]["val"]["2022"]
        self.assertTrue(riket["lokalerKapad"])
        self.assertEqual(riket["antalLokaler"], 4)
        self.assertEqual([l["namn"] for l in riket["lokaler"]], ["Stadshuset", "Torget"])
        self.assertEqual(riket["lokaler"][0]["kommun"], "Malmö")
        # Kommunen kapas aldrig
        self.assertFalse(filer["1384"]["val"]["2022"]["lokalerKapad"])

    def test_ett_enda_val_ger_ingen_jamforelse(self):
        filer, _ = bygg({2026: self.NU}, self.HAMTAD, None)
        self.assertIsNone(filer["1384"]["forra"])

    def test_prognosen_laggs_in_oforandrad_och_bara_dar_den_galler(self):
        """Den ställda prognosen är indata, inte något bygget räknar om:
        den ska följa med ordagrant till de områden den gäller och inte
        finnas alls hos de andra."""
        prognos = {
            "stalld": "2026-09-11", "val": 2026,
            "brytpunkt": {"datum": "2026-09-10", "kvar": 3},
            "omraden": {"1384": {"ack": 120, "modell": 300, "lag": 250, "hog": 350,
                                 "bana": [{"kvar": 3, "lag": 120, "modell": 120,
                                           "hog": 120}]}},
        }
        filer, _ = bygg(
            {2022: self.DA, 2026: self.NU}, self.HAMTAD, self.RB, {"val": {}}, prognos)
        kb = filer["1384"]["prognos"]
        self.assertEqual(kb["stalld"], "2026-09-11")
        self.assertEqual(kb["brytpunkt"], {"datum": "2026-09-10", "kvar": 3})
        self.assertEqual(kb["modell"], 300)
        self.assertEqual(kb["bana"], prognos["omraden"]["1384"]["bana"])
        self.assertNotIn("omraden", kb)
        for kod in ("00", "13", "1380", "1280"):
            self.assertIsNone(filer[kod]["prognos"], kod)

    def test_utan_prognosfil_star_falter_tomt(self):
        self.assertIsNone(self.filer["1384"]["prognos"])
