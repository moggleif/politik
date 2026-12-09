"""Kommun-, region- och riksdagsvalet bredvid varandra."""

import io
import json
import unittest
import zipfile

from stod import ROT, ladda

valen = ladda("valen")
kallor = ladda("valhamtning_kallor")
jamforbarhet = ladda("valhamtning_jamforbarhet")
hamtning_2026 = ladda("valhamtning_2026")
val = ladda("val")


class TestTreVal(unittest.TestCase):
    """Samma valdistrikt röstar i tre val samma dag, och sidan visar ett i
    taget. Det som gör att de kan ligga på samma sida är att de tre
    datafilerna har samma distrikt med samma slugar – markeringen ska
    överleva ett byte av val."""

    @classmethod
    def setUpClass(cls):
        cls.filer = {
            valnyckel: json.loads(
                (ROT / "docs" / f"data-{val['mapp']}.json")
                .read_text(encoding="utf-8"))
            for valnyckel, val in valen.VALEN.items()}

    def test_alla_tre_valen_ar_byggda(self):
        self.assertEqual(sorted(self.filer), ["kommun", "region", "riksdag"])

    def test_samma_valdistrikt_i_de_tre_valen(self):
        """Slug, namn och kod måste vara identiska – annars tappar sidan
        markerade distrikt när valet byts."""
        facit = None
        for valnyckel, data in sorted(self.filer.items()):
            nycklar = [(d["slug"], d["namn"], d["kod"]) for d in data["distrikt"]]
            if facit is None:
                facit = nycklar
            else:
                self.assertEqual(nycklar, facit, valnyckel)

    def test_samma_val_och_samma_overgangar(self):
        for valnyckel, data in sorted(self.filer.items()):
            self.assertEqual(data["ar"], [2010, 2014, 2018, 2022, 2026],
                             valnyckel)
            self.assertEqual(data["overgangar"],
                             ["2010-2014", "2014-2018", "2018-2022",
                              "2022-2026"], valnyckel)

    def test_varje_fil_bar_sitt_eget_namn_pa_valet(self):
        """Sidans texter läser namnet ur filen, så det måste stämma med
        vilket val filen är byggd ur."""
        for valnyckel, data in sorted(self.filer.items()):
            val = valen.VALEN[valnyckel]
            self.assertEqual(data["valNyckel"], valnyckel)
            self.assertEqual(data["valEtikett"], val["etikett"])
            self.assertEqual(data["val"], val["namn"])
            self.assertEqual(data["valKort"], val["kort"])
            self.assertEqual(data["valenKort"], val["valen"])
        namn = {d["val"] for d in self.filer.values()}
        self.assertEqual(len(namn), 3)

    def test_troskeln_galler_de_tre_valen_tillsammans(self):
        """Kungsbackaborna når tröskeln i kommunvalet men inte i
        regionvalet, och redovisas ändå för sig i båda: annars hade ett
        tomrum i kurvan över de tre valen ibland betytt "stod inte på
        valsedeln" och ibland "ligger i övriga". Till riksdagen ställer de
        inte upp, och då finns de inte alls."""
        koder = {v: [p["kod"] for p in d["partier"]]
                 for v, d in self.filer.items()}
        self.assertIn("Kbabo", koder["kommun"])
        self.assertIn("Kbabo", koder["region"])
        self.assertNotIn("Kbabo", koder["riksdag"])
        # Och partiet ligger under tröskeln i regionvalet – det är just
        # därför unionen behövs.
        totalt = self.filer["region"]["kommunTotalt"]
        toppen = max(100 * totalt["roster"]["Kbabo"][a] / totalt["giltiga"][a]
                     for a in map(str, self.filer["region"]["ar"])
                     if totalt["roster"]["Kbabo"][a] is not None)
        self.assertLess(toppen, self.filer["region"]["troskelProcent"])
        for valnyckel, lista in sorted(koder.items()):
            self.assertEqual(lista[-1], "ÖVR", valnyckel)

    def test_parti_utan_valsedel_ar_null_och_inte_noll(self):
        """Kungsbackaborna ställde upp i regionvalet till och med 2022 men
        inte 2026. Det året ska stå som null: en kurva som föll till noll
        hade sett ut som ett sammanbrott i stället för ett parti som inte
        var med."""
        region = self.filer["region"]
        self.assertIsNone(region["kommunTotalt"]["roster"]["Kbabo"]["2026"])
        self.assertEqual(region["kommunTotalt"]["roster"]["Kbabo"]["2022"], 715)
        for d in region["distrikt"]:
            self.assertIsNone(d["roster"]["Kbabo"]["2026"], d["namn"])
        # De år partiet fanns med är nollor riktiga nollor.
        kommun = self.filer["kommun"]["kommunTotalt"]["roster"]["Kbabo"]
        self.assertTrue(all(kommun[a] for a in kommun))

    def test_kallorna_pekar_pa_olika_filer(self):
        """Varje val hämtas ur sina egna resultatfiler; två val som pekar
        på samma fil vore samma siffror två gånger."""
        for a in ("2010", "2014", "2018", "2022"):
            urler = {d["kalla"][a]["kallaUrl"] for d in self.filer.values()}
            self.assertEqual(len(urler), 3, a)

    def test_kallor_finns_for_varje_val_och_ar(self):
        for valnyckel in valen.VALEN:
            self.assertEqual(sorted(kallor.KALLOR[valnyckel]),
                             valen.AR, valnyckel)

    def test_jamforbarheten_ar_gemensam(self):
        """Den hör till distrikten och inte till valet, och ligger därför
        i en enda fil som alla tre valen byggs med."""
        facit = None
        for valnyckel, data in sorted(self.filer.items()):
            per_distrikt = {d["slug"]: d["jamforbart"] for d in data["distrikt"]}
            if facit is None:
                facit = per_distrikt
            else:
                self.assertEqual(per_distrikt, facit, valnyckel)


class TestTreValKontroller(unittest.TestCase):
    """Hämtningens två egna kontroller: att jämförbarheten säger samma sak
    i de tre valen, och att 2026 års slutliga räkning används först när
    den omfattar Kungsbacka."""

    def bedomning(self, jamforbart=True):
        return {"2010-2014": {"13840101": {"jamforbart": True,
                                           "foregaende": [],
                                           "indelning": "O"}},
                "2022-2026": {"13840101": {"jamforbart": jamforbart,
                                           "foregaende": [],
                                           "indelning": "Kan jämföras"}}}

    def test_samma_bedomning_i_alla_val_gar_igenom(self):
        lika = {v: self.bedomning() for v in ("kommun", "region", "riksdag")}
        self.assertEqual(jamforbarhet.kontrollera_delad(lika),
                         self.bedomning())

    def test_olika_bedomning_avbryter(self):
        olika = {"kommun": self.bedomning(),
                 "riksdag": self.bedomning(jamforbart=False)}
        with self.assertRaises(SystemExit):
            jamforbarhet.kontrollera_delad(olika)

    def zip_med(self, distrikt):
        """En resultatfil som 2026 års zip ser ut."""
        rymd = io.BytesIO()
        with zipfile.ZipFile(rymd, "w") as z:
            z.writestr("Val_2026_slutlig_rostfordelning_00_RD.json",
                       json.dumps({"valdistrikt": distrikt}))
        return rymd.getvalue()

    def distrikt(self, kod, raknat, typ="valdistrikt"):
        return {"valdistriktskod": kod, "kommunkod": kod[:4], "namn": kod,
                "valdistriktstyp": typ,
                "rostfordelning": {"rosterPaverkaMandat": {"antalRoster": 1}}
                if raknat else None}

    def test_rakning_utan_kungsbacka_ar_inte_raknad(self):
        """Riksfilen för den slutliga räkningen publiceras så fort det
        första distriktet i landet är klart. Är Kungsbacka inte med säger
        den mindre än den preliminära räkningen."""
        raa = self.zip_med([self.distrikt("13840101", False),
                            self.distrikt("01800101", True)])
        self.assertFalse(hamtning_2026.raknad(raa))

    def test_rakning_med_hela_kungsbacka_ar_raknad(self):
        raa = self.zip_med([self.distrikt("13840101", True),
                            self.distrikt("13840102", True),
                            self.distrikt("138400", False, "uppsamlingsdistrikt"),
                            self.distrikt("01800101", False)])
        self.assertTrue(hamtning_2026.raknad(raa))

    def test_halvraknad_kommun_ar_inte_raknad(self):
        raa = self.zip_med([self.distrikt("13840101", True),
                            self.distrikt("13840102", False)])
        self.assertFalse(hamtning_2026.raknad(raa))

    def test_parti_utan_forkortning_laggs_i_ovriga(self):
        """Den slutliga räkningen tar med småpartier som saknar förkortning
        – bara partibeteckningen finns. De ska tolkas på namnet, inte
        krascha läsaren."""
        d = self.distrikt("13840101", True)
        d["rostfordelning"]["rosterPaverkaMandat"] = {
            "antalRoster": 101,
            "partiRoster": [
                {"partiforkortning": "M", "partibeteckning": "Moderaterna",
                 "antalRoster": 100},
                {"partiforkortning": None,
                 "partibeteckning": "Kalle Ankapartiet", "antalRoster": 1}]}
        distrikt, okanda, _ = hamtning_2026.las_2026(
            self.zip_med([d]), {})
        self.assertEqual(distrikt[0]["roster"], {"M": 100, "ÖVR": 1})
        self.assertEqual(okanda, {"Kalle Ankapartiet": 1})
