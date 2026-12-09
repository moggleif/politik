"""hamta_valda_historik: Valmyndighetens filer över valda ledamöter i tre
format, namnen kopplade till listplatsen och 61 mandat stämda av."""

import sys
import types
import unittest
from unittest import mock

from stod import csvtext, ladda

valda = ladda("hamta_valda_historik")

SKV = ["valtyp", "länsnr", "kommunnr", "valkrets", "parti", "lista", "invalsordning",
       "personvald", "ålder", "kön", "listplats", "kandidatnr"] + [f"x{i}" for i in range(6)]


def skvrad(valtyp="K", lan="13", kommun="84", parti="M"):
    return [valtyp, lan, kommun, "Kungsbacka", parti, "M", "1", "personvald",
            "52", "K", "3", "101"] + [""] * 6


class TestFilerna(unittest.TestCase):
    def test_tal_tal_eller_none(self):
        self.assertEqual((valda.tal("3.0"), valda.tal(None), valda.tal("x")), (3, None, None))

    def test_skv_bara_kommunvalet_i_kungsbacka(self):
        raa = csvtext(SKV, skvrad(), skvrad(valtyp="R"), skvrad(kommun="80")).encode("latin-1")
        [rad] = valda.rader_skv(raa)
        self.assertEqual((rad["parti"], rad["mandat"], rad["personvald"], rad["alder"],
                          rad["listplats"], rad["kandidatnummer"]), ("M", 1, True, 52, 3, "101"))

    def test_xls_ur_forsta_bladet(self):
        rubrik = ["Valtyp", "Länsnummer", "Kommunnummer", "Partiförkortning", "Personvald",
                  "Ålder valdag", "Kön", "Födelseår", "Lista", "Listplats", "Kandnr", "Valkrets"]
        rader = [rubrik, ["K", 13.0, 84.0, "FP", "", 40.0, "M", 1978.0, "L", 2.0, 77.0, 1.0],
                 ["K", 13.0, 80.0, "M", "", 40.0, "M", 1978.0, "M", 2.0, 77.0, 1.0]]
        blad = mock.Mock(nrows=len(rader))
        blad.row.side_effect = lambda n: [mock.Mock(value=v) for v in rader[n]]
        xlrd = types.SimpleNamespace(open_workbook=lambda file_contents: mock.Mock(
            sheet_by_index=lambda i: blad))
        with mock.patch.dict(sys.modules, {"xlrd": xlrd}):
            [rad] = valda.rader_xls(b"")
        self.assertEqual((rad["parti"], rad["personvald"], rad["fodelsear"],
                          rad["listplats"], rad["kandidatnummer"]), ("FP", False, 1978, 2, "77"))


def kand(namn, plats):
    return {"namn": namn, "plats": plats}


class TestListplatsen(unittest.TestCase):
    def test_hela_namnet(self):
        lista = [kand("Anna Svensson", 1), kand("Eva Svensson", 2)]
        self.assertEqual(valda.matcha_listplats("Anna Svensson", lista), [lista[0]])

    def test_tvetydigt_namn_ger_flera_traffar(self):
        lista = [kand("Anna Svensson", 1), kand("Anna Maria Svensson", 2)]
        self.assertEqual(valda.matcha_listplats("Anna Maria Svensson", lista), lista)

    def test_mellannamn_och_accent_i_filen(self):
        lista = [kand("Anders Ekström", 4), kand("Eva Nyhlen", 5)]
        self.assertEqual(valda.matcha_listplats("Stig Anders Ekström", lista), [lista[0]])
        self.assertEqual(valda.matcha_listplats("Eva Nyhlén", lista), [lista[1]])

    def test_stavningen_av_fornamnet_far_skilja(self):
        lista = [kand("Thure Holm", 7), kand("Karin Holm", 8)]
        self.assertEqual(valda.matcha_listplats("Ture Holm", lista), [lista[0]])

    def test_ingen_traff_ger_tom_lista(self):
        self.assertEqual(valda.matcha_listplats("Okänd Person", [kand("Anna Holm", 1)]), [])


NAMNCSV = ["Valtyp", "Kommun", "Invalsdatum", "Partiförkortning", "Ledamot förnamn",
           "Ledamot efternamn", "Mandat (invalsordning)", "Personvald", "Ålder valdag",
           "Kön", "Kandidatnummer ledamot"] + [f"x{i}" for i in range(10)]


def namnrad(fornamn, invald=""):
    return ["KF", "Kungsbacka", invald, "Kbabo", fornamn, "Holm", "3", "Ja", "60", "M",
            "9"] + [""] * 10


class TestNamnfilen(unittest.TestCase):
    def las(self, *rader):
        raa = csvtext(["Ledamöter med historik"], NAMNCSV, *rader).encode("utf-8")
        listor = {"KB": [kand("Ture Holm", 2), kand("Karin Holm", 3)]}
        with mock.patch.object(valda, "listor_per_parti", return_value=listor):
            return valda.rader_namn_csv(raa, 2022)

    def test_ursprungligt_valda_med_listplatsen(self):
        [rad] = self.las(namnrad("Ture"), namnrad("Karin", invald="2023-01-01"))
        self.assertEqual((rad["parti"], rad["listplats"], rad["personvald"], rad["namn_pa_listan"]),
                         ("KB", 2, True, "Ture Holm"))

    def test_namn_som_inte_gar_att_koppla_stoppar(self):
        with self.assertRaises(SystemExit):
            self.las(namnrad("Okänd"))

    def test_listorna_ur_kandidatfilen(self):
        listor = valda.listor_per_parti(2022)
        self.assertEqual(sorted(listor), sorted(valda.MANDAT[2022]))


def ledamoter(mandat):
    return [{"parti": p, "listplats": i + 1} for p, n in mandat.items() for i in range(n)]


class TestGranskning(unittest.TestCase):
    def test_kommunens_mandat_godkanns(self):
        valda.granska(2022, ledamoter(valda.MANDAT[2022]))

    def test_fel_antal_fel_fordelning_saknad_och_dubbel_listplats_stoppar(self):
        ratt = ledamoter(valda.MANDAT[2022])
        fel_parti = [dict(ratt[0], parti="V")] + ratt[1:]
        utan_plats = [dict(ratt[0], listplats=None)] + ratt[1:]
        dubbel = [dict(ratt[0], listplats=2)] + ratt[1:]
        for rader in (ratt[:-1], fel_parti, utan_plats, dubbel):
            with self.assertRaises(SystemExit):
                valda.granska(2022, rader)


if __name__ == "__main__":
    unittest.main()
