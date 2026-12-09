"""Enkätbyggets steg ett i taget: insamlingen, serierna och utdatat."""

import unittest

from stod import ladda

insamling = ladda("enkater_insamling")
serier = ladda("enkater_serier")
utdata = ladda("enkater_utdata")


def rad(niva="kommun", **falt):
    r = {"källa": "Skolenkäten", "år": "2024", "respondentgrupp": "Elever",
         "årskurs": "åk 5", "omgång": "VT", "nivå": niva, "skola_id": "",
         "index_0_10": "7.5", "antal_svar": "100", "frågesats": "A",
         "skala_original": "1-4", "skolenhetskod": "", "källfil": "f.xlsx",
         "frågeområde_harmoniserat": "trygghet", "serie": "Trygghet",
         "huvudman": "Kungsbacka kommun", "skolnamn_vid_tillfället": "Skolan"}
    r.update(falt)
    return r


class TestInsamling(unittest.TestCase):
    def test_nyckeln_ar_en_namngiven_tupel(self):
        ins = insamling.samla([rad()], {})
        [nyckel] = ins.poster
        self.assertEqual((nyckel.kalla, nyckel.grupp, nyckel.entitet, nyckel.ar),
                         ("SI", "elever-ak5", "kungsbacka", 2024))
        self.assertEqual(ins.anvanda_filer, {"f.xlsx"})

    def test_riket_utan_kommunens_omgang_tas_inte_med(self):
        ins = insamling.samla([rad(), rad("riket", omgång="HT")], {})
        self.assertEqual({n.entitet for n in ins.poster}, {"kungsbacka"})

    def test_skolans_enheter_och_ar_noteras(self):
        ins = insamling.samla([
            rad("skola", skola_id="s1", skolenhetskod="11", år="2022"),
            rad("skola", skola_id="s1", skolenhetskod="11", år="2024")], {"s1": "Skolan"})
        self.assertEqual(ins.skoldata["s1"]["enheter"], {"11": [2022, 2024]})

    def test_tomt_ovrigt_omrade_och_okand_grupp(self):
        ins = insamling.samla([rad(frågeområde_harmoniserat="")], {})
        self.assertEqual(next(iter(ins.poster)).omrade, "ovrigt")
        with self.assertRaises(SystemExit):
            insamling.gruppen(rad(årskurs="åk 7"))

    def test_index_utanfor_skalan_stoppar(self):
        with self.assertRaises(SystemExit):
            insamling.post(rad(index_0_10="11"))


class TestSerier(unittest.TestCase):
    def test_brott_orsak_i_ordning(self):
        fore = {"ar": 2020, "v": 7.0, "sats": "A", "skala": "1-4"}
        self.assertEqual(serier.brott_orsak(dict(fore, v=None), fore), "dolt")
        self.assertEqual(serier.brott_orsak(dict(fore, skala="1-5", sats="B"), fore), "skala")
        self.assertEqual(serier.brott_orsak(dict(fore, sats="B"), fore), "fragor")
        self.assertEqual(serier.brott_orsak(dict(fore, ar=2023), fore), "glapp")
        self.assertIsNone(serier.brott_orsak(dict(fore, ar=2022), fore))

    def test_kommunen_far_bara_ha_en_rad(self):
        nyckel = insamling.Nyckel("SI", "elever-ak5", "kungsbacka", "trygghet", "T", 2024)
        post = (7.0, 10, "A", "1-4", "", "VT")
        with self.assertRaises(SystemExit):
            serier.arspunkt(nyckel, [post, post[:5] + ("HT",)])

    def test_skolans_enheter_slas_ihop(self):
        nyckel = insamling.Nyckel("SI", "elever-ak5", "s1", "trygghet", "T", 2024)
        p = serier.arspunkt(nyckel, [(8.0, 30, "A", "1-4", "1", "VT"),
                                     (6.0, 10, "A", "1-4", "2", "VT")])
        self.assertEqual((p["v"], p["n"]), (7.5, 40))


class TestUtdata(unittest.TestCase):
    def test_kallor_bara_de_som_star_i_manifestet(self):
        manifest = {"a": {"kalla": "SI", "omgang": "VT", "url": "u", "hamtad": "2026-01-01"}}
        self.assertEqual([k["fil"] for k in utdata.kallor({"a", "b"}, manifest)], ["a"])
        self.assertEqual(utdata.kallor({"a"}, None), [])
        self.assertEqual(utdata.hamtad(manifest), "2026-01-01")
        self.assertEqual(utdata.hamtad(None), "")

    def test_blandad_huvudman_stoppar(self):
        sd = {"huvudman": {"Kommunal", "Fristående"}, "grupper": set(),
              "namn": {}, "enheter": {}}
        with self.assertRaises(SystemExit):
            utdata.skolpost("s1", sd, {"s1": "Skolan"})


if __name__ == "__main__":
    unittest.main()
