"""hamta_enkater: länkarna plockas ur sidorna, filerna får ett manifest
med kontrollsumma, och en sida utan filer eller ett tunt register stoppar."""

import contextlib
import io
import json
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from stod import ladda

enkater = ladda("hamta_enkater")


@contextlib.contextmanager
def tillfallig_katalog():
    """RAW, MANIFEST och REGISTER i en tom katalog, och tyst utskrift."""
    with tempfile.TemporaryDirectory() as mapp:
        rot = Path(mapp)
        with mock.patch.multiple(enkater, ROT=rot, RAW=rot / "raw",
                                 MANIFEST=rot / "KALLFILER.csv",
                                 REGISTER=rot / "register.json"), \
             contextlib.redirect_stdout(io.StringIO()):
            yield rot


class TestLankarOchNamn(unittest.TestCase):
    def test_lankarna_med_andelsen_i_ordning_utan_dubbletter(self):
        html = ('<a href="/a.xlsx">A</a><a href="/b.pdf">B</a>'
                '<a href="/C.XLSX?v=1">C</a><a href="/a.xlsx">A igen</a>')
        self.assertEqual(enkater.lankar_i(html, ".xlsx"), ["/a.xlsx", "/C.XLSX?v=1"])

    def test_lokalt_namn_utan_konstiga_tecken_och_dubbel_andelse(self):
        vag = enkater.lokal_sokvag("si", "vt-2017", "https://x/Statistik%20%C3%A5k%205.xlsx.xlsx?a=1")
        self.assertEqual(vag.relative_to(enkater.RAW), Path("si/vt-2017/Statistik_k_5.xlsx"))


class TestManifest(unittest.TestCase):
    def test_saknat_manifest_ar_tomt_och_det_skrivna_gar_att_lasa(self):
        with tillfallig_katalog():
            self.assertEqual(enkater.las_manifest(), {})
            post = {"fil": "b", "kalla": "gr", "omgang": "2024", "url": "u",
                    "bytes": "3", "sha256": "x", "hamtad": ""}
            enkater.skriv_manifest({"b": post, "a": dict(post, fil="a")})
            self.assertEqual(list(enkater.las_manifest()), ["a", "b"])

    def test_ny_fil_hamtas_och_far_kontrollsumma(self):
        with tillfallig_katalog(), mock.patch.object(enkater, "hamta_bytes", return_value=b"abc"):
            poster = {}
            self.assertTrue(enkater.hamta_fil("https://x/f.pdf", "gr", "2024", poster))
            post = poster["gr/2024/f.pdf"]
            self.assertEqual((post["bytes"], post["sha256"][:8]), (3, "ba7816bf"))
            self.assertFalse(enkater.hamta_fil("https://x/f.pdf", "gr", "2024", poster))

    def test_befintlig_fil_utan_post_far_en_post_utan_hamtdatum(self):
        with tillfallig_katalog() as rot:
            (rot / "raw" / "gr" / "2024").mkdir(parents=True)
            (rot / "raw" / "gr" / "2024" / "f.pdf").write_bytes(b"abc")
            poster = {}
            self.assertFalse(enkater.hamta_fil("https://x/f.pdf", "gr", "2024", poster))
            self.assertEqual(poster["gr/2024/f.pdf"]["hamtad"], "")


class TestSidorna(unittest.TestCase):
    def test_skolenkaten_tar_bara_statistikfilerna(self):
        html = b'<a href="/statistik-skolenkaten-a.xlsx"></a><a href="/annat.xlsx"></a>'
        with mock.patch.object(enkater, "hamta_bytes", return_value=html), \
             mock.patch.object(enkater, "hamta_fil") as hamta_fil, \
             contextlib.redirect_stdout(io.StringIO()):
            enkater.hamta_skolenkaten({})
        urler = {c.args[0] for c in hamta_fil.call_args_list}
        self.assertEqual(urler, {enkater.SI + "/statistik-skolenkaten-a.xlsx"})

    def test_sida_utan_filer_stoppar(self):
        for funktion in (enkater.hamta_skolenkaten, enkater.hamta_gr):
            with mock.patch.object(enkater, "hamta_bytes", return_value=b"<a href='/x'>"), \
                 contextlib.redirect_stdout(io.StringIO()):
                with self.assertRaises(SystemExit):
                    funktion({})

    def test_gr_tar_bara_nedladdningarna(self):
        html = b'<a href="/download/r.pdf"></a><a href="/annat.pdf"></a>'
        with mock.patch.object(enkater, "hamta_bytes", return_value=html), \
             mock.patch.object(enkater, "hamta_fil") as hamta_fil, \
             contextlib.redirect_stdout(io.StringIO()):
            enkater.hamta_gr({})
        self.assertEqual({c.args[0] for c in hamta_fil.call_args_list},
                         {enkater.GR + "/download/r.pdf"})


def registersvar(antal):
    lista = {"data": {"attributes": [{"schoolUnitCode": str(k)} for k in range(antal)]}}
    enhet = {"data": {"attributes": {"displayName": "Skolan", "status": "Aktiv",
                                     "schoolTypeProperties": {"GR": {"grades": ["7"]}}}},
             "included": {"organizationNumber": "1", "attributes": {"displayName": "K"}}}
    return [json.dumps(lista).encode()] + [json.dumps(enhet).encode()] * antal


class TestRegistret(unittest.TestCase):
    def test_registret_skrivs_med_arskurserna(self):
        with tillfallig_katalog() as rot, \
             mock.patch.object(enkater, "hamta_bytes", side_effect=registersvar(100)):
            enkater.hamta_register()
            ut = json.loads((rot / "register.json").read_text(encoding="utf-8"))
        self.assertEqual(len(ut), 100)
        self.assertEqual((ut[0]["namn"], ut[0]["huvudman"], ut[0]["arskurser"]),
                         ("Skolan", "K", {"GR": ["7"]}))

    def test_for_fa_enheter_stoppar_och_skriver_inget(self):
        with tillfallig_katalog() as rot, \
             mock.patch.object(enkater, "hamta_bytes", side_effect=registersvar(3)):
            with self.assertRaises(SystemExit):
                enkater.hamta_register()
            self.assertFalse((rot / "register.json").exists())


if __name__ == "__main__":
    unittest.main()
