"""Sidornas Content Security Policy släpper bara igenom det CLAUDE.md tillåter.

Regeln "Inget externt vid körning" står i CLAUDE.md: sidorna laddar sitt
eget, Giffås meny på samma adress och besöksräknaren. Policyn i varje
sidas <meta> är det som håller regeln i webbläsaren, så en ny källa i den
ska vara ett medvetet beslut och inte en rad som följt med en kopierad
sida.
"""

import re
import unittest
from pathlib import Path

DOCS = Path(__file__).resolve().parent.parent / "docs"

TILLATET = {
    "default-src": {"'self'"},
    "script-src": {"'self'", "https://gc.zgo.at"},
    "connect-src": {"'self'", "https://moderat.goatcounter.com"},
    "img-src": {"'self'", "data:", "https://moderat.goatcounter.com"},
    "object-src": {"'none'"},
    "base-uri": {"'none'"},
    "form-action": {"'none'"},
}
KRAVS = ("default-src", "object-src", "base-uri", "form-action")
BESOKSRAKNAREN = "https://gc.zgo.at/count.js"
POLICY = re.compile(r'http-equiv="Content-Security-Policy" content="([^"]*)"')


def direktiv(policy):
    delar = (d.split() for d in policy.split(";") if d.strip())
    return {d[0]: set(d[1:]) for d in delar}


class Sakerhetspolicy(unittest.TestCase):
    def test_varje_sida_har_en_policy_inom_det_tillatna(self):
        for sida in sorted(DOCS.glob("*.html")):
            with self.subTest(sida=sida.name):
                funna = POLICY.findall(sida.read_text(encoding="utf-8"))
                self.assertEqual(len(funna), 1, "en policy per sida")
                regler = direktiv(funna[0])
                for namn in KRAVS:
                    self.assertIn(namn, regler)
                for namn, kallor in regler.items():
                    self.assertLessEqual(kallor, TILLATET.get(namn, set()), namn)

    def test_inga_externa_skript_utom_besoksraknaren(self):
        for sida in sorted(DOCS.glob("*.html")):
            with self.subTest(sida=sida.name):
                adresser = re.findall(r'<script[^>]*\ssrc="([^"]*)"', sida.read_text(encoding="utf-8"))
                externa = [a for a in adresser if re.match(r"^(https?:)?//", a) and a != BESOKSRAKNAREN]
                self.assertEqual(externa, [])


if __name__ == "__main__":
    unittest.main()
