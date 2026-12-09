"""Påhittade personer och en påhittad data/-katalog för testerna av bygg_matchning."""

import json
import tempfile
from pathlib import Path
from unittest import mock

from stod import ladda

matchning = ladda("bygg_matchning")


def kand(val, plats, alder, **falt):
    """En kandidat; parti (M), namn, kon och uppgift som nyckelord."""
    uppgift = falt.get("uppgift")
    return {"val": val, "parti": falt.get("parti", "M"), "plats": plats,
            "namn": falt.get("namn"), "alder": alder, "kon": falt.get("kon"),
            "ord": matchning.ord_ur({"uppgift": uppgift}), "uppgift": uppgift}


class PahittadData:
    """Byter bygg_matchning.DATA mot en tillfällig katalog med de filer testet skriver."""

    def setUp(self):
        self._katalog = tempfile.TemporaryDirectory()
        self.data = Path(self._katalog.name)
        for patch in (mock.patch.object(matchning, "DATA", self.data),
                      mock.patch.dict(matchning.LOGGORDNING_KONTROLL)):
            patch.start()
            self.addCleanup(patch.stop)
        self.addCleanup(self._katalog.cleanup)

    def skriv(self, sokvag, innehall):
        fil = self.data / sokvag
        fil.parent.mkdir(parents=True, exist_ok=True)
        fil.write_text(json.dumps(innehall, ensure_ascii=False), encoding="utf-8")
