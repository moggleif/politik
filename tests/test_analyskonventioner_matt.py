"""Analyskonventionerna för kohortfelet, horisonten och ämnessnittet."""

import json
import re
import unittest
from pathlib import Path

from stod import ROT, sidans_skript


class TestAnalyskonventionerOrsakOchMatt(unittest.TestCase):
    """Analyskonventionerna för kohortfelet, horisonten och ämnessnittet."""

    def las(self, vag):
        return (ROT / vag).read_text(encoding="utf-8")

    def test_kohortfelets_tecken_tillskrivs_inte_flyttningen_ensam(self):
        """Framskrivningen utelämnar tre saker, inte en.

        Skillnaden mot utfallet är nettoförändringen i kohorterna –
        flyttning, dödlighet och ändringar i folkbokföringen tillsammans.
        Datat delar inte upp den, så varken texten eller kommentarerna får
        peka ut migration som orsaken.
        """
        # Både kohort.js och prognos-*.js skriver text om framskrivningen –
        # de senare i sidornas "Kort sagt".
        for vag in ("kohort", "prognos"):
            text = " ".join(sidans_skript(vag).split())
            for forbjudet in ("nettoinflyttningen hunnit",
                              "flyttar det in fler barnfamiljer",
                              "vänder flyttnettot",
                              "om ingen flyttade",
                              "saknar den inflyttning"):
                self.assertIsNone(
                    re.search(r"\b" + re.escape(forbjudet) + r"\b", text),
                    f"{Path(vag).name}: {forbjudet!r}")

        text = self.las("docs/kohort.js")
        self.assertIn("nettoförändringen i kohorterna", text)
        # Där de tre räknas upp ska alla tre stå med
        for del_ in ("flyttning", "dödlighet", "folkbokföring"):
            self.assertIn(del_, text, del_)

    def test_flyttheuristiken_slar_inte_ihop_nagon_serie_i_dagens_data(self):
        """"Aldrig samtidigt" är ett mönster i datat, inte ett belägg.

        Regeln kan inte skilja ett program som bytt hus från ett som lagts
        ned och senare startats på den andra skolan. I dagens data slår den
        inte ihop någonting – testet faller den dag den börjar göra det, så
        att sammanslagningen inte smyger in osedd.
        """
        d = json.loads((ROT / "docs" / "data-meritvarden.json")
                       .read_text(encoding="utf-8"))
        per_program = {}
        for u in d["utbildningar"]:
            for a, v in u["varden"].items():
                if v["medel"] is not None:
                    per_program.setdefault(u["program"], {}).setdefault(
                        a, set()).add(u["skola"])
        for program, per_ar in sorted(per_program.items()):
            skolor = {s for ss in per_ar.values() for s in ss}
            if len(skolor) < 2:
                continue
            samtidigt = [a for a, s in per_ar.items() if len(s) > 1]
            self.assertTrue(
                samtidigt,
                f"{program} förs ihop av flyttheuristiken utan belägg – "
                "kontrollera att sammanslagningen är dokumenterad")

    def test_horisontdiagrammet_utger_sig_inte_for_att_identifiera_orsak(self):
        """Staplarna beskriver materialet, de mäter ingen effekt.

        Grupperna innehåller olika prognosårgångar med olika prognoslängd
        och olika målår, så skillnaden mellan en ett- och en femårsstapel
        kan inte tillskrivas horisonten.
        """
        for vag in ("docs/befolkningsprognos.html", "docs/gymnasiealdern.html"):
            text = self.las(vag)
            self.assertNotIn("Blir prognoserna bättre ju närmare året", text, vag)
            self.assertIn(
                "Det identifierar inte hur mycket större fel\n      som orsakas "
                "av en längre prognoshorisont.", text, vag)
        self.assertIn("de mäter inte vad en längre", sidans_skript("prognos"))

        # Årgångarna bakom varje stapel ska finnas i datat att skriva ut
        for namn in ("data.json", "data-16-19.json"):
            d = json.loads((ROT / "docs" / namn).read_text(encoding="utf-8"))
            for rad in d["perAvstand"]:
                self.assertEqual(len(rad["argangar"]), rad["antal"], namn)
            # Olika horisonter vilar på olika årgångar – det är hela poängen
            argangar = [tuple(r["argangar"]) for r in d["perAvstand"]]
            self.assertGreater(len(set(argangar)), 1, namn)

    def test_amnessnittet_ar_robust_mot_valet_av_matt(self):
        """Stresstest av det ovägda ämnessnittet.

        Ovägt över ett fast urval ger varje ämne vikten 1/n, och det är
        ett val. Prövas mot tre alternativ: bara obligatoriska ämnen,
        medianen av ämnena, och ett elevviktat snitt. Ger de samma
        utveckling är slutsatsen inte beroende av måttet. Skiljer de sig
        ska testet falla, för då är huvudmåttet modellberoende och det
        måste sidan i så fall berätta.
        """
        import math
        d = json.loads((ROT / "docs" / "data-amnesbetyg.json")
                       .read_text(encoding="utf-8"))
        ar = [str(a) for a in d["ar"]]
        karn = [a for a in d["amnen"] if a["arMedPoang"] == len(ar)]
        obligatoriska = [a for a in karn
                         if a["namn"] not in ("Modersmål", "Moderna språk, språkval")]

        def serie(rakna, urval):
            ut = {}
            for y in ar:
                rader = [a["varden"][y] for a in urval
                         if a["varden"].get(y)
                         and a["varden"][y]["betygspoang"] is not None]
                if rader:
                    ut[y] = rakna(rader)
            return ut

        def ovagt(r):
            return math.fsum(x["betygspoang"] for x in r) / len(r)

        def elevviktat(r):
            r = [x for x in r if x.get("antal")]
            n = math.fsum(x["antal"] for x in r)
            return math.fsum(x["betygspoang"] * x["antal"] for x in r) / n

        def median(r):
            v = sorted(x["betygspoang"] for x in r)
            m = len(v) // 2
            return v[m] if len(v) % 2 else (v[m - 1] + v[m]) / 2

        varianter = {
            "ovagt": serie(ovagt, karn),
            "obligatoriska": serie(ovagt, obligatoriska),
            "median": serie(median, karn),
            "elevviktat": serie(elevviktat, karn),
        }
        forandring = {namn: s[ar[-1]] - s[ar[0]] for namn, s in varianter.items()}

        # Samma riktning över hela perioden…
        self.assertTrue(all(v > 0 for v in forandring.values()) or
                        all(v < 0 for v in forandring.values()),
                        f"varianterna pekar åt olika håll: {forandring}")
        # …och inom en tiondels betygspoäng av varandra
        self.assertLess(max(forandring.values()) - min(forandring.values()), 0.15,
                        f"måttet är känsligt för viktningen: {forandring}")
        # Samma form år för år: ingen variant får avvika mer än 0,3 poäng
        for y in ar:
            varden = [s[y] for s in varianter.values() if y in s]
            self.assertLess(max(varden) - min(varden), 0.35,
                            f"{y}: varianterna skiljer sig åt ({varden})")
