"""Skolverkets elevstatistik för gymnasiet."""

import json
import unittest

from stod import ROT, ladda

platser_elevtal = ladda("platser_elevtal")
hamta_gymnasieelever = ladda("hamta_gymnasieelever")
program_modul = ladda("program")


class TestGymnasieelever(unittest.TestCase):
    """hamta_gymnasieelever: inläsningen och de hämtade filerna.

    Nybörjartalen på platssidan står och faller med att Skolverkets
    antalskolumner betyder vad skriptet tror. Det kontrolleras både på
    påhittade rader och på varje hämtad årgång i repot.
    """

    RUBRIK = ("Kommun;Kommun-kod;Län;Läns-kod;Typ av huvudman;Program;"
              "Antal elever;Andel kvinnor (%);Andel m utl bakgr (%);"
              "Andel m högutb föräldrar (%);Antal elever skolår 1;"
              "Antal elever skolår 2;Antal elever skolår 3;")

    def csv(self, *rader):
        return ("Statistik från Skolverket\n\nGymnasieskola - Antal elever, "
                "per program\nValt läsår: 2025/26\n\n" + self.RUBRIK + "\n"
                + "\n".join(rader) + "\n")

    def rad(self, huvudman, program, antal, arskurser):
        ak1, ak2, ak3 = arskurser
        return (f"Kungsbacka;1384;Hallands län;13;{huvudman};{program};"
                f"{antal};50;10;70;{ak1};{ak2};{ak3};")

    def test_punkten_i_antalskolumn_lases_som_noll(self):
        """Ett nystartat program har inga elever i årskurs 2 och 3.

        Skolverket skriver punkt där, inte noll. Att punkten betyder just
        noll är belagt: skolår 1–3 summerar till totalen i varje rad i
        varje hämtad årgång, vilket testet nedan kontrollerar.
        """
        argang = hamta_gymnasieelever.las(
            self.csv(self.rad("Kommunal", "Frisör- och stylistprogrammet",
                              30, (30, ".", "."))), 2025)
        post = argang["rader"][0]
        self.assertEqual((post["arskurs1"], post["arskurs2"], post["arskurs3"]),
                         (30, 0, 0))
        self.assertEqual(post["antal"], 30)

    def test_dubbelprickat_antal_stoppar_inlasningen(self):
        """Antalen har aldrig prickats. Börjar de, är noll fel svar."""
        with self.assertRaises(SystemExit) as fel:
            hamta_gymnasieelever.las(
                self.csv(self.rad("Kommunal", "Teknikprogrammet",
                                  "..", ("..", "..", ".."))), 2025)
        self.assertIn("dubbelprickad", str(fel.exception))

    def test_arskurserna_maste_ga_ihop_med_totalen(self):
        with self.assertRaises(SystemExit) as fel:
            hamta_gymnasieelever.las(
                self.csv(self.rad("Kommunal", "Teknikprogrammet",
                                  100, (40, 30, 20))), 2025)
        self.assertIn("summerar till 90", str(fel.exception))

    def test_andelar_far_prickas_men_inte_antal(self):
        argang = hamta_gymnasieelever.las(
            ("Statistik från Skolverket\n\nGymnasieskola - Antal elever, per "
             "program\nValt läsår: 2025/26\n\n" + self.RUBRIK + "\n"
             "Kungsbacka;1384;Hallands län;13;Kommunal;Teknikprogrammet;"
             "23;..;..;65;8;9;6;\n"), 2025)
        post = argang["rader"][0]
        self.assertIsNone(post["andelKvinnor"])
        self.assertEqual(post["arskurs1"], 8)

    def test_andrad_kolumnordning_stoppar_inlasningen(self):
        with self.assertRaises(SystemExit) as fel:
            hamta_gymnasieelever.las(
                "Statistik\n\nGymnasieskola\n\nKommun;Kommun-kod;Program;\n"
                "Kungsbacka;1384;Teknikprogrammet;\n", 2025)
        self.assertIn("kolumnerna har ändrats", str(fel.exception))

    def test_hamtade_argangar_gar_ihop(self):
        """Varje rad i varje hämtad fil: skolår 1 + 2 + 3 = totalen."""
        filer = sorted((ROT / "data" / "gymnasieelever")
                       .glob("gymnasieelever_*.json"))
        self.assertTrue(filer, "inga hämtade elevårgångar i data/gymnasieelever")
        for fil in filer:
            argang = json.loads(fil.read_text(encoding="utf-8"))
            self.assertEqual(argang["ar"], int(fil.stem.split("_")[1]))
            for post in argang["rader"]:
                self.assertEqual(
                    post["arskurs1"] + post["arskurs2"] + post["arskurs3"],
                    post["antal"],
                    f"{fil.name}: {post['huvudman']}, {post['program']}")

    def test_varje_hamtad_argang_har_de_tre_huvudmannatyperna(self):
        for fil in sorted((ROT / "data" / "gymnasieelever")
                          .glob("gymnasieelever_*.json")):
            argang = json.loads(fil.read_text(encoding="utf-8"))
            self.assertEqual({r["huvudman"] for r in argang["rader"]},
                             {"Samtliga", "Kommunal", "Enskild"}, fil.name)

    def test_programnamnen_i_elevstatistiken_ar_kanda(self):
        """Ett okänt namn betyder att en serie tyst skulle tappa sina år."""
        kanda = (program_modul.HOGSKOLEFORBEREDANDE | program_modul.YRKESPROGRAM
                 | set(program_modul.PROGRAM_BYTT_NAMN)
                 | set(platser_elevtal.SUMMARADER)
                 | {"Introduktionsprogrammen", "Humanistiska programmet"})
        okanda = set()
        for fil in sorted((ROT / "data" / "gymnasieelever")
                          .glob("gymnasieelever_*.json")):
            argang = json.loads(fil.read_text(encoding="utf-8"))
            for post in argang["rader"]:
                namn = post["program"]
                if namn.startswith("Introduktionsprogram"):
                    continue
                if namn not in kanda:
                    okanda.add(namn)
        self.assertEqual(okanda, set())
