"""Elevenkäterna: bygget av serierna."""

import unittest

from stod import ladda

build_enkater = ladda("build_enkater")
enkater_serier = ladda("enkater_serier")


class TestEnkaterBygge(unittest.TestCase):
    """build_enkater: skolor blir serier, serier delas där de inte är samma mått."""

    def test_enheter_vags_med_antal_svar(self):
        # (8·30 + 6·10) / 40 = 7,5 – ett ovägt medel vore 7,0
        self.assertEqual(enkater_serier.slut_ihop([(8.0, 30), (6.0, 10)]), (7.5, 40))

    def test_medelvardet_avrundas_exakt_uppat_pa_halvor(self):
        # (7,70 + 7,75) / 2 = 7,725 exakt -> 7,73; med flyttal gav det 7,72 eller
        # 7,73 beroende på maskin, och CI blev röd mot en lokalt byggd fil.
        self.assertEqual(enkater_serier.slut_ihop([(7.7, 1), (7.75, 1)]), (7.73, 2))

    def test_dolt_varde_gor_skolans_varde_dolt(self):
        self.assertEqual(enkater_serier.slut_ihop([(8.0, 30), (None, 10)]), (None, 40))

    def test_enhet_utan_svar_ar_inte_dolt(self):
        self.assertEqual(enkater_serier.slut_ihop([(8.0, 30), (None, 0)]), (8.0, 30))
        self.assertEqual(enkater_serier.slut_ihop([(None, 0)]), (None, 0))

    @staticmethod
    def pkt(ar, v, sats="a", skala="0-10"):
        return {"ar": ar, "v": v, "n": 10, "sats": sats, "skala": skala}

    def test_segment_delas_vid_skala_fragor_glapp_och_dolt(self):
        d = enkater_serier.dela_i_segment
        # vartannat år är normalt: ett segment
        ut, brott = d([self.pkt(2019, 8), self.pkt(2021, 8), self.pkt(2023, 8)])
        self.assertEqual([p[3] for p in ut], [0, 0, 0])
        self.assertEqual(brott, [])
        # nya frågor
        ut, brott = d([self.pkt(2021, 8), self.pkt(2023, 8, "b")])
        self.assertEqual([p[3] for p in ut], [0, 1])
        self.assertEqual(brott, [[2023, "fragor"]])
        # skalbyte går före frågebyte som orsak
        ut, brott = d([self.pkt(2022, 8, "x", "0-100"), self.pkt(2023, 8, "y", "0-10")])
        self.assertEqual(brott, [[2023, "skala"]])
        # tre år utan mätning är ett glapp
        ut, brott = d([self.pkt(2015, 8), self.pkt(2018, 8)])
        self.assertEqual(brott, [[2018, "glapp"]])
        # ett dolt värde är en lucka: grannarna binds inte ihop över det
        ut, brott = d([self.pkt(2019, 8), self.pkt(2021, None), self.pkt(2023, 8)])
        self.assertEqual([p[3] for p in ut], [0, 1, 2])
        self.assertEqual(brott, [])

    def rad(self, **kw):
        r = {"källa": "Skolenkäten", "år": "2021", "omgång": "2021", "nivå": "skola",
             "skolenhetskod": "47579620", "skola_id": "kollaskolan",
             "skolnamn_vid_tillfället": "Kollaskolan 7-9", "huvudman": "Kungsbacka kommun",
             "respondentgrupp": "Elever", "årskurs": "åk 9",
             "frågeområde_original": "Trygghet", "frågeområde_harmoniserat": "trygghet",
             "serie": "Trygghet", "index_0_10": "8", "index_original": "8",
             "skala_original": "0-10", "antal_svar": "30", "svarsfrekvens": "0.9",
             "frågesats": "s1", "kommentar": "", "källfil": "f.xlsx"}
        r.update(kw)
        return r

    def test_bygg_slar_ihop_enheter_och_bryter_vid_ny_fragesats(self):
        rader = [
            self.rad(),
            self.rad(skolenhetskod="55017747", antal_svar="10", index_0_10="6"),
            self.rad(år="2023", omgång="2023", frågesats="s2"),
            self.rad(nivå="kommun", skolenhetskod="", skola_id="", antal_svar="100",
                     skolnamn_vid_tillfället="Kungsbacka kommun"),
        ]
        d = build_enkater.bygg(rader)
        serie = d["serier"]["kollaskolan"]["elever-ak9"][0]
        self.assertEqual(serie["punkter"], [[2021, 7.5, 40, 0], [2023, 8.0, 30, 1]])
        self.assertEqual(serie["brott"], [[2023, "fragor"]])
        self.assertEqual(d["serier"]["kungsbacka"]["elever-ak9"][0]["punkter"][0][:3],
                         [2021, 8.0, 100])
        self.assertEqual([s["id"] for s in d["skolor"]], ["kollaskolan"])
        self.assertEqual(d["skolor"][0]["huvudman"], "Kommunal")

    def test_bygg_stannar_vid_index_utanfor_skalan(self):
        with self.assertRaises(SystemExit):
            build_enkater.bygg([self.rad(index_0_10="11")])

    def test_bygg_stannar_vid_dubbla_rader(self):
        with self.assertRaises(SystemExit):
            build_enkater.bygg([self.rad(), self.rad()])

    def test_gr_2025_kungsbacka_i_ak5_och_ak8_tas_inte_med(self):
        gr = dict(källa="GR-enkäten", år="2025", omgång="2025", nivå="kommun",
                  skolenhetskod="", skola_id="", årskurs="åk 5", serie="Trygghet",
                  skala_original="0-100", antal_svar="", frågesats="gr-0-100-medelvärde")
        d = build_enkater.bygg([self.rad(**gr)])
        self.assertEqual(d["serier"], {})

    def test_riket_hor_till_kommunens_omgang(self):
        riket = self.rad(nivå="riket", skolenhetskod="", skola_id="", omgång="VT 2019",
                         år="2019")
        kom = self.rad(nivå="kommun", skolenhetskod="", skola_id="", omgång="VT 2019",
                       år="2019")
        andra = self.rad(nivå="riket", skolenhetskod="", skola_id="", omgång="HT 2019",
                         år="2019")
        d = build_enkater.bygg([riket, kom, andra])
        self.assertEqual(len(d["serier"]["riket"]["elever-ak9"][0]["punkter"]), 1)

    def test_kommunraden_stammer_av_mot_enheterna(self):
        rader = [self.rad(), self.rad(skolenhetskod="55017747", antal_svar="10", index_0_10="6"),
                 self.rad(nivå="kommun", skolenhetskod="", skola_id="", antal_svar="40",
                          index_0_10="7.5")]
        build_enkater.bygg(rader)                       # 7,5 stämmer
        rader[2]["index_0_10"] = "9.0"
        with self.assertRaises(SystemExit):
            build_enkater.bygg(rader)
        rader[2]["antal_svar"] = "30"                   # fler svar i enheterna än i kommunen
        with self.assertRaises(SystemExit):
            build_enkater.bygg(rader)

    def test_dolt_varde_i_en_enhet_hoppar_over_avstamningen(self):
        # kommunens tal kan inte räknas om när en enhets värde saknas
        rader = [self.rad(), self.rad(skolenhetskod="55017747", antal_svar="10", index_0_10=""),
                 self.rad(nivå="kommun", skolenhetskod="", skola_id="", antal_svar="40",
                          index_0_10="5.0")]
        build_enkater.bygg(rader)
