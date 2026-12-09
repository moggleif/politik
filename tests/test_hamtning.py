"""hamtning: den gemensamma hämtningen, med en påhittad öppnare i stället
för nätet och utan att vänta på riktigt."""

import contextlib
import io
import json
import unittest
import urllib.error
from unittest import mock

from stod import ladda

hamtning = ladda("hamtning")


class Svar(io.BytesIO):
    """Ett svar som går att använda i with, som urlopen:s."""


def http_fel(kod):
    return urllib.error.HTTPError("https://x.se/", kod, "fel", {}, None)


class Oppnare:
    """Ger svaren i tur och ordning; ett undantag kastas i stället för att ges."""

    def __init__(self, *svar):
        self.svar = list(svar)
        self.begaran = []

    def __call__(self, req, timeout, **_valen):
        self.begaran.append((req, timeout))
        svar = self.svar.pop(0)
        if isinstance(svar, Exception):
            raise svar
        return Svar(svar)


class TestHamtning(unittest.TestCase):
    def kor(self, oppnare, funktion, *argument):
        with mock.patch.object(hamtning, "oppna", oppnare), \
                mock.patch.object(hamtning, "vanta") as vanta, \
                contextlib.redirect_stdout(io.StringIO()):
            try:
                return funktion(*argument), vanta
            finally:
                self.vanta = vanta

    def test_lyckat_svar_med_user_agent_och_tidsgrans(self):
        oppnare = Oppnare(b"abc")
        svar, vanta = self.kor(oppnare, hamtning.hamta, "https://x.se/a")
        req, tidsgrans = oppnare.begaran[0]
        self.assertEqual((svar, req.get_header("User-agent"), tidsgrans),
                         (b"abc", hamtning.ANVANDARAGENT, hamtning.TIDSGRANS))
        vanta.assert_not_called()

    def test_503_och_bruten_koppling_foljs_av_lyckat_svar(self):
        oppnare = Oppnare(http_fel(503), ConnectionResetError("bruten"), b"ok")
        svar, vanta = self.kor(oppnare, hamtning.hamta, "https://x.se/a")
        self.assertEqual(svar, b"ok")
        self.assertEqual([c.args[0] for c in vanta.call_args_list], [2, 4])

    def test_ger_upp_efter_sista_forsoket(self):
        oppnare = Oppnare(*[http_fel(429)] * hamtning.FORSOK)
        with self.assertRaises(urllib.error.HTTPError):
            self.kor(oppnare, hamtning.hamta, "https://x.se/a")
        self.assertEqual(self.vanta.call_count, hamtning.FORSOK - 1)

    def test_404_ges_direkt(self):
        with self.assertRaises(urllib.error.HTTPError):
            self.kor(Oppnare(http_fel(404)), hamtning.hamta, "https://x.se/a")
        self.vanta.assert_not_called()

    def test_egna_rubriker_och_paus(self):
        oppnare = Oppnare(TimeoutError(), b"\xef\xbb\xbftext")
        svar, vanta = self.kor(oppnare, hamtning.hamta_text, "https://x.se/a",
                               {"Accept-Language": "sv"}, 10)
        self.assertEqual(svar, "text")
        self.assertEqual(oppnare.begaran[0][0].get_header("Accept-language"), "sv")
        vanta.assert_called_once_with(10)

    def test_for_stort_svar_stannar_utan_omforsok(self):
        oppnare = Oppnare(b"x" * 11, b"ok")
        with mock.patch.object(hamtning, "STORSTA_SVAR", 10), self.assertRaises(hamtning.ForStortSvar):
            self.kor(oppnare, hamtning.hamta, "https://x.se/a")
        self.assertEqual(len(oppnare.begaran), 1)

    def test_svar_precis_vid_gransen_lases(self):
        with mock.patch.object(hamtning, "STORSTA_SVAR", 10):
            self.assertEqual(self.kor(Oppnare(b"x" * 10), hamtning.hamta, "https://x.se/a")[0], b"x" * 10)

    def test_json_och_posta(self):
        oppnare = Oppnare(b'{"a": 1}', b'{"b": 2}')
        self.assertEqual(self.kor(oppnare, hamtning.hamta_json, "https://x.se/a")[0], {"a": 1})
        self.assertEqual(self.kor(oppnare, hamtning.posta, "https://x.se/b", {"q": 1})[0], {"b": 2})
        req = oppnare.begaran[1][0]
        self.assertEqual((req.get_method(), json.loads(req.data), req.get_header("Content-type")),
                         ("POST", {"q": 1}, "application/json"))


class TestLasAret(unittest.TestCase):
    def las(self, las):
        utskrift = io.StringIO()
        with contextlib.redirect_stdout(utskrift):
            data = hamtning.las_aret(2024, las)
        return data, utskrift.getvalue()

    def test_aret_lases(self):
        self.assertEqual(self.las(lambda ar: {"ar": ar}), ({"ar": 2024}, ""))

    def test_natfel_hoppas_over_med_en_rad(self):
        def las(_ar):
            raise urllib.error.URLError("nere")
        self.assertEqual(self.las(las), (None, "  2024: kunde inte hämta (<urlopen error nere>)\n"))

    def test_inga_rader(self):
        self.assertIn("inte publicerat", self.las(lambda _ar: None)[1])

    def test_fel_i_tolkningen_stoppar(self):
        def las(_ar):
            raise KeyError("kolumn")
        with self.assertRaises(KeyError):
            self.las(las)


if __name__ == "__main__":
    unittest.main()
