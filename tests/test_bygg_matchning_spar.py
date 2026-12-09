"""bygg_matchning: poäng, länkar och spår mellan valen, namnen på spåren, och
att en ombyggnad ur data/ ger exakt dagens förslag."""

import contextlib
import io
import json
import shutil
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from matchningsstod import kand, matchning
from stod import ROT


class TestPoang(unittest.TestCase):
    def test_utan_alder_kravs_ett_gemensamt_ord(self):
        a = kand(2018, 1, None, uppgift="Lärare, Åsa")
        self.assertIsNone(matchning.poang(a, kand(2022, 1, 50, uppgift="Ingenjör")))
        self.assertEqual(matchning.poang(a, kand(2022, 1, 50, uppgift="Ingenjör, Åsa")), 2)

    def test_allmanna_ord_ger_halv_poang(self):
        a = kand(2018, 1, 70, uppgift="Pensionär, Kungsbacka")
        self.assertEqual(matchning.poang(a, kand(2022, 1, 74, uppgift="Pensionär, Kungsbacka")),
                         3 + 0.5 + 0.5)

    def test_tre_ars_skillnad_ger_avdrag_och_sex_utesluter(self):
        a = kand(2018, 1, 40)
        self.assertEqual(matchning.poang(a, kand(2022, 1, 43)), 1)
        self.assertIsNone(matchning.poang(a, kand(2022, 1, 46)))


class TestLanka(unittest.TestCase):
    def test_ingen_traff_ger_inga_lankar(self):
        self.assertEqual(matchning.lanka([kand(2018, 1, 40)], [kand(2022, 1, 60)], 5, 3), [])

    def test_for_lag_poang_ger_ingen_grad(self):
        self.assertEqual(matchning.lanka([kand(2018, 1, 40)], [kand(2022, 1, 44)], 5, 4), [])

    def test_mojlig_under_stark(self):
        [(_, _, p, grad)] = matchning.lanka([kand(2018, 1, 40)], [kand(2022, 1, 44)], 5, 3)
        self.assertEqual((p, grad), (3, "möjlig"))


def spar_av(spar):
    return [[(k["val"], k["plats"]) for k in sp["kedja"]] for sp in spar]


class TestByggSpar(unittest.TestCase):
    def test_entydig_kedja_fran_2018_till_2026(self):
        k = {2018: {"M": [kand(2018, 1, 40, kon="K", uppgift="Lärare")]},
             2022: {"M": [kand(2022, 2, 44, kon="K", uppgift="Lärare", namn="Anna Ek")]},
             2026: {"M": [kand(2026, 3, 48, namn="Anna  Ek")]}}
        [sp] = matchning.bygg_spar(k)["M"]
        self.assertEqual(spar_av([sp]), [[(2018, 1), (2022, 2), (2026, 3)]])
        self.assertEqual([(lk["grad"], lk["poäng"]) for lk in sp["lankar"]],
                         [("stark", 3 + 2 + 1), ("namn", None)])

    def test_namnbyte_mellan_valen_bryter_sparet(self):
        k = {2022: {"M": [kand(2022, 1, 44, namn="Anna Ek")]},
             2026: {"M": [kand(2026, 1, 48, namn="Anna Berg")]}}
        self.assertEqual(spar_av(matchning.bygg_spar(k)["M"]), [[(2022, 1)], [(2026, 1)]])

    def test_lika_poang_ger_tva_spar_utan_lank(self):
        k = {2014: {"M": [kand(2014, 1, 40), kand(2014, 2, 40)]},
             2018: {"M": [kand(2018, 1, 44)]}}
        self.assertEqual(spar_av(matchning.bygg_spar(k)["M"]), [[(2014, 1)], [(2014, 2)], [(2018, 1)]])


class TestNamnge(unittest.TestCase):
    def spar(self, *kedja, grader=("stark",)):
        return {"M": [{"kedja": list(kedja), "lankar": [{"grad": g} for g in grader]}]}

    def test_namn_ur_senare_val_och_svagaste_lanken(self):
        sp = self.spar(kand(2018, 4, 40), kand(2022, 2, 44, namn="Anna Ek"), grader=("möjlig", "stark"))
        pn = {("M", "2019–2022"): {"anna ek": {"närvaro ks 2019-01-01"}}}
        [ut] = matchning.namnge(sp, pn)
        self.assertEqual((ut["namn"], ut["sakerhet_bakat"], ut["namnkonflikt"]), ("Anna Ek", "möjlig", None))
        self.assertEqual([(p["val"], p["sakerhet"], p["i_protokoll"]) for p in ut["platser"]],
                         [(2018, "möjlig", True), (2022, "möjlig", False)])

    def test_bestamt_namn_vinner_och_konflikten_syns(self):
        bestamd = dict(kand(2018, 4, 40), bestamt="Anna Berg")
        [ut] = matchning.namnge(self.spar(bestamd, kand(2022, 2, 44, namn="Anna Ek")), {})
        self.assertEqual((ut["namn"], ut["namnkonflikt"]), ("Anna Berg", ["Anna Berg", "Anna Ek"]))
        self.assertEqual(ut["platser"][0]["sakerhet"], "bestämd")

    def test_spar_utan_namn_hoppas_over(self):
        self.assertEqual(matchning.namnge(self.spar(kand(2018, 4, 40), grader=()), {}), [])


class TestOmbyggnad(unittest.TestCase):
    """En ombyggnad ur data/ ger exakt dagens filer i data/matchning/."""

    def bygg(self, *argv):
        ut = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, ut)
        shutil.copy(ROT / "data" / "matchning" / "bekraftade.json", ut)
        with mock.patch.object(matchning, "UT", ut), mock.patch("sys.argv", ["x", *argv]), \
                mock.patch.dict(matchning.LOGGORDNING_KONTROLL, clear=True), \
                contextlib.redirect_stdout(io.StringIO()):
            matchning.main()
        return ut

    def test_forslagen_utom_byggdatumet(self):
        ny = json.loads((self.bygg() / "forslag.json").read_text(encoding="utf-8"))
        sparad = json.loads((ROT / "data" / "matchning" / "forslag.json").read_text(encoding="utf-8"))
        ny.pop("byggd")
        sparad.pop("byggd")
        self.assertEqual(ny, sparad)

    def test_bekraftade_andras_inte_av_att_bekrafta_igen(self):
        ny = (self.bygg("--bekrafta") / "bekraftade.json").read_text(encoding="utf-8")
        self.assertEqual(ny, (ROT / "data" / "matchning" / "bekraftade.json").read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
