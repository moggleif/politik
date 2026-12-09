"""De färdigbyggda docs/data*.json är exakt vad byggskripten ger av data/."""

import json
import unittest

from stod import ROT, ladda

build_data = ladda("build_data")
build_kull = ladda("build_kull")
build_befolkning = ladda("build_befolkning")
build_amnesbetyg = ladda("build_amnesbetyg")
build_nian_gymnasiet = ladda("build_nian_gymnasiet")
build_meritvarden = ladda("build_meritvarden")
build_platser = ladda("build_platser")
build_slutbetyg = ladda("build_slutbetyg")
build_fortidsroster = ladda("build_fortidsroster")
build_kostnader = ladda("build_kostnader")
build_resurser = ladda("build_resurser")
build_fullmaktige = ladda("build_fullmaktige")
build_rodalinjer = ladda("build_rodalinjer")
build_feriejobb = ladda("build_feriejobb")
build_valresultat = ladda("build_valresultat")
Valindata = build_valresultat.Valindata
valen = ladda("valen")
val = ladda("val")


class TestGenereradeFiler(unittest.TestCase):
    """Datafilerna i docs/ ska vara exakt vad byggskripten ger av data/.

    Det är repots reproducerbarhetslöfte: inga siffror i utdatan får vara
    ändrade för hand.
    """

    def las(self, namn):
        return json.loads((ROT / "docs" / namn).read_text(encoding="utf-8"))

    def test_data_json_ar_reproducerbar(self):
        scb = json.loads(
            (ROT / "data" / "scb" / "folkmangd_kungsbacka.json")
            .read_text(encoding="utf-8"))
        rapporter = [
            json.loads(f.read_text(encoding="utf-8"))
            for f in sorted((ROT / "data" / "prognoser").glob("prognos_*.json"))
        ]
        utfall = {int(a): v for a, v in scb["folkmangd"].items()}
        ombyggd = build_data.bygg(scb, rapporter, utfall,
                                  build_data.Serie("Hela befolkningen"))
        self.assertEqual(ombyggd, self.las("data.json"))

    def test_data_16_19_ar_reproducerbar(self):
        """Kohortfilen – den mest komplexa utdatan – ska också gå att bygga om."""
        scb = json.loads(
            (ROT / "data" / "scb" / "folkmangd_kungsbacka.json")
            .read_text(encoding="utf-8"))
        rapporter = [
            json.loads(f.read_text(encoding="utf-8"))
            for f in sorted((ROT / "data" / "prognoser").glob("prognos_*.json"))
        ]
        utfall = {int(a): v
                  for a, v in scb["aldersgrupper"]["16-19"].items()}
        ombyggd = build_data.bygg(scb, rapporter, utfall,
                                  build_data.Serie("16–19 år", "16-19", (16, 19)))
        self.assertEqual(ombyggd, self.las("data-16-19.json"))

    def test_data_varberg_ar_reproducerbar(self):
        """Varbergs två prognosfiler byggs av samma kod ur data/prognoser/varberg/
        – med gymnasieåldern 16–18 år, som Varbergs rapporter delar in den."""
        scb = json.loads(
            (ROT / "data" / "scb" / "folkmangd_varberg.json")
            .read_text(encoding="utf-8"))
        rapporter = [
            json.loads(f.read_text(encoding="utf-8"))
            for f in sorted((ROT / "data" / "prognoser" / "varberg").glob("prognos_*.json"))
        ]
        utfall = {int(a): v for a, v in scb["folkmangd"].items()}
        self.assertEqual(
            build_data.bygg(scb, rapporter, utfall, build_data.Serie("Hela befolkningen")),
            self.las("data-varberg.json"))
        utfall = {int(a): v for a, v in scb["aldersgrupper"]["16-18"].items()}
        self.assertEqual(
            build_data.bygg(scb, rapporter, utfall,
                            build_data.Serie("16–18 år", "16-18", (16, 18))),
            self.las("data-varberg-16-18.json"))

    def test_data_varberg_befolkning_ar_reproducerbar(self):
        scb = json.loads(
            (ROT / "data" / "scb" / "folkmangd_varberg.json")
            .read_text(encoding="utf-8"))
        ombyggd = json.loads(json.dumps(build_befolkning.bygg(scb)))
        self.assertEqual(ombyggd, self.las("data-varberg-befolkning.json"))

    def test_data_meritvarden_ar_reproducerbar(self):
        argangar = [
            json.loads(f.read_text(encoding="utf-8"))
            for f in sorted((ROT / "data" / "antagning").glob("antagning_*.json"))
        ]
        ombyggd, okanda = build_meritvarden.bygg(argangar)
        self.assertEqual(okanda, set())
        self.assertEqual(ombyggd, self.las("data-meritvarden.json"))

    def test_data_platser_ar_reproducerbar(self):
        argangar = build_platser.las_argangar()
        ombyggd, okanda = build_platser.bygg(argangar,
                                             build_platser.las_elevargangar())
        self.assertEqual(okanda, set())
        self.assertEqual(ombyggd, self.las("data-platser.json"))

    def test_data_slutbetyg_ar_reproducerbar(self):
        argangar = [
            json.loads(f.read_text(encoding="utf-8"))
            for f in sorted((ROT / "data" / "slutbetyg").glob("slutbetyg_*.json"))
        ]
        ombyggd, okanda_skolor, okanda_program, _ = build_slutbetyg.bygg(argangar)
        self.assertEqual(okanda_skolor, set())
        self.assertEqual(okanda_program, set())
        self.assertEqual(ombyggd, self.las("data-slutbetyg.json"))

    def test_data_kull_ar_reproducerbar(self):
        ombyggd = build_kull.bygg(self.las("data-meritvarden.json"),
                                  self.las("data-slutbetyg.json"))
        self.assertEqual(ombyggd, self.las("data-kull.json"))

    def test_data_befolkning_ar_reproducerbar(self):
        scb = json.loads(
            (ROT / "data" / "scb" / "folkmangd_kungsbacka.json")
            .read_text(encoding="utf-8"))
        # Åren är heltalsnycklar i bygget men strängar i JSON-filen
        ombyggd = json.loads(json.dumps(build_befolkning.bygg(scb)))
        self.assertEqual(ombyggd, self.las("data-befolkning.json"))

    def test_data_nian_gymnasiet_ar_reproducerbar(self):
        def las_mapp(mapp, prefix):
            return [json.loads(f.read_text(encoding="utf-8"))
                    for f in sorted((ROT / "data" / mapp).glob(f"{prefix}_*.json"))]
        ombyggd = build_nian_gymnasiet.bygg(
            las_mapp("arskurs9", "arskurs9"),
            las_mapp("genomstromning", "genomstromning"),
            las_mapp("avgangskommun", "avgangskommun"),
            las_mapp("pendling", "pendling"))
        self.assertEqual(ombyggd, self.las("data-nian-gymnasiet.json"))

    def test_data_amnesbetyg_ar_reproducerbar(self):
        arsfiler = [
            json.loads(f.read_text(encoding="utf-8"))
            for f in sorted((ROT / "data" / "amnesbetyg").glob("amnesbetyg_*.json"))
        ]
        ombyggd = json.loads(json.dumps(build_amnesbetyg.bygg(arsfiler)))
        self.assertEqual(ombyggd, self.las("data-amnesbetyg.json"))

    def test_data_kostnader_ar_reproducerbar(self):
        kolada = json.loads(
            (ROT / "data" / "kolada" / "kostnader_grundskola.json")
            .read_text(encoding="utf-8"))
        kpi = json.loads((ROT / "data" / "scb" / "kpi.json")
                         .read_text(encoding="utf-8"))
        # Åren är heltalsnycklar i bygget men strängar i JSON-filen
        ombyggd = json.loads(json.dumps(build_kostnader.bygg(kolada, kpi)))
        self.assertEqual(ombyggd, self.las("data-kostnader.json"))

    def test_data_fullmaktige_ar_reproducerbar(self):
        ombyggd = json.loads(json.dumps(
            build_fullmaktige.bygg(*build_fullmaktige.las_indata())))
        self.assertEqual(ombyggd, self.las("data-fullmaktige.json"))

    def test_data_rodalinjer_ar_reproducerbar(self):
        ombyggd = json.loads(json.dumps(
            build_rodalinjer.bygg(build_rodalinjer.las_indata())))
        self.assertEqual(ombyggd, self.las("data-rodalinjer.json"))

    def test_data_feriejobb_ar_reproducerbar(self):
        ombyggd = json.loads(json.dumps(
            build_feriejobb.bygg_fil(build_feriejobb.las_indata(),
                                     build_feriejobb.las_kolada())))
        self.assertEqual(ombyggd, self.las("data-feriejobb.json"))

    def test_data_resurser_ar_reproducerbar(self):
        kolada = json.loads(
            (ROT / "data" / "kolada" / "resurser_grundskola.json")
            .read_text(encoding="utf-8"))
        scb = json.loads(
            (ROT / "data" / "scb" / "folkmangd_kungsbacka.json")
            .read_text(encoding="utf-8"))
        bnp = json.loads((ROT / "data" / "scb" / "bnp.json")
                         .read_text(encoding="utf-8"))
        ombyggd = json.loads(json.dumps(build_resurser.bygg(kolada, scb, bnp)))
        self.assertEqual(ombyggd, self.las("data-resurser.json"))

    def test_valresultatet_ar_reproducerbart(self):
        """Alla tre valen: varje datafil ska vara vad bygget ger."""
        jamforbarhet = json.loads(
            (ROT / "data" / "valdistrikt" / "jamforbarhet.json")
            .read_text(encoding="utf-8"))
        harkomst = json.loads(
            (ROT / "data" / "valdistrikt" / "harkomst.json")
            .read_text(encoding="utf-8"))
        # Tröskeln gäller de tre valen tillsammans, så alla tre läses in
        # även när en enskild fil kontrolleras.
        kallor_per_val = {v: build_valresultat.las_kallor(v)
                          for v in valen.VALEN}
        stora = build_valresultat.stora_over_valen(kallor_per_val)
        for valnyckel, val in valen.VALEN.items():
            with self.subTest(val=valnyckel):
                self.assertTrue(kallor_per_val[valnyckel],
                                f"inga källfiler för {valnyckel}")
                indata = Valindata(kallor_per_val[valnyckel], jamforbarhet,
                                   harkomst=harkomst, valnyckel=valnyckel,
                                   stora=stora)
                ombyggd = json.loads(json.dumps(build_valresultat.bygg(indata)))
                self.assertEqual(ombyggd,
                                 self.las(f"data-{val['mapp']}.json"))

    def test_data_fortidsroster_ar_reproducerbar(self):
        """Alla områdesfiler, och inga andra, ska vara vad bygget ger."""
        filer, index = build_fortidsroster.bygg(*build_fortidsroster.las_indata())
        mapp = ROT / "docs" / "data-fortidsroster"
        vantade = {f"{kod}.json" for kod in filer} | {"index.json"}
        self.assertEqual({f.name for f in mapp.glob("*.json")}, vantade)
        self.assertEqual(json.loads(json.dumps(index)),
                         json.loads((mapp / "index.json").read_text(encoding="utf-8")))
        for kod, inneh in filer.items():
            self.assertEqual(json.loads(json.dumps(inneh)),
                             json.loads((mapp / f"{kod}.json").read_text(encoding="utf-8")),
                             kod)
