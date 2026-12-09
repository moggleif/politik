"""Nyckeltalen som hamta_kolada.py hämtar ur Kolada: områdena, måtten per
del och vilken fil varje del skrivs till. Bara tabeller."""

OMRADEN = [
    {"kod": "1384", "namn": "Kungsbacka"},
    {"kod": "0000", "namn": "Riket"},
]

# De två sätten att räkna kostnaden per elev.
MATT = [
    {"nyckel": "hemkommun", "kolada": "N15006",
     "etikett": "Elever som bor i kommunen",
     "kort": "hemkommun"},
    {"nyckel": "kommunal", "kolada": "N15008",
     "etikett": "Kommunens egna skolor",
     "kort": "kommunal huvudman"},
]

# Kostnadsslagen inom "kommunens egna skolor". De summerar till N15008.
KOSTNADSSLAG = [
    {"nyckel": "undervisning", "kolada": "N15011", "etikett": "Undervisning"},
    {"nyckel": "lokaler", "kolada": "N15009", "etikett": "Lokaler och inventarier"},
    {"nyckel": "ovrigt", "kolada": "N15010", "etikett": "Övrigt"},
    {"nyckel": "maltider", "kolada": "N15013", "etikett": "Måltider"},
    {"nyckel": "larverktyg", "kolada": "N15012", "etikett": "Lärverktyg och skolbibliotek"},
    {"nyckel": "elevhalsa", "kolada": "N15014", "etikett": "Elevhälsa"},
]

# Skolskjutsen ingår i hemkommunmåttet men inte i skolornas kostnad, och
# redovisas därför för sig.
OVRIGA = [
    {"nyckel": "skolskjuts", "kolada": "U15015",
     "etikett": "Skolskjuts, reseersättning och inackordering"},
]

KOSTNADER = MATT + KOSTNADSSLAG + OVRIGA

# ---------------------------------------------------------------------------
# Resursdelen: vad kommunen valt att lägga, jämfört med vad strukturen
# motiverar. Inget av de här måtten behöver prisomräknas – varje tal är en
# jämförelse inom samma år, så inflationen finns i både täljare och nämnare
# och tar ut sig själv. Det är hela skälet till att de är robustare än
# kronor per elev när frågan gäller vad politiken beslutat.
RESURSER = [
    {"nyckel": "avvikelseProcent", "kolada": "N15001",
     "etikett": "Avvikelse från referenskostnaden",
     "enhet": "procent",
     "tecken": "Negativt tal = kommunen lägger mindre än strukturen motiverar"},
    {"nyckel": "avvikelseMkr", "kolada": "N15045",
     "etikett": "Avvikelse från referenskostnaden, i pengar",
     "enhet": "miljoner kronor",
     "tecken": "Negativt tal = kommunen lägger mindre än strukturen motiverar"},
    {"nyckel": "faktisk", "kolada": "U15011",
     "etikett": "Kommunens nettokostnad per elev",
     "enhet": "kronor per elev"},
    {"nyckel": "referens", "kolada": "N15058",
     "etikett": "Referenskostnad per elev",
     "enhet": "kronor per elev"},
    {"nyckel": "andelDrift", "kolada": "N10103",
     "etikett": "Grundskolans andel av kommunens driftkostnad",
     "enhet": "procent"},
    # Rikets kostnad per invånare. Behövs för att se om måttstocken
    # själv rört sig: referenskostnaden räknas fram ur vad kommunerna
    # lägger, så sjunker alla samtidigt sjunker referensen med dem.
    # Ställd mot BNP syns den nationella nivån.
    {"nyckel": "perInvanare", "kolada": "N15025",
     "etikett": "Grundskolans kostnad per invånare",
     "enhet": "kronor per invånare"},
]

# Feriejobbsdelen: årskullarna som kunde söka sommarjobb året efter.
# Kolada återger SCB:s folkmängd den 31 december per ettårsklass.
INVANARE = [
    {"nyckel": "femton", "kolada": "N01832",
     "etikett": "Invånare 15 år den 31 december", "enhet": "personer"},
    {"nyckel": "sexton", "kolada": "N01833",
     "etikett": "Invånare 16 år den 31 december", "enhet": "personer"},
]

KALLA_RAKENSKAPER = ("Kolada (Rådet för främjande av kommunala analyser, RKA), "
                     "nyckeltal ur kommunernas räkenskapssammandrag")

# Vilken fil varje del skrivs till, och vad filen säger sig innehålla.
DELAR = {
    "kostnader": {
        "nyckeltal": KOSTNADER,
        "fil": "kostnader_grundskola.json",
        "matt": "Kostnad för grundskolan per elev, kalenderår, löpande priser",
        "kalla": KALLA_RAKENSKAPER,
    },
    "resurser": {
        "nyckeltal": RESURSER,
        "fil": "resurser_grundskola.json",
        "matt": "Grundskolans resurser jämförda med referenskostnad och "
                "med kommunens övriga verksamhet, kalenderår",
        "kalla": KALLA_RAKENSKAPER,
    },
    "invanare": {
        "nyckeltal": INVANARE,
        "fil": "invanare_15_16.json",
        "matt": "Antal invånare i en ettårsklass den 31 december",
        "kalla": "Kolada (Rådet för främjande av kommunala analyser, RKA), "
                 "nyckeltal ur SCB:s befolkningsstatistik",
    },
}
