"""fullmaktige_youtube: spellistan och videosidorna, med påhittad sidata
där facit går att läsa av för hand."""

import json
import unittest

from stod import ladda

youtube = ladda("fullmaktige_youtube")


def sida(data: dict, efter: str = "") -> str:
    return f"<script>var ytInitialData = {json.dumps(data)};</script>{efter}"


def post(vid, *texter) -> dict:
    return {"lockupViewModel": {"contentId": vid, "delar": [{"content": t} for t in texter]}}


SPELLISTA = sida({"x": [post("a1", "Kungsbacka kommunfullmäktige 12 dec", "1:02:03"),
                        post("b2", "Kommunfullmäktige 7 nov", "58:10", "Ny")]}, '"3 videor"')
VIDEO = sida({"v": {"videoViewCountRenderer": {"viewCount": {"simpleText": "1 234 visningar"}}},
              "d": {"dateText": {"simpleText": "Streamades live 12 dec. 2024"}}})


class TestSpellistan(unittest.TestCase):
    def test_videor_och_angivet_antal(self):
        self.assertEqual(youtube.las_spellistan(SPELLISTA), ([
            {"id": "a1", "titel": "Kungsbacka kommunfullmäktige 12 dec", "langd": "1:02:03"},
            {"id": "b2", "titel": "Kommunfullmäktige 7 nov", "langd": "58:10"},
        ], 3))

    def test_video_utan_langd_stoppar(self):
        with self.assertRaises(SystemExit):
            youtube.las_spellistan(sida({"x": [post("a1", "Kommunfullmäktige")]}, "1 videor"))

    def test_spellista_utan_antal_stoppar(self):
        with self.assertRaises(SystemExit):
            youtube.las_spellistan(sida({"x": [post("a1", "Kommunfullmäktige", "1:00")]}))

    def test_sida_utan_data_stoppar(self):
        with self.assertRaises(SystemExit):
            youtube.las_spellistan("<html></html>")


class TestVideon(unittest.TestCase):
    def test_visningar_och_datum(self):
        self.assertEqual(youtube.las_video("a1", VIDEO),
                         {"visningar": 1234, "datumtext": "Streamades live 12 dec. 2024"})

    def test_forkortat_tal_stoppar(self):
        with self.assertRaises(SystemExit):
            youtube.las_video("a1", VIDEO.replace("1\\u00a0234 visningar", "1,2 tn visningar"))

    def test_utan_datum_stoppar(self):
        with self.assertRaises(SystemExit):
            youtube.las_video("a1", VIDEO.replace("dateText", "annat"))


if __name__ == "__main__":
    unittest.main()
