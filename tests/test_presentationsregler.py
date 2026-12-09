"""Avskrifterna, presentationsreglerna och xlsx-läsaren."""

import json
import unittest

from stod import ROT, ladda, sidans_skript

xlsx_lasare = ladda("xlsx_lasare")



def tomma_prefix(rader: list):
    """(u, annan): u saknar mätvärden och dess namn är ett äkta prefix av
    en annan utbildning på samma skola."""
    for u in rader:
        if u["antagningspoang"] is not None or u["medelmeritvarde"] is not None:
            continue
        yield from ((u, annan) for annan in rader
                    if annan is not u and annan["skola"] == u["skola"]
                    and annan["utbildning"].startswith(u["utbildning"])
                    and annan["utbildning"] != u["utbildning"])

class TestAvskrifter(unittest.TestCase):
    """Vaktar avskrifterna mot kända fel i PDF-utläsningen."""

    def test_inga_sidbrytningsfragment_i_antagningen(self):
        """Ett utbildningsnamn som bryts mot en radlinje i GR:s rapport
        blir en extra rad med avhugget namn och sidfotstext i
        talkolumnerna. Kännetecknet: namnet är ett äkta prefix av ett
        annat namn på samma skola, brottet ligger vid en ordgräns, och
        raden saknar egna mätvärden. Ett sådant fragment låg i
        antagning_2022 och blev en egen tom utbildning på sidan.
        """
        for fil in sorted((ROT / "data" / "antagning").glob("antagning_*.json")):
            rader = json.loads(fil.read_text(encoding="utf-8"))["utbildningar"]
            for u, annan in tomma_prefix(rader):
                rest = annan["utbildning"][len(u["utbildning"]):]
                self.assertNotIn(rest[:1], (" ", ","),
                                 f"{fil.name}: {u['utbildning']!r} ser ut att "
                                 f"vara ett avhugget {annan['utbildning']!r}")


class TestPresentationsregler(unittest.TestCase):
    """Regressionsvakter för metodproblem i presentationen.

    Texttesterna är medvetet bokstavliga: de låser inte designen, bara
    specifika misstag som en granskning hittat och som inte får komma
    tillbaka – ett blandat felmått på startsidan, individpåståenden om
    aggregerade kullar och för kategoriska påståenden om betygsstatistik.
    """

    def las_text(self, vag):
        return (ROT / vag).read_text(encoding="utf-8")

    def las_json(self, namn):
        return json.loads((ROT / "docs" / namn).read_text(encoding="utf-8"))

    def test_startsidan_laser_inte_det_horisontblandade_felmattet(self):
        """skevhet.medelAbsPct blandar prognoshorisonter och låter gamla
        årgångar väga tyngre; startsidan ska visa felet per horisont ur
        perAvstand i stället."""
        js = sidans_skript("index")
        self.assertNotIn("data.skevhet.medelAbsPct", js)
        self.assertIn("perAvstand", js)

    def test_startsidan_vaktar_sista_arrayelementet(self):
        """Sammanfattningsrader ska bygga på senaste post MED data, inte
        blint på sista arrayelementet."""
        self.assertIn("sistaMed", sidans_skript("index"))

    def test_anvandartext_pastarr_inte_individuppfoljning(self):
        """Kulljämförelsen parar aggregerade grupper (antagning år X mot
        avgångselever år X+3); användartexten får inte antyda att samma
        individer följs."""
        texter = {vag: self.las_text(vag) for vag in (
            "docs/index.html", "README.md", "docs/antagning-till-examen.html")}
        texter["docs/index*.js"] = sidans_skript("index")
        for vag, text in texter.items():
            text = text.lower()
            for forbjudet in ("följ samma kull", "samma kull, in och ut",
                              "följ en årskull", "kan följas hela vägen",
                              "följas från antagning till examen"):
                self.assertNotIn(forbjudet, text, f"{vag}: {forbjudet!r}")

    def test_gymnasiebetygen_pastas_inte_bara_publiceras_samlat(self):
        """Att gymnasiet 'bara' publicerar ett samlat betygssnitt är för
        kategoriskt – det som är sant är att statistiken som används HÄR
        redovisar en samlad betygspoäng per program."""
        for vag in ("docs/index.html", "README.md", "docs/amnesbetyg.html"):
            self.assertNotIn("bara ett samlat betygssnitt",
                             self.las_text(vag), vag)

    def test_perAvstand_har_startsidans_horisonter(self):
        for namn in ("data.json", "data-16-19.json"):
            avstand = {r["avstand"] for r in self.las_json(namn)["perAvstand"]}
            for k in (1, 3, 5):
                self.assertIn(k, avstand, namn)

    def test_procenttal_i_sammanfattningarna_ar_rimliga(self):
        for namn in ("data.json", "data-16-19.json"):
            d = self.las_json(namn)
            for r in d["perAvstand"]:
                self.assertTrue(0 <= r["medelAbsPct"] <= 100, (namn, r))
                self.assertTrue(-100 <= r["medelPct"] <= 100, (namn, r))
            self.assertTrue(0 <= d["skevhet"]["medelAbsPct"] <= 100, namn)

    def test_procenttal_i_betyg_och_pendling_ar_rimliga(self):
        for r in self.las_json("data-slutbetyg.json")["sammanfattning"]:
            if r["andelExamen"] is not None:
                self.assertTrue(0 <= r["andelExamen"] <= 100, r["ar"])
        for r in self.las_json("data-amnesbetyg.json")["sammanfattning"]:
            self.assertTrue(0 <= r["andelAE"] <= 100, r)
            self.assertTrue(0 <= r["betygspoang"] <= 20, r)
        for r in self.las_json("data-nian-gymnasiet.json")["pendling"]:
            for del_ in ("gymnasiet", "grundskolan"):
                andel = (r.get(del_) or {}).get("andelUt")
                if andel is not None:
                    self.assertTrue(0 <= andel <= 100, (r.get("ar"), del_))

    def test_slutbetygens_sammanfattning_ar_kronologisk_med_data(self):
        """Bygget ska hoppa över år utan data, så att sista posten alltid
        är den senaste observationen med data."""
        rader = self.las_json("data-slutbetyg.json")["sammanfattning"]
        ar = [r["ar"] for r in rader]
        self.assertEqual(ar, sorted(ar))
        for r in rader:
            self.assertIsNotNone(r["antal"], r["ar"])


def _xlsx(rader_xml: str) -> bytes:
    """Minsta möjliga xlsx-fil med ett blad som heter "Blad", byggd för
    hand så att testet kan styra exakt vilka <c>-element som finns."""
    import io
    import zipfile
    z = io.BytesIO()
    m = "http://schemas.openxmlformats.org/spreadsheetml/2006/main"
    r = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
    with zipfile.ZipFile(z, "w") as f:
        f.writestr("xl/workbook.xml",
                   f'<workbook xmlns="{m}" xmlns:r="{r}">'
                   f'<sheets><sheet name="Blad" sheetId="1" r:id="rId1"/>'
                   f"</sheets></workbook>")
        f.writestr("xl/_rels/workbook.xml.rels",
                   '<Relationships xmlns="http://schemas.openxmlformats.org/'
                   'package/2006/relationships">'
                   '<Relationship Id="rId1" Target="worksheets/sheet1.xml"/>'
                   "</Relationships>")
        f.writestr("xl/worksheets/sheet1.xml",
                   f'<worksheet xmlns="{m}"><sheetData>{rader_xml}'
                   f"</sheetData></worksheet>")
    return z.getvalue()


class TestXlsxLasare(unittest.TestCase):
    """xlsx_lasare.las_blad måste placera cellerna efter referensen r="D5", inte
    efter ordningen mellan <c>-elementen.

    Tomma celler skrivs inte ut i xlsx-filens XML. Valmyndighetens
    2018_K_per_valdistrikt.xlsx utelämnar VALKRETSKOD och VALKRETSNAMN för
    kommuner med en enda valkrets – och Kungsbacka är en sådan. Läses
    cellerna i ordning glider varenda partikolumn två steg åt vänster, och
    resultatet blir tyst fel: siffror på fel parti."""

    def test_tom_cell_mitt_i_raden_forskjuter_inte(self):
        rader = xlsx_lasare.las_blad(_xlsx(
            '<row r="1">'
            '<c r="A1" t="inlineStr"><is><t>kod</t></is></c>'
            '<c r="B1" t="inlineStr"><is><t>valkrets</t></is></c>'
            '<c r="C1" t="inlineStr"><is><t>namn</t></is></c>'
            '<c r="D1" t="inlineStr"><is><t>M</t></is></c></row>'
            # Rad 2 saknar valkrets: inget <c> för B alls.
            '<row r="2">'
            '<c r="A2"><v>101</v></c>'
            '<c r="C2" t="inlineStr"><is><t>Innerstaden</t></is></c>'
            '<c r="D2"><v>316</v></c></row>'), "Blad")
        self.assertEqual(rader[0], ["kod", "valkrets", "namn", "M"])
        self.assertEqual(rader[1], ["101", None, "Innerstaden", "316"])

    def test_alla_rader_fylls_ut_till_samma_bredd(self):
        """Ett kolumnindex ur rubrikraden ska alltid gå att slå upp, också
        på en rad som slutar tidigt."""
        rader = xlsx_lasare.las_blad(_xlsx(
            '<row r="1"><c r="A1"><v>1</v></c><c r="D1"><v>4</v></c></row>'
            '<row r="2"><c r="A2"><v>9</v></c></row>'), "Blad")
        self.assertEqual([len(r) for r in rader], [4, 4])
        self.assertEqual(rader[1], ["9", None, None, None])

    def test_kolumnindex_ur_cellreferens(self):
        self.assertEqual(xlsx_lasare.kolumnindex("A1"), 0)
        self.assertEqual(xlsx_lasare.kolumnindex("D5"), 3)
        self.assertEqual(xlsx_lasare.kolumnindex("Z1"), 25)
        self.assertEqual(xlsx_lasare.kolumnindex("AA1"), 26)
        self.assertEqual(xlsx_lasare.kolumnindex("IV99"), 255)
        self.assertIsNone(xlsx_lasare.kolumnindex(None))
