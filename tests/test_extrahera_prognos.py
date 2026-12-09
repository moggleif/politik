"""extrahera_prognos och extrahera_budget: folkmängden per år ur
rapporternas text, och de sparade sidorna mot data/prognoser/."""

import importlib.util
import json
import unittest

from pdfsida import Pdf, Sida, las
from stod import ROT, ladda

if importlib.util.find_spec("pypdf") is None:
    raise unittest.SkipTest("pypdf saknas; se requirements.txt")

prognos = ladda("extrahera_prognos")
budget = ladda("extrahera_budget")


def prognosfil(ar):
    return json.loads((ROT / "data" / "prognoser" / f"prognos_{ar}.json")
                      .read_text(encoding="utf-8"))


class TestPrognosrapporten(unittest.TestCase):
    def test_tal_tar_bort_blanksteg_och_hart_blanksteg(self):
        self.assertEqual(prognos.tal("85 792"), 85792)
        self.assertEqual(prognos.tal("85 792"), 85792)

    def test_ett_ar_per_rad_aven_med_etikett_fore(self):
        text = ("2025 86 183 391 900\n"
                "Progn 2026 86 187 2 800\n"
                "2027 4 952 12 300\n")       # för litet för en folkmängd
        self.assertEqual(prognos.rader_per_ar(text), {"2025": 86183, "2026": 86187})

    def test_arsrad_foljd_av_folkmangdsrad(self):
        text = ("År 2024 2025 2026\n"
                "Folkmängd 85 792 86 183 86 187\n")
        self.assertEqual(prognos.ar_rad_och_vardesrad(text),
                         {"2024": 85792, "2025": 86183, "2026": 86187})

    def test_arsrad_och_folkmangd_som_inte_gar_ihop_ger_inget(self):
        text = "År 2024 2025 2026\nFolkmängd 85 792 86 183\n"
        self.assertEqual(prognos.ar_rad_och_vardesrad(text), {})

    def test_aldersgruppen_ur_tabellen_antal_per_alder(self):
        text = ("Tabell 10 Antal per åldersgrupp\n"
                "Ålder 2024 2025 2026\n"
                "16-19 5 011 4 996 4 973\n")
        lasare = Pdf([Sida(text="Annan sida\n16-19 1 2 3"), Sida(text=text)])
        self.assertEqual(prognos.aldersgrupp(lasare, "16-19"),
                         {"2024": 5011, "2025": 4996, "2026": 4973})
        self.assertEqual(prognos.aldersgrupp(lasare, "20-29"), {})


class TestPrognosensSparadeSidor(unittest.TestCase):
    """Rapporten 2025: första året är utfallet och står inte i datafilen."""

    def test_forandringstabellen_gar_fore_tabell_1(self):
        # Tabell 1 och förändringstabellen skiljer sig på en person några
        # år; skriptet låter förändringstabellen gälla, som täcker fler år.
        data = prognosfil(2025)["prognos"]
        tabell = prognos.ar_rad_och_vardesrad(las("prognos-2025-tabell1").text)
        forandring = prognos.rader_per_ar(las("prognos-2025-forandring").text)
        self.assertEqual((tabell["2027"], forandring["2027"]), (86248, 86247))
        funna = {**tabell, **forandring}
        self.assertEqual(min(funna), "2024")
        self.assertEqual({k: v for k, v in funna.items() if k != "2024"}, data)

    def test_aldersgruppen_16_19(self):
        data = prognosfil(2025)["aldersgrupper"]["16-19"]
        funna = prognos.aldersgrupp(Pdf([las("prognos-2025-alder")]), "16-19")
        self.assertEqual({k: v for k, v in funna.items() if k != "2024"}, data)


class TestBudgeten(unittest.TestCase):
    TEXT = ("Befolkningsprognos\n"
            "Ålder 2014 2015\nPrognos\n2016\n"
            "0 1 000 1 010 1 020\n"
            "16-19 4 449 4 591 4 753\n"
            "SUMMA 78 000 79 500 100 199\n")

    def test_tal_klarar_sexsiffriga_tal(self):
        self.assertEqual(budget.tal("78 000 100 199 4449"), [78000, 100199, 4449])

    def test_rad_ger_talen_pa_raden_som_matchar(self):
        self.assertEqual(budget.rad("x\nSumma 1 000 2 000\n", r"^Summa ([\d ]+)$"),
                         [1000, 2000])
        self.assertIsNone(budget.rad("x", r"^Summa ([\d ]+)$"))

    def test_arsrubriken_far_brytas_och_summan_skrivas_med_versaler(self):
        ar, summa, grupper = budget.las_sida(self.TEXT, ["16-19"])
        self.assertEqual(ar, ["2014", "2015", "2016"])
        self.assertEqual(summa, {"2014": 78000, "2015": 79500, "2016": 100199})
        self.assertEqual(grupper, {"16-19": {"2014": 4449, "2015": 4591, "2016": 4753}})

    def test_sida_utan_summarad_ar_ingen_prognostabell(self):
        self.assertIsNone(budget.las_sida("Ålder 2014\n0 1 000\n", ["16-19"]))

    def test_sparad_sida_ur_budgeten_2020(self):
        data = prognosfil(2019)
        ar, summa, grupper = budget.las_sida(las("budget-2020").text, ["16-19"])
        self.assertEqual(ar[0], "2018")
        self.assertEqual({k: v for k, v in summa.items() if k in data["prognos"]},
                         data["prognos"])
        self.assertEqual(set(summa) - set(data["prognos"]), {"2018"})
        self.assertEqual({k: v for k, v in grupper["16-19"].items() if k != "2018"},
                         data["aldersgrupper"]["16-19"])


if __name__ == "__main__":
    unittest.main()
