"""Presentationen går inte längre än beräkningen."""

import json
import unittest
from pathlib import Path

from stod import ROT, sidans_skript


class TestTolkningsregler(unittest.TestCase):
    """Vaktar att presentationen inte går längre än beräkningen bär.

    Fynden kommer ur en granskning som letade efter överdrivna utsagor
    snarare än efter räknefel: koden räknade rätt, men de svenska
    meningarna påstod mer än talen visar.
    """

    def las(self, vag):
        return (ROT / vag).read_text(encoding="utf-8")

    def test_forbattring_jamfors_inte_mot_rekordfelet(self):
        """Att ställa senaste årgången mot den sämsta någonsin är inget
        test av förbättring över tid – nästan vilket värde som helst slår
        ett rekordfel."""
        js = sidans_skript("prognos")
        self.assertNotIn("Felet har alltså minskat", js)
        self.assertNotIn("Felet har alltså inte minskat", js)

    def test_ingen_mekanismforklaring_av_teckenbyte(self):
        """Ett teckenbyte mellan årgångar visar inte att modellen missar
        vändpunkter."""
        self.assertNotIn("missar vändpunkter", sidans_skript("prognos"))

    def test_skevheten_utges_inte_for_statistiskt_faststalld(self):
        js = sidans_skript("prognos")
        self.assertNotIn("kallas systematiskt", js)
        self.assertNotIn("det går att räkna bort", js)

    def test_kohortframskrivningen_pastas_inte_antagandefri(self):
        """Att bära kohorten rakt fram förutsätter noll nettoflyttning
        och ingen dödlighet – det är ett antagande, inte frånvaron av ett."""
        texter = {"kohort": sidans_skript("kohort")}
        for vag in ("docs/gymnasiealdern.html",
                    "docs/varberg-gymnasiealdern.html", "README.md"):
            texter[vag] = self.las(vag)
        for vag, text in texter.items():
            text = text.lower()
            for forbjudet in ("inga antaganden", "antar ingenting alls",
                              "inte antar något alls", "fri från antaganden"):
                if forbjudet == "fri från antaganden" and "inte" in text:
                    continue        # "är inte längre fri från antaganden" är korrekt
                self.assertNotIn(forbjudet, text, f"{vag}: {forbjudet!r}")

    def test_framskrivningen_kallas_inte_undre_grans(self):
        """Historisk underskattning skapar ingen undre gräns för framtiden."""
        self.assertNotIn("undre gräns</em>", sidans_skript("kohort"))

    def test_slutbetygen_utges_inte_for_hela_kullen(self):
        """Sammanfattningen bygger på summeringsraden Nationella program."""
        for vag in ("docs/slutbetyg.html", "docs/slutbetyg.js"):
            self.assertNotIn("hela avgångskullen", self.las(vag).lower(), vag)

    def test_inga_lasanvisningar_eller_omdomen(self):
        """Sidorna beskriver datat; de talar inte om hur det ska läsas."""
        import glob
        for vag in sorted(glob.glob(str(ROT / "docs" / "*.js")) +
                          glob.glob(str(ROT / "docs" / "*.html"))):
            if vag.endswith("chart.umd.js"):
                continue
            text = open(vag, encoding="utf-8").read()
            for forbjudet in ("Läs med försiktighet", "ska inte övertolkas",
                              "tyder på", "talar för att"):
                self.assertNotIn(forbjudet, text,
                                 f"{Path(vag).name}: {forbjudet!r}")

    def test_inga_egna_analysmodeller_kvar(self):
        """Sidan visar källdata; de enda beräkningar som inte kommer ur en
        källa är kohortframskrivningen och KPI-omräkningen till fasta
        priser. Korrelationer, kompenserad framskrivning och
        modellvarianter är borttagna."""
        for namn in ("data-nian-gymnasiet.json",):
            d = json.loads((ROT / "docs" / namn).read_text(encoding="utf-8"))
            self.assertNotIn("samband", d, namn)
        kohort = json.loads(
            (ROT / "docs" / "data-16-19.json").read_text(encoding="utf-8"))["kohort"]
        for falt in ("kompenserad", "kvoter", "varianter"):
            self.assertNotIn(falt, kohort, falt)
        self.assertIn("framskrivning", kohort)

    def test_gapet_pastas_inte_ha_vidgats(self):
        """Gruppsnitten är sammansättningskänsliga: utbudet ändras."""
        for sida in ("merit", "slutbetyg"):
            self.assertNotIn("Gapet har alltså", sidans_skript(sida), sida)

    def test_programsiffran_kallas_inte_elevernas_medelmeritvarde(self):
        """Programmets tal är ett ovägt snitt av inriktningarnas medelvärden.

        GR redovisar inte antal antagna, så talet kan inte vägas efter hur
        många eleverna var. Barn- och fritidsprogrammet på Elof Lindälv
        2026 visar varför etiketten spelar roll: (141,25 + 206,25) / 2 =
        173,75, ett tal som ingen elevgrupp behöver ha haft.
        """
        d = json.loads((ROT / "docs" / "data-meritvarden.json")
                       .read_text(encoding="utf-8"))
        traff = [p for p in d["program"]
                 if p["namn"].startswith("Barn- och fritid")
                 and "2026" in p["varden"]
                 and p["varden"]["2026"]["skola"].startswith("Elof")]
        self.assertEqual(len(traff), 1)
        v = traff[0]["varden"]["2026"]
        delar = [u["varden"]["2026"]["medel"] for u in d["utbildningar"]
                 if u["program"] == traff[0]["namn"]
                 and u["skola"].startswith("Elof")
                 and u["varden"].get("2026")
                 and u["varden"]["2026"]["medel"] is not None]
        self.assertEqual(sorted(delar), [141.25, 206.25])
        self.assertEqual(v["antal"], len(delar))
        self.assertAlmostEqual(v["medel"], sum(delar) / len(delar), places=2)

    def test_ingen_sida_kallar_programtalet_elevernas_genomsnitt(self):
        for vag, text in (("merit", sidans_skript("merit")),
                          ("docs/meritvarden.html", self.las("docs/meritvarden.html")),
                          ("kull", sidans_skript("kull")),
                          ("docs/antagning-till-examen.html",
                           self.las("docs/antagning-till-examen.html"))):
            for forbjudet in ("medelmeritvärdet för de antagna eleverna",
                              "Medelmeritvärdet för de antagna eleverna"):
                self.assertNotIn(forbjudet, text, vag)

    def test_programnivan_beskrivs_som_ovagd(self):
        """Där programsiffran visas ska ovägningen stå i klartext."""
        for vag in ("docs/meritvarden.html", "docs/antagning-till-examen.html",
                    "docs/metod.html"):
            self.assertIn("ovägt", self.las(vag).lower(), vag)
        self.assertIn("Ovägt genomsnitt av inriktningarnas medelmeritvärden",
                      sidans_skript("merit"))

    def test_antagningspoangen_kallas_inte_alltid_en_intagningsgrans(self):
        """Från 2025 skrivs poängen ut även när alla behöriga kom in.

        Då är den sist antagnas meritvärde ingen gräns som krävdes: någon
        med lägre värde kunde ha kommit in om personen sökt.
        """
        text = self.las("docs/meritvarden.html")
        self.assertNotIn("alltså den gräns som gällde för att komma in", text)
        self.assertIn("faktisk konkurrensgräns när det fanns fler", text)

        d = json.loads((ROT / "docs" / "data-meritvarden.json")
                       .read_text(encoding="utf-8"))
        # Efter definitionsbytet finns poäng även för utbildningar med
        # lediga platser kvar – annars vore texten ovan onödig.
        utan_konkurrens = [v for u in d["utbildningar"]
                           for a, v in u["varden"].items()
                           if int(a) >= 2025 and v.get("utanPlatser") is False
                           and v.get("poang") is not None]
        self.assertTrue(utan_konkurrens)

    def test_skillnaden_utges_inte_for_outnyttjade_platser(self):
        """Platserna beslutas hösten innan, eleverna räknas den 15 oktober.

        Emellan ligger ansökan, antagning, omval och avhopp, och nämnden
        får ändra antalet platser till våren. Differensen mäter avståndet
        mellan beslut och utfall – kallas den tomma platser påstår sidan
        något den inte kan veta.
        """
        for vag in ("docs/platser.html", "docs/metod.html"):
            self.assertIn("inte outnyttjade platser", self.las(vag).lower(), vag)

    def test_fasta_priser_utges_inte_for_volymjusterade(self):
        """KPI mäter hushållens priser, inte kommunens kostnader.

        Lönerna är den största posten i en skola och följer inte KPI. En
        kostnad som ligger stilla i fasta priser har följt
        konsumentpriserna – den säger inte att kommunen köpt lika mycket
        skola. Står inte den skillnaden utskriven läses "fasta priser"
        som "volymjusterat", och sidan påstår mer än talen bär.
        """
        for vag in ("docs/kostnad-per-elev.html", "docs/metod.html"):
            self.assertIn("kpi mäter hushållens priser, inte kommunens",
                          self.las(vag).lower(), vag)

    def test_kostnaden_per_elev_beskrivs_som_kvot(self):
        """Kvoten rör sig också när elevantalet gör det, och sidan delar
        inte upp rörelsen på de två orsakerna."""
        for vag in ("docs/kostnad-per-elev.html", "docs/metod.html"):
            self.assertIn("kostnad per elev är en kvot",
                          self.las(vag).lower(), vag)

    def test_avvikelsen_utges_inte_for_ren_politisk_vilja(self):
        """Avvikelsen fångar också effektivitet, kostnadsstruktur som
        modellen inte träffar och redovisningspraxis. Kallas den ett mått
        på ambition påstår sidan mer än talet bär."""
        text = self.las("docs/resurser-till-skolan.html").lower()
        self.assertIn("mäter inte bara politisk vilja", text)
        self.assertIn("referenskostnaden är inte en norm", text)

    def test_modellbrotten_markeras_men_raknas_inte_bort(self):
        """Att märka ut ett brott och att justera för det är olika saker."""
        self.assertIn("markerade, inte borträknade",
                      self.las("docs/resurser-till-skolan.html"))

    def test_resurssidan_jamfor_inte_bara_andpunkter(self):
        """Två linjer som råkar mötas på slutet kan ha gått isär hela
        vägen. Sidan räknar därför fram det största avståndet också."""
        js = sidans_skript("resurser")
        self.assertNotIn("följts åt tämligen nära", js)
        self.assertIn("Vägen dit var inte rak", js)

    def test_prognoserna_avgor_ingenting(self):
        """Sidan visar prognoser och utfall, inte vad de styr.

        Elever pendlar över kommungränsen i båda riktningarna, vilket
        sidan om nian till gymnasiet mäter – antalet 16–19-åringar avgör
        alltså inte antalet gymnasieplatser.
        """
        for vag, text in (("docs/index.html", self.las("docs/index.html")),
                          ("index-*.js", sidans_skript("index")),
                          ("docs/gymnasiealdern.html", self.las("docs/gymnasiealdern.html"))):
            for forbjudet in ("avgör behovet", "avgör hur många gymnasieplatser",
                              "Prognoserna styr"):
                self.assertNotIn(forbjudet, text, vag)

    def test_systematiska_fel_pastas_inte_kunna_raknas_bort(self):
        """Ett riktat historiskt fel går inte utan vidare att räkna bort."""
        for vag, text in (("befolkningsprognos.html",
                           self.las("docs/befolkningsprognos.html")),
                          ("gymnasiealdern.html", self.las("docs/gymnasiealdern.html")),
                          ("prognos", sidans_skript("prognos"))):
            self.assertNotIn("räknas bort i modellen", text, vag)
            self.assertNotIn("kan mätas och räknas bort", text, vag)
