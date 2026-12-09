"""enkater_kontroll.kontrollera_kommunraden: enheternas viktade index och svar
mot kommunens rad i Skolenkäten."""

import unittest

from stod import ladda

enkater = ladda("enkater_kontroll")


def rad(niva, index, svar, **falt):
    return dict({"källa": "Skolenkäten", "nivå": niva, "huvudman": "Kungsbacka kommun",
                 "respondentgrupp": "Elever", "årskurs": "åk 5", "år": "2024",
                 "serie": "trygghet", "omgång": "vt", "index_0_10": index,
                 "antal_svar": svar}, **falt)


def skolor(*varden):
    return [rad("skola", i, s) for i, s in varden]


class TestKommunraden(unittest.TestCase):
    def kontrollera(self, *rader):
        enkater.kontrollera_kommunraden(list(rader))

    def test_viktat_index_som_stammer_slapps_igenom(self):
        self.kontrollera(*skolor(("8.0", "30"), ("6.0", "10")), rad("kommun", "7.5", "40"))

    def test_viktat_index_som_skiljer_stoppar(self):
        with self.assertRaises(SystemExit):
            self.kontrollera(*skolor(("8.0", "30"), ("6.0", "10")), rad("kommun", "7.0", "40"))

    def test_fler_svar_i_enheterna_an_i_kommunen_stoppar(self):
        with self.assertRaises(SystemExit):
            self.kontrollera(*skolor(("8.0", "30"), ("6.0", "11")), rad("kommun", "7.5", "40"))

    def test_saknade_enheter_far_ge_annat_index(self):
        self.kontrollera(*skolor(("8.0", "30")), rad("kommun", "5.0", "40"))

    def test_dolt_varde_hoppar_over_kontrollen(self):
        self.kontrollera(*skolor(("8.0", "30"), ("", "10")), rad("kommun", "1.0", "40"))
        self.kontrollera(*skolor(("8.0", "30")), rad("kommun", "", "30"))

    def test_enheter_utan_svar_och_andra_rader_raknas_inte(self):
        self.kontrollera(*skolor(("8.0", "30"), ("", "0"), ("1.0", "")),
                         rad("skola", "1.0", "5", huvudman="Friskolan AB"),
                         rad("skola", "1.0", "5", källa="GR-enkäten"),
                         rad("kommun", "8.0", "30"))

    def test_kommun_utan_enheter_och_enheter_utan_kommun(self):
        self.kontrollera(rad("kommun", "1.0", "30"))
        self.kontrollera(*skolor(("8.0", "30")), rad("kommun", "1.0", "30", år="2023"))


if __name__ == "__main__":
    unittest.main()
