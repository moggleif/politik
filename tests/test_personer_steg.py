"""Personfilernas källor, en i taget, och att filerna går att bygga om."""

import json
import unittest

from stod import ROT, ladda

build_personer = ladda("build_personer")
grund = ladda("personer_grund")

PARTI = grund.Parti("Moderaterna", "M")
RUBRIK = "Val av ledamöter till nämnden för Teknik 2023-01-01–2026-12-31"


def kandidatlista(ar, *kandidater):
    return {ar: {"partier": [{"namn": "Moderaterna", "listor": [{
        "listnamn": "Kungsbacka", "listnummer": "1", "kandidater": [
            {"plats": plats, "namn": namn, "samtycke": True, "uppgift": "50 år"}
            for plats, namn in kandidater]}]}]}}


def bygg(**kallor):
    kallor = {"kandidater": {}, "valbeslut": {}, "troman": {"organisationer": []}, **kallor}
    ut = build_personer.bygg(PARTI, grund.Kallor(**kallor))
    return {p["namn"]: p for p in ut["personer"]}, ut


class TestKallorna(unittest.TestCase):

    def test_bara_kandidat(self):
        personer, _ = bygg(kandidater=kandidatlista(2022, (1, "Eva Ek")),
                           valda={2022: {("M", 2)}})
        [k] = personer["Eva Ek"]["kandidaturer"]
        self.assertEqual((k["plats"], k["kalla"], k["vald"]),
                         (1, "Valmyndighetens kandidatlista", False))
        self.assertEqual(personer["Eva Ek"]["uppdrag"], [])

    def test_vald_och_invald_genom_valbeslut(self):
        beslut = {"kf/2022-12-06": {"beslut": [{"paragraf": 7, "rubrik": RUBRIK, "poster": [
            {"roll": "ledamot", "ordning": 1, "namn": "Eva Ek", "parti": "M"},
            {"roll": "ledamot", "ordning": 2, "namn": "Vakant", "parti": "M"}]}]}}
        personer, ut = bygg(kandidater=kandidatlista(2022, (1, "Eva Ek")),
                            valbeslut=beslut, valda={2022: {("M", 1)}})
        self.assertTrue(personer["Eva Ek"]["kandidaturer"][0]["vald"])
        [u] = personer["Eva Ek"]["uppdrag"]
        self.assertEqual((u["kalla"], u["organisation"], u["mandatperiod"]),
                         ("valbeslut", "Nämnden för Teknik", "2023–2026"))
        self.assertEqual(ut["ej_personer"], [{"protokoll": "kf/2022-12-06", "paragraf": 7,
                                              "rad": "Vakant"}])

    def test_invald_via_narvarolista(self):
        narvaro = {"poster": [{"period": "2019–2022", "datum": "2019-01-15", "organ": "Valnämnden",
                               "utlasning": [{"namn": "Eva Ek", "parti": "M", "roll": "ledamot",
                                              "titel": "ordförande"},
                                             {"namn": "Ola Ås", "parti": "S", "roll": "ledamot",
                                              "titel": None}]},
                              {"period": "2023–2026", "datum": None}]}
        personer, _ = bygg(narvaro=narvaro)
        self.assertEqual(list(personer), ["Eva Ek"])
        [u] = personer["Eva Ek"]["uppdrag"]
        self.assertEqual((u["kalla"], u["roll"], u["val"], u["paragraf"]),
                         ("närvarolista", "ordförande", 2018, None))

    def test_gallrat_namn_kommer_ur_matchningen(self):
        kandidater = kandidatlista(2014, (1, None), (2, "Eva Ek"))
        bekraftade = [{"parti": "M", "val": 2014, "plats": 1, "namn": "Pia Pe",
                       "sakerhet": "hög"},
                      {"parti": "M", "val": 2014, "plats": 9, "namn": "Nils Ny",
                       "sakerhet": "hög", "status": "bestämd"},
                      {"parti": "S", "val": 2014, "plats": 1, "namn": "Ola Ås",
                       "sakerhet": "hög"}]
        personer, ut = bygg(kandidater=kandidater, bekraftade=bekraftade)
        self.assertEqual(sorted(personer), ["Eva Ek", "Nils Ny", "Pia Pe"])
        pia = personer["Pia Pe"]["kandidaturer"][0]
        self.assertEqual(pia["kalla"], "matchning, bekräftad av uppdragsgivaren")
        self.assertNotIn("plats_saknas_pa_hamtad_lista", pia)
        nils = personer["Nils Ny"]["kandidaturer"][0]
        self.assertTrue(nils["plats_saknas_pa_hamtad_lista"])
        self.assertEqual(nils["kalla"], "bestämd")
        per = {p["val"]: p for p in ut["perioder"]}
        self.assertEqual(per[2014]["kandidatlista"], "finns utan namn")

    def test_samma_namn_tva_ganger_pa_listan_ar_tvetydigt(self):
        _, ut = bygg(kandidater=kandidatlista(2022, (1, "Eva Ek"), (5, "Eva Ek")))
        self.assertEqual(ut["tvetydiga_namn"],
                         [{"namn": "Eva Ek", "var": "kandidatlista 2022 (plats 1 och 5)"}])


class TestOmbyggnad(unittest.TestCase):
    """Personfilerna ska vara vad skriptet ger av data/, bortsett från dagen
    de byggdes."""

    def test_personfilerna_ar_reproducerbara(self):
        kallor = build_personer.las_kallor()
        utdata = {kort: build_personer.bygg(grund.Parti(namn, kort, alias), kallor)
                  for namn, (kort, alias) in build_personer.PARTIER.items()}
        kopplingar = json.loads((ROT / "data" / "kopplingar.json").read_text(encoding="utf-8"))
        ladda("personer_kopplingar").tillampa_kopplingar(utdata, kopplingar)
        for namn, (kort, _) in build_personer.PARTIER.items():
            with self.subTest(parti=kort):
                fil = ROT / "data" / "personer" / f"{grund.filnamn(namn)}.json"
                sparad = json.loads(fil.read_text(encoding="utf-8"))
                ut = json.loads(json.dumps(utdata[kort]))
                ut.pop("byggd")
                sparad.pop("byggd")
                self.assertEqual(ut, sparad)

if __name__ == "__main__":
    unittest.main()
