"""hamta_harkomst: kartfilerna läses, ytan rastreras och metoden
kontrollerar sig själv mot Valmyndighetens jämförbara distrikt."""

import io
import json
import struct
import unittest
import zipfile
from unittest import mock

from stod import ladda

harkomst = ladda("hamta_harkomst")
geometri = ladda("harkomst_geometri")
rakning = ladda("harkomst_rakning")
shapefil = ladda("harkomst_shapefil")


def kvadrat(x0, y0, sida):
    return [(x0, y0), (x0 + sida, y0), (x0 + sida, y0 + sida), (x0, y0 + sida)]


def distrikt(kod, ringar, namn=None):
    return {"kod": kod, "namn": namn or kod, "ringar": ringar,
            "bbox": geometri.omslutande(ringar), "yta": geometri.yta(ringar)}


def dbf(falt, poster):
    """En dBase-fil med teckenfält: falt är [(namn, längd)]."""
    postlangd = 1 + sum(langd for _, langd in falt)
    huvudlangd = 32 + 32 * len(falt) + 1
    huvud = bytes(4) + struct.pack("<IHH", len(poster), huvudlangd, postlangd) + bytes(20)
    beskrivning = b"".join(namn.encode().ljust(11, b"\0") + b"C" + bytes(4)
                           + bytes([langd]) + bytes(15) for namn, langd in falt)
    rader = b"".join(b" " + b"".join(v.encode().ljust(langd) for v, (_, langd)
                                     in zip(post, falt)) for post in poster)
    return huvud + beskrivning + b"\x0d" + rader


def shp(former):
    """En shapefil med polygoner (typ 5) eller, för None, en punkt (typ 1)."""
    poster = b""
    for nr, ringar in enumerate(former, 1):
        if ringar is None:
            innehall = struct.pack("<Idd", 1, 0.0, 0.0)
        else:
            punkter = [p for r in ringar for p in r]
            delar = [sum(len(r) for r in ringar[:i]) for i in range(len(ringar))]
            innehall = (struct.pack("<I4d", 5, 0, 0, 0, 0)
                        + struct.pack("<II", len(ringar), len(punkter))
                        + struct.pack(f"<{len(delar)}I", *delar)
                        + struct.pack(f"<{2 * len(punkter)}d", *(k for p in punkter for k in p)))
        poster += struct.pack(">II", nr, len(innehall) // 2) + innehall
    return bytes(100) + poster


class TestKartfilerna(unittest.TestCase):
    def test_dbf_ger_en_dict_per_post(self):
        raa = dbf([("KOM", 4), ("VD", 8)], [("1384", "13840101"), ("1383", "13830101")])
        self.assertEqual(shapefil.las_dbf(raa), [{"KOM": "1384", "VD": "13840101"},
                                                 {"KOM": "1383", "VD": "13830101"}])

    def test_shp_ger_ringar_och_tom_lista_for_annat_an_polygoner(self):
        ringar = [kvadrat(0, 0, 10), kvadrat(2, 2, 2)]
        self.assertEqual(shapefil.las_shp(shp([ringar, None])), [ringar, []])

    def test_2018_bara_kommunens_polygoner(self):
        poster = [("1384", "13840101", "Ett"), ("1383", "13830101", "Annan"),
                  ("1384", "13840102", "Punkt")]
        former = [[kvadrat(0, 0, 10)], [kvadrat(0, 0, 10)], None]
        arkiv = io.BytesIO()
        with zipfile.ZipFile(arkiv, "w") as z:
            z.writestr("alla_valdistrikt.dbf",
                       dbf([("KOM", 4), ("VD", 8), ("VD_NAMN", 10)], poster))
            z.writestr("alla_valdistrikt.shp", shp(former))
        with mock.patch.object(harkomst, "hamta", return_value=arkiv.getvalue()):
            [ett] = harkomst.distrikt_2018()
        self.assertEqual((ett["kod"], ett["namn"], ett["yta"], ett["bbox"]),
                         ("13840101", "Ett", 100.0, (0, 0, 10, 10)))

    def test_2022_polygon_och_multipolygon(self):
        def feature(kod, typ, koordinater):
            return {"properties": {"Lkfv": kod, "Vdnamn": f" {kod} "},
                    "geometry": {"type": typ, "coordinates": koordinater}}
        ring = [list(p) for p in kvadrat(0, 0, 1)]
        karta = {"features": [feature("13840101", "Polygon", [ring]),
                              feature("13840102", "MultiPolygon", [[ring], [ring]]),
                              feature("13830101", "Polygon", [ring])]}
        arkiv = io.BytesIO()
        with zipfile.ZipFile(arkiv, "w") as z:
            z.writestr("karta.geojson", json.dumps(karta))
        with mock.patch.object(harkomst, "hamta", return_value=arkiv.getvalue()):
            ut = harkomst.distrikt_2022()
        self.assertEqual([(d["kod"], d["namn"], len(d["ringar"])) for d in ut],
                         [("13840101", "13840101", 1), ("13840102", "13840102", 2)])


class TestGeometrin(unittest.TestCase):
    def test_yta_med_hal_som_ritas_at_andra_hallet(self):
        hal = list(reversed(kvadrat(2, 2, 4)))
        self.assertEqual(geometri.yta([kvadrat(0, 0, 10)]), 100.0)
        self.assertEqual(geometri.yta([kvadrat(0, 0, 10), hal]), 84.0)

    def test_inuti_och_i_halet(self):
        ringar = [kvadrat(0, 0, 10), kvadrat(2, 2, 4)]
        self.assertTrue(geometri.inuti(1, 1, ringar))
        self.assertFalse(geometri.inuti(4, 4, ringar))
        self.assertFalse(geometri.inuti(11, 1, ringar))

    def test_rastreringen_delar_lika_mellan_tva_halvor(self):
        nytt = distrikt("ny", [kvadrat(0, 0, 100)])
        vanster = distrikt("v", [[(0, 0), (50, 0), (50, 100), (0, 100)]])
        hoger = distrikt("h", [[(50, 0), (100, 0), (100, 100), (50, 100)]])
        langt_bort = distrikt("x", [kvadrat(500, 500, 10)])
        inne, traff, steg = geometri.rastrera(nytt, [vanster, hoger, langt_bort])
        self.assertEqual(steg, geometri.MINSTA_RUTA_M)
        self.assertEqual(inne, 400)
        self.assertEqual(traff, {"v": 200, "h": 200})


class TestRakna(unittest.TestCase):
    def test_andelarna_av_nytt_och_av_gammalt(self):
        nytt = distrikt("ny", [kvadrat(0, 0, 100)], "Nytt")
        gammalt = distrikt("g", [kvadrat(0, 0, 200)], "Gammalt")
        ut = rakning.rakna([nytt], [gammalt])
        self.assertEqual(ut, {"ny": {"namn": "Nytt", "fran": [{
            "kod": "g", "namn": "Gammalt", "andelAvNytt": 100.0, "andelAvGammalt": 25.0}]}})

    def test_smulor_under_en_procent_tas_inte_med(self):
        nytt = distrikt("ny", [kvadrat(0, 0, 1000)])
        stort = distrikt("s", [[(0, 0), (995, 0), (995, 1000), (0, 1000)]])
        smula = distrikt("m", [[(995, 0), (1000, 0), (1000, 1000), (995, 1000)]])
        self.assertEqual([f["kod"] for f in rakning.rakna([nytt], [stort, smula])["ny"]["fran"]],
                         ["s"])

    def test_distrikt_utan_punkter_stoppar(self):
        tomt = {"kod": "ny", "namn": "Tomt", "ringar": [[(0, 0), (0, 0), (0, 0)]],
                "bbox": (0, 0, 0, 0)}
        with self.assertRaises(SystemExit):
            rakning.rakna([tomt], [])


class TestKontroll(unittest.TestCase):
    HARKOMST = {"a": {"namn": "A", "fran": [{"kod": "a", "andelAvNytt": 92.6}]},
                "b": {"namn": "B", "fran": [{"kod": "b", "andelAvNytt": 99.0}]},
                "ny": {"namn": "Ny", "fran": [{"kod": "a", "andelAvNytt": 100.0}]}}

    def jamforbarhet(self, *koder):
        return {"overgangar": {rakning.OVERGANG: {k: {"jamforbart": True} for k in koder}}}

    def test_lagsta_egentraffen_redovisas(self):
        self.assertEqual(rakning.kontrollera(self.HARKOMST, self.jamforbarhet("a", "b")),
                         {"jamforbaraDistrikt": 2, "lagstaEgentraff": 92.6,
                          "lagstaEgentraffDistrikt": "A", "kravEgentraff": 85.0})

    def test_jamforbart_distrikt_som_inte_traffar_sig_sjalvt_stoppar(self):
        with self.assertRaises(SystemExit):
            rakning.kontrollera(self.HARKOMST, self.jamforbarhet("ny"))

    def test_inget_jamforbart_distrikt_stoppar(self):
        with self.assertRaises(SystemExit):
            rakning.kontrollera(self.HARKOMST, {})


if __name__ == "__main__":
    unittest.main()
