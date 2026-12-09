"""Förtidsröstningen: områdenas nycklar och Valmyndighetens filer."""

import unittest

from stod import ladda

fortidsroster_omraden = ladda("fortidsroster_omraden")
hamta_fortidsroster = ladda("hamta_fortidsroster")
val = ladda("val")


class TestFortidsrosterSlug(unittest.TestCase):
    """Adressen ?omrade=<slug> ska bildas med samma regler som K.slug i
    docs/gemensam-tal.js, så att länken fungerar åt båda hållen."""

    FALL = [
        ("Kungsbacka", "kungsbacka"),
        ("Hallands län", "hallands-lan"),
        ("Västra Götalands län", "vastra-gotalands-lan"),
        ("Malung-Sälen", "malung-salen"),
        ("Östra Göinge", "ostra-goinge"),
        ("Upplands Väsby", "upplands-vasby"),
        ("Hela riket", "hela-riket"),
        ("Åre", "are"),
    ]

    def test_slug(self):
        for namn, vantat in self.FALL:
            self.assertEqual(fortidsroster_omraden.slug(namn), vantat, namn)

    def test_krock_far_lanet_efter_sig(self):
        """Håbo (Uppsala län) och Habo (Jönköpings län) blir båda "habo"."""
        reg = {
            "03": {"kod": "03", "namn": "Uppsala län", "typ": "lan", "lan": None},
            "06": {"kod": "06", "namn": "Jönköpings län", "typ": "lan", "lan": None},
            "0305": {"kod": "0305", "namn": "Håbo", "typ": "kommun", "lan": "03"},
            "0643": {"kod": "0643", "namn": "Habo", "typ": "kommun", "lan": "06"},
        }
        fortidsroster_omraden.satt_slugs(reg)
        self.assertEqual(reg["0305"]["slug"], "habo-uppsala-lan")
        self.assertEqual(reg["0643"]["slug"], "habo-jonkopings-lan")


class TestSlugSammaRegelOverallt(unittest.TestCase):
    """Adressnyckeln bildas på tre ställen och måste bli densamma överallt.

    fortidsroster_omraden.slug ger ?omrade=, val.slug ger ?distrikt= och
    K.slug i docs/gemensam-tal.js läser tillbaka båda i webbläsaren. Skiljer
    de sig åt hittar sidan inte det område eller distrikt som länken
    pekar ut. Facit nedan är samma lista som i tests/test_gemensam.js,
    som pinnar JavaScript-sidan av samma regel.
    """

    FALL = [
        ("Kungsbacka", "kungsbacka"),
        ("Hallands län", "hallands-lan"),
        ("Västra Götalands län", "vastra-gotalands-lan"),
        ("Östra Göinge", "ostra-goinge"),
        ("Åre", "are"),
        ("Fjärås Bräcka", "fjaras-bracka"),
        ("Malung-Sälen", "malung-salen"),
        ("Kolla Norra", "kolla-norra"),
        ("Café Ö", "cafe-o"),
        # Namn utanför svenskan förekommer inte bland valdistrikten, men
        # regeln ska ändå vara en och densamma: bokstaven behålls, bara
        # tecknet ovanpå faller bort.
        ("Ñuñoa", "nunoa"),
        ("São Paulo", "sao-paulo"),
        ("  Hela riket  ", "hela-riket"),
        ("A/B & C", "a-b-c"),
        ("2026", "2026"),
    ]

    def test_bada_implementationerna_ger_facit(self):
        for namn, vantat in self.FALL:
            self.assertEqual(val.slug(namn), vantat, f"val.slug({namn!r})")
            self.assertEqual(fortidsroster_omraden.slug(namn), vantat,
                             f"fortidsroster_omraden.slug({namn!r})")

    def test_sammansatt_form_ger_samma_nyckel(self):
        """"Åre" med kombinerande ring ska ge samma nyckel som med ett
        enda tecken – xlsx-filer från källorna kan bära båda formerna."""
        sammansatt = "Åre"
        self.assertEqual(val.slug(sammansatt), "are")
        self.assertEqual(fortidsroster_omraden.slug(sammansatt), "are")


class TestFortidsrosterCsv(unittest.TestCase):
    """hamta_fortidsroster: de två filformaten ska tolkas lika."""

    RUBRIK = "LÄNSKOD;LÄN;KOMMUNKOD;KOMMUN;LOKALID;LOKAL;{d1};{d2};TOTAL"
    RAD = "13;Halland;84;Kungsbacka;1384001;Lokalen;5;7;12"

    def test_utf8_med_bom_och_lf(self):
        text = self.RUBRIK.format(d1="2026-08-26", d2="2026-08-27") + "\n" + self.RAD + "\n"
        datum, rader = hamta_fortidsroster.tolka_csv(b"\xef\xbb\xbf" + text.encode("utf-8"))
        self.assertEqual(datum, ["2026-08-26", "2026-08-27"])
        self.assertEqual(rader[0]["perDag"], {"2026-08-26": 5, "2026-08-27": 7})
        self.assertEqual(rader[0]["TOTAL"], 12)
        self.assertEqual(rader[0]["LÄNSKOD"], "13")

    def test_latin1_med_cr_och_tidsstamplade_rubriker(self):
        """2022 års fil: Latin-1, enbart vagnretur som radbrytning och
        "2022-08-24 00:00:00" som kolumnrubrik."""
        text = (self.RUBRIK.format(d1="2022-08-24 00:00:00", d2="2022-08-25 00:00:00")
                + "\r" + self.RAD.replace("Lokalen", "Åsa Gårdsskola") + "\r")
        datum, rader = hamta_fortidsroster.tolka_csv(text.encode("latin-1"))
        self.assertEqual(datum, ["2022-08-24", "2022-08-25"])
        self.assertEqual(rader[0]["LOKAL"], "Åsa Gårdsskola")
        self.assertEqual(rader[0]["perDag"]["2022-08-25"], 7)

    def test_aldre_valpresentationer_med_sma_rubriker(self):
        """2010–2018: Latin-1, LF och rubrikerna "lan;län;kom;kommun;
        lokalid;lokal;…;Totalt" – ska översättas till 2026 års namn."""
        text = ("lan;län;kom;kommun;lokalid;lokal;2018-08-22;2018-08-23;Totalt\n"
                "13;Hallands län;84;Kungsbacka;10757;Kungsmässan;411;508;919\n")
        datum, rader = hamta_fortidsroster.tolka_csv(text.encode("latin-1"))
        self.assertEqual(datum, ["2018-08-22", "2018-08-23"])
        self.assertEqual(rader[0]["LÄNSKOD"], "13")
        self.assertEqual(rader[0]["KOMMUNKOD"], "84")
        self.assertEqual(rader[0]["LOKAL"], "Kungsmässan")
        self.assertEqual(rader[0]["TOTAL"], 919)

    def test_andrad_layout_stoppar(self):
        text = "LÄNSKOD;LÄN;NÅGOT ANNAT;2026-08-26;TOTAL\n13;Halland;x;1;1\n"
        with self.assertRaises(SystemExit):
            hamta_fortidsroster.tolka_csv(text.encode("utf-8"))
