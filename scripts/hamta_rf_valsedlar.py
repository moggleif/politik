"""Hämtar partiernas valsedlar till regionfullmäktige i Region Halland.

Källa: samma öppna JSON-fil som kommunvalets listor (hamta_valsedlar.py),
för valtypen RF och länskoden 13:

    https://data.val.se/assets/valtillfallen/val<år>/valdata/partier/kandidatur_RF_13.json

(sidan för människor: https://data.val.se/val<år>/partier/valsedlar/valtyp/RF/omrade/13).

Ett parti kan ha flera valsedlar. Moderaterna hade 2022 fyra, en per del av
länet, och Sverigedemokraterna 2026 två med nästan samma namn. Alla sparas,
var och en med sitt listnummer; vilken som visas avgörs i bygget.

En kandidat som inte lämnat samtycke till att namnet publiceras står i
filen som "inte lämnat förklaring" med `samtycke` falskt. Det sparas som det
står; bygget visar inget namn för platsen.

Tjänsten har bara valen 2022 och 2026; för 2010, 2014 och 2018 svarar
adressen 404, och det sägs ut. Kontrollerna är kommunvalets: filens
fileKey är RF_13, listplatserna 1..n och inga tomma namn.

Skriver data/regionfullmaktige/kandidater_<år>.json.
Körs: python3 scripts/hamta_rf_valsedlar.py
"""

import json
import urllib.error
from datetime import date
from pathlib import Path

from hamta_valsedlar import granska, partier_med_listor
from hamtning import hamta
from val import LAN

ROT = Path(__file__).resolve().parent.parent
UT = ROT / "data" / "regionfullmaktige"
VAL = [2010, 2014, 2018, 2022, 2026]
NYCKEL = f"RF_{LAN}"
ADRESS = "https://data.val.se/assets/valtillfallen/val{ar}/valdata/partier/kandidatur_{nyckel}.json"


def spara(ar: int, url: str, data: dict) -> None:
    ut = {"val": ar, "valtyp": "RF", "lan": LAN, "kalla": url, "hamtad": date.today().isoformat(),
          "partier": partier_med_listor(data)}
    (UT / f"kandidater_{ar}.json").write_text(json.dumps(ut, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    listor = sum(len(p["listor"]) for p in ut["partier"])
    print(f"{ar}: {len(ut['partier'])} partier, {listor} valsedlar")


def main() -> None:
    UT.mkdir(parents=True, exist_ok=True)
    for ar in VAL:
        url = ADRESS.format(ar=ar, nyckel=NYCKEL)
        try:
            data = json.loads(hamta(url))
        except urllib.error.HTTPError as fel:
            if fel.code != 404:
                raise
            print(f"{ar}: finns inte hos Valmyndigheten (404)")
            continue
        granska(ar, data, NYCKEL)
        spara(ar, url, data)


if __name__ == "__main__":
    main()
