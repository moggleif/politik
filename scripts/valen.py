"""De tre valen och de fem valåren, gemensamt för hämtningen och bygget."""

from val import KOMMUN, LAN, RIKET

# De tre valen. `mapp` är mappen under data/, `valtyp` Valmyndighetens
# egen beteckning i 2022 och 2026 års filer, och `omrade2026` det område
# 2026 års fil omfattar: kommunvalet publiceras per kommun, regionvalet
# per län och riksdagsvalet i en enda fil för hela riket. `etikett`,
# `namn`, `kort` och `valen` är valets namn som de ska skrivas ut –
# etiketten i sidans väljare, de andra i löpande text.
VALEN = {
    "kommun": {"mapp": "kommunval", "valtyp": "KF", "omrade2026": KOMMUN,
               "etikett": "Kommunfullmäktige",
               "namn": "Val till kommunfullmäktige",
               "kort": "kommunvalet", "valen": "kommunvalen"},
    "region": {"mapp": "regionval", "valtyp": "RF", "omrade2026": LAN,
               "etikett": "Regionfullmäktige",
               "namn": "Val till regionfullmäktige",
               "kort": "regionvalet", "valen": "regionvalen"},
    "riksdag": {"mapp": "riksdagsval", "valtyp": "RD", "omrade2026": RIKET,
                "etikett": "Riksdagen",
                "namn": "Val till riksdagen",
                "kort": "riksdagsvalet", "valen": "riksdagsvalen"},
}

AR = [2010, 2014, 2018, 2022, 2026]
