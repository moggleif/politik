"""Elevenkäterna: stickprov ur de riktiga filerna."""

import json
import unittest

from stod import ROT, ladda

program_modul = ladda("program")
gemensam = ladda("enkat_gemensam")
build_enkater = ladda("build_enkater")


# Handavlästa stickprov: (enhet, grupp, serie, år, index 0–10). Skolenkäten
# är avläst direkt i Skolinspektionens Excelfiler, GR i rapporternas tabell
# "Frågeområde per enhet" (tal på 0–100 delade med 10; 2023 redan på 0–10).
# Bara skolor med en enda enhet det året: en sammanslagen skola är en
# beräkning, inte en avläsning.
STICKPROV_SI = [
    ("kollaskolan", "elever-ak5", "Trygghet", 2021, 7.6),
    ("kollaskolan", "elever-ak5", "Trygghet", 2023, 8.2),
    ("kollaskolan", "elever-ak5", "Trygghet", 2025, 8.1),
    ("kullaviksskolan", "elever-ak9", "Trygghet", 2019, 7.9),
    ("kullaviksskolan", "elever-ak9", "Trygghet", 2021, 7.6),
    ("gottskar", "elever-ak8", "Studiero", 2023, 5.4),
    ("gottskar", "elever-ak8", "Studiero", 2025, 7.1),
    ("gottskar", "vh-grundskola", "Trygghet", 2025, 8.3),
]


STICKPROV_GR = [
    ("kungsbacka", "elever-ak5", "Trygghet", 2024, 8.5),
    ("gr", "elever-ak5", "Trygghet", 2024, 8.5),
    ("kungsbacka", "elever-ak8", "Trygghet", 2026, 8.2),
    ("kungsbacka", "elever-gy2", "Trygghet", 2023, 8.8),
    ("kungsbacka", "elever-ak2", "Anpassning efter elevens behov", 2022, 8.8),
]



def alla_serier(ut: dict):
    """(enhet, grupp, serie) för varje serie i bygget."""
    for enhet, grupper in ut["serier"].items():
        for grupp, lista in grupper.items():
            yield from ((enhet, grupp, s) for s in lista)


def par_i_segmenten(punkter: list):
    """Åren två och två i ordning, inom varje segment."""
    per_seg = {}
    for ar, _v, _n, seg in punkter:
        per_seg.setdefault(seg, []).append(ar)
    for ar_lista in per_seg.values():
        yield from zip(ar_lista, ar_lista[1:])


def punktens_varde(ut: dict, kalla: str, prov: tuple):
    """Värdet för (enhet, grupp, serie, år) i källans serie, eller "saknas"."""
    enhet, grupp, serie, ar = prov
    return next((p[1] for s in ut["serier"][enhet][grupp]
                 if s["kalla"] == kalla and s["serie"] == serie
                 for p in s["punkter"] if p[0] == ar), "saknas")

class TestEnkaterRiktigaFiler(unittest.TestCase):
    """De färdiga filerna ska vara vad skripten ger av data/enkater/."""

    @classmethod
    def setUpClass(cls):
        cls.rader = build_enkater.las_rader()
        with open(ROT / "data" / "enkater" / "KALLFILER.csv", encoding="utf-8",
                  newline="") as f:
            import csv as _csv
            cls.kallfiler = {r["fil"]: r for r in _csv.DictReader(f)}
        cls.ut = json.loads((ROT / "docs" / "data-enkater.json").read_text(encoding="utf-8"))

    def test_data_enkater_ar_reproducerbar(self):
        ombyggd = json.loads(json.dumps(build_enkater.bygg(self.rader, self.kallfiler)))
        self.assertEqual(ombyggd, self.ut)

    def test_csv_for_nedladdning_ar_den_rensade_filen(self):
        self.assertEqual((ROT / "docs" / "enkater.csv").read_bytes(),
                         (ROT / "data" / "enkater" / "clean" / "enkater.csv").read_bytes())

    def test_fixturen_ar_datafilen(self):
        self.assertEqual(
            (ROT / "tests" / "fixtures" / "data" / "data-enkater.json").read_bytes(),
            (ROT / "docs" / "data-enkater.json").read_bytes())

    def test_kolumnerna_ar_de_utlovade(self):
        self.assertEqual(list(self.rader[0].keys()), gemensam.KOLUMNER)

    def test_varje_enhetskod_har_en_skola_och_varje_skola_ett_namn(self):
        skolor = program_modul.enkatskolor()
        for r in self.rader:
            if r["nivå"] == "skola":
                self.assertTrue(r["skola_id"], r)
                self.assertIn(r["skola_id"], skolor)
                self.assertEqual(program_modul.skola_av_enhet(r["skolenhetskod"]), r["skola_id"])

    def test_en_enhet_hor_till_en_skola(self):
        sett = {}
        for id_, _, koder in program_modul.ENKATSKOLOR:
            for k in koder:
                self.assertNotIn(k, sett, f"{k} i både {sett.get(k)} och {id_}")
                sett[k] = id_

    def test_alla_enheter_i_registret_har_en_skola(self):
        register = gemensam.las_register()
        saknas = [k for k, r in register.items()
                  if set(r["typer"] or []) & {"GR", "GY", "FKLASS", "GRAN", "GYAN"}
                  and k not in {k for _, _, ks in program_modul.ENKATSKOLOR for k in ks}]
        self.assertEqual(saknas, [])

    def test_inga_omatchade_skolor(self):
        with open(ROT / "data" / "enkater" / "clean" / "omatchade.csv", encoding="utf-8") as f:
            self.assertEqual(len(f.read().strip().splitlines()), 1)     # bara rubriken

    def test_mappningen_ar_fardig_och_tacker_alla_omraden(self):
        kart = gemensam.las_mappning()
        for r in self.rader:
            self.assertNotEqual(r["frågeområde_harmoniserat"], "?")
            harm, serie = gemensam.harmonisera(
                {"källa": r["källa"], "respondentgrupp": r["respondentgrupp"],
                 "frågeområde_original": r["frågeområde_original"], "år": int(r["år"])}, kart)
            self.assertEqual((harm, serie), (r["frågeområde_harmoniserat"], r["serie"]))

    def test_alla_index_ligger_mellan_0_och_10_och_gr_ar_omrakning_av_originalet(self):
        for r in self.rader:
            if r["index_0_10"] == "":
                continue
            v = float(r["index_0_10"])
            self.assertTrue(0 <= v <= 10, r)
            if r["skala_original"] == "0-100":
                self.assertAlmostEqual(v, float(r["index_original"]) / 10, 3)
                self.assertIn("skalbyte", r["kommentar"])
            else:
                self.assertEqual(r["index_0_10"], r["index_original"])

    def test_gr_skalan_per_ar(self):
        skala = {(r["år"], r["skala_original"]) for r in self.rader if r["källa"] == "GR-enkäten"}
        self.assertEqual(skala, {("2022", "0-100"), ("2023", "0-10"), ("2024", "0-100"),
                                 ("2025", "0-100"), ("2026", "0-100")})

    def test_ingen_serie_binder_ihop_olika_skalor_eller_frageuppsattningar(self):
        for enhet, grupp, s in alla_serier(self.ut):
            for a, b in par_i_segmenten(s["punkter"]):
                self.assertLessEqual(b - a, 2, (enhet, grupp, s["serie"]))
            for _ar, orsak in s.get("brott", []):
                self.assertIn(orsak, ("skala", "fragor", "glapp"))

    def test_gr_2023_ar_eget_segment(self):
        # 2022 (0–100), 2023 (0–10) och 2024– (0–100) får aldrig dela segment
        for s in self.ut["serier"]["kungsbacka"]["elever-ak2"]:
            if s["kalla"] != "GR":
                continue
            seg = {p[0]: p[3] for p in s["punkter"]}
            if 2022 in seg and 2023 in seg:
                self.assertNotEqual(seg[2022], seg[2023])
            if 2023 in seg and 2024 in seg:
                self.assertNotEqual(seg[2023], seg[2024])

    def test_gr_ar_bara_kommun_och_region_aldrig_skola(self):
        for enhet, _grupp, s in alla_serier(self.ut):
            if s["kalla"] == "GR":
                self.assertIn(enhet, ("kungsbacka", "gr"))

    def test_uteslutna_gr_rader_finns_inte_i_serierna(self):
        for g in ("elever-ak5", "elever-ak8"):
            for s in self.ut["serier"]["kungsbacka"][g]:
                if s["kalla"] == "GR":
                    self.assertNotIn(2025, [p[0] for p in s["punkter"]])
        self.assertEqual(len(self.ut["uteslutna"]), 2)

    def test_vardnadshavare_ar_markta_som_svagare(self):
        for g in self.ut["grupper"]:
            self.assertEqual(g["svagare"], g["respondentgrupp"] == "Vårdnadshavare")

    def test_kallfilerna_har_kontrollsumma_och_adress(self):
        for fil, k in self.kallfiler.items():
            self.assertEqual(len(k["sha256"]), 64, fil)
            self.assertTrue(k["url"].startswith("https://"), fil)
        for k in self.ut["kallor"]:
            self.assertIn(k["fil"], self.kallfiler)

    def test_stickprov_mot_kallfilerna(self):
        """Handavlästa värden ur källdokumenten: minst tre skolor och tre år
        per källa. Värdena är avlästa direkt i Excelfilerna respektive PDF:erna
        och inte hämtade ur bygget."""
        def varde(kalla, prov):
            return punktens_varde(self.ut, kalla, prov)
        # Skolenkäten, ur Excel
        for *prov, facit in STICKPROV_SI:
            self.assertEqual(varde("SI", prov), facit, (prov[0], prov[3]))
        # GR, ur PDF:en "Frågeområde per enhet"
        for *prov, facit in STICKPROV_GR:
            self.assertEqual(varde("GR", prov), facit, (prov[0], prov[3]))
