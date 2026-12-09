"""Gemensamt för skripten som hämtar ur Valmyndighetens öppna data.

hamta_rostberattigade.py och hamta_valresultat.py läser båda Excel-filer
från val.se med enbart standardbiblioteket (zip + XML), så att inget extra
beroende behövs. Här ligger det som betyder samma sak i alla filerna:
kolumnuppslagningen (xlsx-läsaren ligger i xlsx_lasare.py), valdistriktskoden och
partinormaliseringen. Det som skiljer per fil – vilken layout just den
har – bor kvar i respektive skript.

Om val.se:s adresser: i `https://www.val.se/download/18.<nodid>/<tid>/<namn>`
är det bara nod-id:t som betyder något. Tidsstämpeln och filnamnet kan
vara vad som helst och servern levererar ändå samma fil. Adresserna i
skripten skrivs därför med Valmyndighetens eget filnamn (så att det går
att se vilken fil som avses) men överlever att filen republiceras.
"""

import re
import sys
import unicodedata

KOMMUN = "1384"        # Kungsbacka
LAN = "13"             # Halland
RIKET = "00"

def kolumn(rubriker, namn):
    rensade = [(r or "").strip() for r in rubriker]
    if namn not in rensade:
        sys.exit(f"Kolumnen {namn!r} saknas; rubriker: {rensade}")
    return rensade.index(namn)


def distriktskod(cell) -> str:
    """Valdistriktskoden som sträng, eller "" för rader som inte är
    distrikt (summeringsrader, tomma rader). Riktiga koder är sex siffror
    (uppsamlingsdistrikt) eller åtta (valdistrikt)."""
    kod = (cell or "").strip()
    return kod if kod.isdigit() and len(kod) in (6, 8) else ""


def omraden_for(kod: str):
    """Kommun, län och rike som distriktet räknas till."""
    return kod[:4], kod[:2], RIKET


# ---------- Partier ----------

# Partierna skrivs olika i de femton resultatfilerna: 2010, 2014 och 2018
# har en kolumn per parti med förkortningen som rubrik, 2022 har en rad per
# parti med hela partibeteckningen, och 2026 har både förkortning,
# beteckning och partikod i sin JSON. Förkortningarna är sig lika hela
# vägen – också de lokala ("Kbabo" står för Kungsbackaborna i alla fem
# valen) – så
# förkortningen används som kanonisk nyckel, och beteckningarna översätts
# hit. Samma roll som scripts/program.py har för gymnasieprogrammen.
#
# Folkpartiet bytte namn till Liberalerna 2015. Det är samma parti, och
# redovisas som en serie med Valmyndighetens egen skrivning
# "Liberalerna (tidigare Folkpartiet)".
PARTIER = [
    ("M", "Moderaterna", ("M", "Moderaterna")),
    ("S", "Socialdemokraterna",
     ("S", "Arbetarepartiet-Socialdemokraterna", "Socialdemokraterna")),
    ("SD", "Sverigedemokraterna", ("SD", "Sverigedemokraterna")),
    ("C", "Centerpartiet", ("C", "Centerpartiet")),
    ("L", "Liberalerna (tidigare Folkpartiet)",
     ("L", "FP", "Liberalerna", "Liberalerna (tidigare Folkpartiet)",
      "Folkpartiet liberalerna")),
    ("KD", "Kristdemokraterna", ("KD", "Kristdemokraterna")),
    ("V", "Vänsterpartiet", ("V", "Vänsterpartiet")),
    ("MP", "Miljöpartiet de gröna", ("MP", "Miljöpartiet de gröna")),
    ("Kbabo", "Kungsbackaborna", ("Kbabo", "Kungsbackaborna")),
    ("MED", "Medborgerlig Samling", ("MED", "Medborgerlig Samling")),
    ("AFS", "Alternativ för Sverige", ("AFS", "Alternativ för Sverige")),
    ("KBFP", "Kungsbacka Framtidsparti", ("KBFP", "Kungsbacka Framtidsparti")),
    ("FI", "Feministiskt initiativ", ("FI", "Feministiskt initiativ")),
    ("SPI", "SPI Välfärden", ("SPI", "SPI Välfärden", "SPI-Välfärden")),
    ("DinF", "Din Förening", ("DinF", "Din F", "Din Förening")),
    ("PP", "Piratpartiet", ("PP", "Piratpartiet")),
    ("DD", "Direktdemokraterna", ("DD", "Direktdemokraterna")),
    ("KrVp", "Kristna Värdepartiet",
     ("KrVp", "KVp", "Kristna Värdepartiet")),
    ("MoD", "MoD", ("MoD", "MD", "MoD - Mänskliga rättigheter och Demokrati")),
    ("NYANS", "Partiet Nyans", ("NYANS", "Partiet Nyans")),
    ("LPo", "Landsbygdspartiet Oberoende",
     ("LPo", "Landsbygdspartiet Oberoende")),
    ("SKP", "Sveriges Kommunistiska Parti",
     ("SKP", "SKP KOMMUNISTERNA", "Sveriges Kommunistiska Parti")),
    ("ENH", "Enhet", ("ENH", "Enhet")),
    ("KLP", "Klassiskt liberala partiet", ("KLP", "Klassiskt liberala partiet")),
    ("VÄNDP", "Partiet Vändpunkt", ("VÄNDP", "PV", "Partiet Vändpunkt")),
    ("BIP", "Basinkomstpartiet", ("BIP", "BASIP", "Basinkomstpartiet")),
    ("KNAPP", "Knapptryckarna", ("KNAPP", "Knapptryckarna")),
    ("OKP", "Ond Kyckling Partiet", ("OKP", "Ond Kyckling Partiet")),
    # Bara i riksdags- och regionvalen. Där källan aldrig skriver ut
    # partiets hela beteckning står förkortningen som namn, som för MoD.
    ("NMR", "Nordiska motståndsrörelsen", ("NMR", "Nordiska motståndsrörelsen")),
    ("S-FRP", "Sverige ut ur EU/Frihetliga Rättvisepartiet (FRP)",
     ("S-FRP", "Sverige ut ur EU/Frihetliga Rättvisepartiet (FRP)")),
    ("ER", "Enad Röst", ("ER", "Enad Röst")),
    ("ÖrP", "Örebropartiet", ("ÖrP", "Örebropartiet")),
    ("DjuP", "DjuP", ("DjuP",)),
    ("NYREF", "NYREF", ("NYREF",)),
    ("INI", "INI", ("INI",)),
]

# Poster i källorna som inte är partier. ÖVR finns som egen kolumn eller
# rad i varje år och bär de partier som Valmyndigheten inte särredovisar.
OVRIGA = "ÖVR"
BLANKA = "BLANK"
OGILTIGA = "OG"
EJ_ANMALT = "OGEJ"

ICKE_PARTI = {
    "ÖVR": OVRIGA, "ÖVRIGA": OVRIGA, "OVR": OVRIGA,
    "övriga anmälda partier": OVRIGA,
    "BLANK": BLANKA, "BL": BLANKA, "blanka röster": BLANKA,
    "OG": OGILTIGA, "övriga ogiltiga": OGILTIGA,
    "OGEJ": EJ_ANMALT, "ej anmält deltagande": EJ_ANMALT,
}

# Rader som är summeringar, inte poster: de räknas ut ur delarna i stället
# för att läsas in, så att summan alltid stämmer med det som visas.
SUMMARADER = {"Summa giltiga röster", "Valdeltagande"}

_ALIAS = {}
for _kod, _namn, _alias in PARTIER:
    for _a in _alias:
        _ALIAS[_a.casefold()] = _kod
_PARTINAMN = {kod: namn for kod, namn, _ in PARTIER}
# ÖVR är ingen egen politisk riktning utan en restpost, och ska skrivas ut
# som det den är – på sidan står den i väljaren bredvid partierna.
_PARTINAMN[OVRIGA] = "Övriga partier"


def partinamn(kod: str) -> str:
    """Partiets namn som det ska skrivas ut."""
    return _PARTINAMN.get(kod, kod)


def normalisera_parti(text: str):
    """Källans skrivning -> kanonisk partikod, eller en ICKE_PARTI-kod,
    eller None om posten är en summerad rad som inte ska läsas in.

    Okänt parti ger None tillsammans med att anroparen får avgöra: se
    okand_ar_forsumbar() nedan.
    """
    namn = (text or "").strip()
    if not namn:
        return None
    if namn in SUMMARADER:
        return None
    if namn in ICKE_PARTI:
        return ICKE_PARTI[namn]
    return _ALIAS.get(namn.casefold())


# Ett parti som inte går att tolka blir ÖVR. Det är rimligt för de
# enstaka röster som alltid finns, men skulle tysta ett verkligt fel om
# källan bytte skrivsätt på ett stort parti. Går ett otolkat parti över
# den här andelen av de giltiga rösterna avbryter hämtskriptet i stället.
LARM_ANDEL = 0.005


def okand_ar_forsumbar(roster: int, giltiga: int) -> bool:
    return giltiga <= 0 or roster / giltiga < LARM_ANDEL


def tal(cell) -> int:
    """Heltal ur en cell som kan vara None, tom, "1 234" eller "1234.0"."""
    if cell is None:
        return 0
    text = str(cell).replace("\xa0", "").replace(" ", "").strip()
    if not text:
        return 0
    return int(float(text.replace(",", ".")))


def slug(text: str) -> str:
    """Namn -> adressvänlig nyckel: gemener, å/ä/ö -> a/a/o, allt annat
    till bindestreck.

    Exakt samma regel som K.slug i docs/gemensam-tal.js, och den enda
    implementationen på Python-sidan: både ?distrikt= på valresultatsidan
    och ?omrade= på förtidsröstningssidan bildas här, och sidorna läser
    tillbaka nyckeln med K.slug. Går de isär hittar sidan inte det område
    länken pekar ut. tests/test_fortidsroster_filer.py och tests/test_gemensam.js
    pinnar båda sidorna mot samma facit.

    Bokstäver med tecken ovanpå tappar tecknet men behålls (ñ -> n), och
    sammansatt form ("A" + kombinerande ring) ger samma nyckel som ett
    enda tecken ("Å") – källornas xlsx-filer kan bära båda formerna.
    """
    ut = (text or "").casefold()
    for fran, till in (("å", "a"), ("ä", "a"), ("ö", "o"), ("é", "e"), ("ü", "u")):
        ut = ut.replace(fran, till)
    ut = "".join(c for c in unicodedata.normalize("NFD", ut)
                 if not unicodedata.combining(c))
    return re.sub(r"[^a-z0-9]+", "-", ut).strip("-")
