"""hamta_kandidaturer_historik: Valmyndighetens rådata 2010, 2014 och 2018
tolkade till Kungsbackas listor, och listorna grupperade per parti."""

import unittest

from stod import csvtext, ladda

hist = ladda("hamta_kandidaturer_historik")

HUVUD_2018 = ["VALTYP", "VALOMRÅDESKOD", "PARTIBETECKNING", "PARTIKOD", "LISTNUMMER",
              "VALKRETSNAMN", "ORDNING", "KANDIDATNUMMER", "NAMN", "ÅLDER_PÅ_VALDAGEN",
              "KÖN", "FOLKBOKFÖRINGSORT", "VALSEDELSUPPGIFT"] + [f"x{i}" for i in range(9)]


def rad_2018(valtyp="K", kod="1384", ordning="1"):
    return [valtyp, kod, "Moderaterna", "1", "11", "Kungsbacka", ordning, "77",
            "Namnet gallrat", "52", "K", "Kungsbacka", "52 år, lärare"] + [""] * 9


def rad_2014(kommunkod="84", kommun="Kungsbacka", krets="Västra", plats="1"):
    return ["K", "13", "Halland", kommunkod, kommun, "1", krets, "M", "", "5", plats,
            "9", "Namnet gallrat", "40", "M", "40 år, ingenjör"]


def kandidat(parti="M", krets="Västra", plats=1, **extra):
    return dict({"parti": parti, "kod": None, "listnummer": "5", "valkrets": krets,
                 "plats": plats, "kandidatnummer": "9", "namn_i_kallan": "x",
                 "alder": "40", "kon": "M", "ort": None, "uppgift": "u"}, **extra)


XML_2010 = """<VAL><OMRÅDE KOD="{kod}"/><LÄN><VALKRETS NAMN="Kungsbacka">
<PARTI BETECKNING="Moderaterna" KOD="1"><VALSEDEL LISTNUMMER="3">
<KANDIDAT ORDNING="2" KÖN="Kvinna" ÅLDER="45" KANDIDATUPPGIFT="45 år"/>
<KANDIDAT ORDNING="1" KÖN="Man" ÅLDER="60" KANDIDATUPPGIFT="60 år"/>
</VALSEDEL></PARTI></VALKRETS></LÄN></VAL>"""


class TestRadata(unittest.TestCase):
    def test_las_latin1_och_radslut(self):
        self.assertEqual(hist.las("å;b\r\nc;d\re;f".encode("latin-1")),
                         [["å", "b"], ["c", "d"], ["e", "f"]])

    def test_2018_bara_kommunvalet_i_kungsbacka_med_lista(self):
        raa = csvtext(HUVUD_2018, rad_2018(), rad_2018(valtyp="R"), rad_2018(kod="1380"),
                      rad_2018(ordning="")).encode("latin-1")
        [rad] = hist.rader_2018(raa)
        self.assertEqual((rad["parti"], rad["plats"], rad["alder"], rad["ort"], rad["uppgift"]),
                         ("Moderaterna", 1, "52", "Kungsbacka", "52 år, lärare"))

    def test_2014_bara_kungsbacka(self):
        raa = csvtext(rad_2014(), rad_2014(kommunkod="80")).encode("latin-1")
        [rad] = hist.rader_2014(raa)
        self.assertEqual((rad["parti"], rad["valkrets"], rad["plats"], rad["kod"], rad["ort"]),
                         ("M", "Västra", 1, None, None))

    def test_2014_fel_kommunnamn_avbryter(self):
        with self.assertRaises(SystemExit):
            hist.rader_2014(csvtext(rad_2014(kommun="Varberg")).encode("latin-1"))

    def test_2010_xml_med_kon_som_bokstav(self):
        rader = hist.rader_2010(XML_2010.format(kod="1384").encode())
        self.assertEqual([(r["plats"], r["kon"], r["alder"], r["listnummer"]) for r in rader],
                         [(2, "K", "45", "3"), (1, "M", "60", "3")])

    def test_2010_annan_kommun_avbryter(self):
        with self.assertRaises(SystemExit):
            hist.rader_2010(XML_2010.format(kod="1380").encode())


class TestBygg(unittest.TestCase):
    def test_identiska_valkretsar_slas_ihop(self):
        rader = [kandidat(krets=k, plats=p) for k in ("Västra", "Östra") for p in (2, 1)]
        [parti] = hist.bygg(2014, rader)["partier"]
        self.assertEqual(parti["valkretsar_med_samma_lista"], ["Västra", "Östra"])
        [lista] = parti["listor"]
        self.assertEqual([(k["plats"], k["alder"], k["namn"]) for k in lista["kandidater"]],
                         [(1, 40, None), (2, 40, None)])

    def test_olika_valkretslistor_avbryter(self):
        rader = [kandidat(krets="Västra"), kandidat(krets="Östra", alder="41")]
        with self.assertRaises(SystemExit):
            hist.bygg(2014, rader)

    def test_hopp_i_listplatserna_avbryter(self):
        with self.assertRaises(SystemExit):
            hist.bygg(2014, [kandidat(plats=1), kandidat(plats=3)])

    def test_alder_som_inte_ar_tal_blir_none_och_tom_ort_none(self):
        [parti] = hist.bygg(2018, [kandidat(alder="", ort="")])["partier"]
        [k] = parti["listor"][0]["kandidater"]
        self.assertEqual((k["alder"], k["ort"]), (None, None))

    def test_huvudet_och_namnstatus_per_ar(self):
        ut = {ar: hist.bygg(ar, [kandidat()]) for ar in (2010, 2018)}
        self.assertEqual(ut[2018]["kalla"], hist.KALLA[2018])
        self.assertIn("ort/yrke", ut[2018]["namn_status"])
        self.assertNotIn("ort", ut[2010]["namn_status"])

    def test_partierna_sorteras(self):
        ut = hist.bygg(2018, [kandidat(parti="S"), kandidat(parti="C")])
        self.assertEqual([p["namn"] for p in ut["partier"]], ["C", "S"])


if __name__ == "__main__":
    unittest.main()
