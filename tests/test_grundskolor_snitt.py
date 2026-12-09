"""Grundskolorna: snittet mot enheterna, och hämtningen."""

import json
import unittest

from stod import ROT, ladda, GrundskolorStod

build_grundskolor = ladda("build_grundskolor")
grundskolor_snitt = ladda("grundskolor_snitt")
hamta_grundskolor = ladda("hamta_grundskolor")
skolverket = ladda("skolverket")


class TestGrundskolorSnitt(GrundskolorStod, unittest.TestCase):
    """build_grundskolor: kommunens snitt stäms av mot enheterna."""

    def arsfil_med_snitt(self, enheter, snitt):
        fil = {"ar": 2026, "lasar": "2025/26", "kommun": "Kungsbacka",
               "niva": "n", "enheter": enheter, "snitt": snitt}
        return fil

    def test_snittet_stammer_med_enheterna(self):
        """Två enheter, 30 elever à 240,0 och 10 à 220,0: viktat 235,0. Kommunal
        och fristående delas av huvudmannatypen."""
        e1 = self.enhet("1", "A", 30, 240.0)
        e2 = self.enhet("2", "B", 10, 220.0)
        e2["huvudman"] = "Enskild"
        fil = self.arsfil_med_snitt([e1, e2], {
            "Samtliga": self.snittrad(40, 235.0),
            "Kommunal": self.snittrad(30, 240.0),
            "Enskild": self.snittrad(10, 220.0)})
        grundskolor_snitt.kontrollera_snitt(fil)      # ska inte stoppa

    def test_snittet_stoppar_bygget_nar_en_enhet_saknas(self):
        e1 = self.enhet("1", "A", 30, 240.0)
        fil = self.arsfil_med_snitt([e1], {
            "Samtliga": self.snittrad(40, 235.0),    # kommunen har 10 till
            "Kommunal": self.snittrad(40, 235.0),
            "Enskild": self.snittrad(0, 0.0)})
        with self.assertRaises(SystemExit):
            grundskolor_snitt.kontrollera_snitt(fil)

    def test_snittet_stoppar_vid_for_stor_meritavvikelse(self):
        e1 = self.enhet("1", "A", 40, 240.0)
        fil = self.arsfil_med_snitt([e1], {
            "Samtliga": self.snittrad(40, 241.0),
            "Kommunal": self.snittrad(40, 241.0),
            "Enskild": self.snittrad(0, 0.0)})
        with self.assertRaises(SystemExit):
            grundskolor_snitt.kontrollera_snitt(fil)

    def test_snitten_for_kungsbacka_2026(self):
        """Skolverkets kommunrad för läsåret 2025/26: 239,5 / 234,5 / 263,3."""
        ut = json.loads((ROT / "docs" / "data-grundskolor.json")
                        .read_text(encoding="utf-8"))
        s = {x["id"]: x["varden"]["2026"] for x in ut["snitt"]}
        self.assertEqual(s["kommun-alla"]["meritvarde"]["v"], 239.5)
        self.assertEqual(s["kommun-kommunala"]["meritvarde"]["v"], 234.5)
        self.assertEqual(s["kommun-fristaende"]["meritvarde"]["v"], 263.3)
        self.assertEqual(s["kommun-alla"]["antal"], 1293)
        self.assertEqual(s["kommun-alla"]["behorigYrkes"]["v"], 86.9)
        # 2017: fristående skolor ≈100 – ritas som 99, märkt
        f17 = next(x for x in ut["snitt"] if x["id"] == "kommun-fristaende")["varden"]["2017"]
        self.assertEqual(f17["behorigYrkes"], {"v": 99.0, "mark": "ca100"})

    def test_alla_arsfiler_har_ett_snitt_som_stammer_med_enheterna(self):
        for f in sorted((ROT / "data" / "grundskolor").glob("grundskolor_*.json")):
            grundskolor_snitt.kontrollera_snitt(
                json.loads(f.read_text(encoding="utf-8")))


class TestGrundskolorHamtning(unittest.TestCase):
    """hamta_grundskolor: prickning, rubrikformer och kolumnlayout."""

    RUBRIK = ("Skola;Skol-enhetskod;Skolkommun;Kommun-kod;Typ av huvudman;"
              "Huvudman;Huvudman orgnr;Antal elever;{alla};"
              "Andel (%) elever behöriga till yrkesprog.;"
              "Genomsnittligt meritvärde (17 ämnen);\n")

    def rader(self, *rader, alla="Andel som uppnått kunskapskraven i alla ämnen"):
        text = ("Statistik\n\nGrundskola\nValt läsår: 2025/26\n\n"
                + self.RUBRIK.format(alla=alla) + "\n".join(rader) + "\n")
        return skolverket.rader_i(text)

    def test_hamtningen_bevarar_prickningen(self):
        rader = self.rader(
            "Skola A;11;Kungsbacka;1384;Kommunal;Kungsbacka kommun;212;66;77,3;~100;223,7;",
            "Skola B;22;Kungsbacka;1384;Enskild;Ab;556;..;..;..;..;",
            "Skola C;33;Annan;9999;Kommunal;X;1;10;50,0;50,0;200,0;")
        ut = hamta_grundskolor.lasa_rapport(
            rader, hamta_grundskolor.RUBRIK_BETYG, hamta_grundskolor.FALT_BETYG, 139)
        self.assertEqual(sorted(ut), ["11", "22"])      # bara Kungsbacka
        self.assertEqual(ut["11"]["meritvarde"], 223.7)
        self.assertIsNone(ut["11"]["behorigYrkes"])
        self.assertEqual(ut["11"]["markor"], {"behorigYrkes": "~100"})
        self.assertEqual(ut["22"]["markor"]["meritvarde"], "..")
        self.assertIsNone(ut["22"]["antal"])

    def test_bada_rubrikformerna_for_alla_amnen_godtas(self):
        for alla in ("Andel som uppnått kunskapskraven i alla ämnen",
                     "Andel (%) elever som uppfyllt betygskriterierna i alla ämnen"):
            rader = self.rader(
                "A;1;Kungsbacka;1384;Kommunal;K;2;50;80,0;90,0;230,0;", alla=alla)
            ut = hamta_grundskolor.lasa_rapport(
                rader, hamta_grundskolor.RUBRIK_BETYG,
                hamta_grundskolor.FALT_BETYG, 139)
            self.assertEqual(ut["1"]["meritvarde"], 230.0)

    def test_ändrad_kolumnlayout_stoppar_hamtningen(self):
        rader = self.rader(
            "A;1;Kungsbacka;1384;Kommunal;K;2;50;80,0;90,0;230,0;",
            alla="En helt annan kolumn")
        with self.assertRaises(SystemExit):
            hamta_grundskolor.lasa_rapport(
                rader, hamta_grundskolor.RUBRIK_BETYG,
                hamta_grundskolor.FALT_BETYG, 139)

    def test_upprepad_rad_med_annat_innehall_stoppar(self):
        rader = self.rader(
            "A;1;Kungsbacka;1384;Kommunal;K;2;50;80,0;90,0;230,0;",
            "A;1;Kungsbacka;1384;Kommunal;K;2;50;80,0;90,0;231,0;")
        with self.assertRaises(SystemExit):
            hamta_grundskolor.lasa_rapport(
                rader, hamta_grundskolor.RUBRIK_BETYG,
                hamta_grundskolor.FALT_BETYG, 139)

    def test_identisk_upprepning_raknas_en_gang(self):
        rad = "A;1;Kungsbacka;1384;Kommunal;K;2;50;80,0;90,0;230,0;"
        ut = hamta_grundskolor.lasa_rapport(
            self.rader(rad, rad), hamta_grundskolor.RUBRIK_BETYG,
            hamta_grundskolor.FALT_BETYG, 139)
        self.assertEqual(list(ut), ["1"])
