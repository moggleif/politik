"""Var valresultaten och jämförbarheten hämtas, och varje fils layout.

Del av scripts/hamta_valresultat.py, som beskriver filerna. En post per val
och år; läsaren i `las` avgör vilket format posten har.
"""

RADATA_2002_2022 = ("https://www.val.se/valresultat-och-statistik/"
                    "statistik-och-data/radata-fran-val-2002-2022")
RADATA_2026 = ("https://www.val.se/valresultat-och-statistik/"
               "statistik-och-data/radata-val-2026")

# Valmyndigheten publicerar resultatfilerna för 2026 löpande. index.md5
# listar vilka som finns; ./s/ är den slutliga räkningen och ./p/ den
# preliminära. Den preliminära innehåller bara rapportpartier.
INDEX_2026 = "https://resultat.val.se/resultatfiler/val2026/index.md5"
FIL_2026 = ("https://resultat.val.se/resultatfiler/val2026/"
            "{gren}/{valtyp}/Val_2026_{rakning}_{omrade}_{VALTYP}.zip")

# Layouten i de breda filerna, alltså de som har en kolumn per parti.
# `etiketter` är första partikolumnen, `kod_delar` platserna för länskod,
# kommunkod och distriktsnummer, och `steg` 2 i de filer som skriver både
# antal och procent per parti. Partikolumnerna löper från `etiketter` till
# och med den som heter `parti_slut`; efter den kommer blanka, ogiltiga
# och summorna, och var de står säger `falt`.
#
# 2010 och 2014 skriver riksdagsvalets kolumner kortare än de andras:
# OVR och BL i stället för ÖVR och BLANK.
SUMMOR_GAMLA = {"blanka": "BLANK", "ogiltiga": "OG", "giltiga": "Rost Giltiga",
                "rostande": "Rostande", "rostberattigade": "Rostb"}
SUMMOR_GAMLA_R = dict(SUMMOR_GAMLA, blanka="BL")
SUMMOR_2018 = {"ejAnmalt": "OGEJ", "blanka": "BLANK", "ogiltiga": "OG",
               "giltiga": "RÖSTER GILTIGA", "rostande": "RÖSTANDE",
               "rostberattigade": "RÖSTBERÄTTIGADE"}

# Två spaltuppställningar återkommer: den smala, där valdistriktskoden är
# tredje kolumnen och kommunen femte, och den breda med en valkretskolumn
# emellan.
SMAL = {"etiketter": 6, "kod_delar": (0, 1, 2), "kommun_kol": 4,
        "distrikt_kol": 5}
MED_VALKRETS = {"etiketter": 8, "kod_delar": (0, 1, 3), "kommun_kol": 5,
                "distrikt_kol": 7}

HISTORIK_2010 = "https://historik.val.se/val/val2010/statistik/"
HISTORIK_2014 = "https://historik.val.se/val/val2014/statistik/"
HISTORIK_2018 = "https://historik.val.se/val/val2018/statistik/"

KALLOR = {
    "kommun": {
        2010: {
            "url": HISTORIK_2010 + "slutligt_valresultat_valdistrikt_K_antal.skv",
            "kalla": ("Valmyndigheten, Slutligt valresultat per valdistrikt, "
                      "kommunvalet 2010"),
            "las": "bred", "steg": 1, "parti_slut": "ÖVR",
            "falt": SUMMOR_GAMLA, **SMAL,
        },
        2014: {
            "url": HISTORIK_2014 + "2014_kommunval_per_valdistrikt.skv",
            "kalla": "Valmyndigheten, Kommunval per valdistrikt 2014",
            "las": "bred", "steg": 2, "parti_slut": "ÖVR",
            "falt": SUMMOR_GAMLA, **SMAL,
        },
        2018: {
            "url": HISTORIK_2018 + "2018_K_per_valdistrikt.xlsx",
            "blad": "K antal",
            "kalla": "Valmyndigheten, Kommunval per valdistrikt 2018",
            "las": "bred", "steg": 1, "parti_slut": "ÖVR",
            "falt": SUMMOR_2018, **MED_VALKRETS,
        },
        2022: {
            "url": "https://www.val.se/download/18.162047b519a91d0533118f4e/1764337121617/roster-per-distrikt-slutligt-antal-roster-inklusive-totalt-valdeltagande-kommunval-2022.xlsx",
            "blad": "roster_KF",
            "kalla": ("Valmyndigheten, Röster per distrikt, slutligt antal "
                      "röster inklusive totalt valdeltagande, kommunval 2022"),
            "las": "lang",
        },
        2026: {
            "kalla": ("Valmyndigheten, resultatfiler för valen 2026, "
                      "kommunvalet i Kungsbacka"),
            "las": "json2026",
        },
    },
    "region": {
        2010: {
            "url": HISTORIK_2010 + "slutligt_valresultat_valdistrikt_L.skv",
            "kalla": ("Valmyndigheten, Slutligt valresultat per valdistrikt, "
                      "landstingsvalet 2010"),
            "las": "bred", "steg": 2, "parti_slut": "ÖVR",
            "falt": SUMMOR_GAMLA, **SMAL,
        },
        2014: {
            "url": HISTORIK_2014 + "2014_landstingsval_per_valdistrikt.skv",
            "kalla": "Valmyndigheten, Landstingsval per valdistrikt 2014",
            "las": "bred", "steg": 2, "parti_slut": "ÖVR",
            "falt": SUMMOR_GAMLA, **SMAL,
        },
        2018: {
            "url": HISTORIK_2018 + "2018_L_per_valdistrikt.xlsx",
            "blad": "L antal",
            "kalla": "Valmyndigheten, Landstingsval per valdistrikt 2018",
            "las": "bred", "steg": 1, "parti_slut": "ÖVR",
            "falt": SUMMOR_2018, **MED_VALKRETS,
        },
        2022: {
            "url": "https://www.val.se/download/18.162047b519a91d0533118f4d/1764336772618/roster-per-distrikt-slutligt-antal-roster-inklusive-totalt-valdeltagande-regionval-2022.xlsx",
            "blad": "roster_RF",
            "kalla": ("Valmyndigheten, Röster per distrikt, slutligt antal "
                      "röster inklusive totalt valdeltagande, regionval 2022"),
            "las": "lang",
        },
        2026: {
            "kalla": ("Valmyndigheten, resultatfiler för valen 2026, "
                      "regionvalet i Hallands län"),
            "las": "json2026",
        },
    },
    "riksdag": {
        2010: {
            "url": HISTORIK_2010 + "slutligt_valresultat_valdistrikt_R.skv",
            "kalla": ("Valmyndigheten, Slutligt valresultat per valdistrikt, "
                      "riksdagsvalet 2010"),
            "las": "bred", "steg": 2, "parti_slut": "OVR",
            "falt": SUMMOR_GAMLA_R, **SMAL,
        },
        2014: {
            "url": HISTORIK_2014 + "2014_riksdagsval_per_valdistrikt.skv",
            "kalla": "Valmyndigheten, Riksdagsval per valdistrikt 2014",
            "las": "bred", "steg": 2, "parti_slut": "OVR",
            "falt": SUMMOR_GAMLA_R, **MED_VALKRETS,
        },
        2018: {
            "url": HISTORIK_2018 + "2018_R_per_valdistrikt.xlsx",
            "blad": "R antal",
            "kalla": "Valmyndigheten, Riksdagsval per valdistrikt 2018",
            "las": "bred", "steg": 1, "parti_slut": "ÖVR",
            "falt": SUMMOR_2018, **MED_VALKRETS,
        },
        2022: {
            "url": "https://www.val.se/download/18.162047b519a91d0533118f4b/1764336897948/Roster-per-distrikt-slutligt-antal-roster-inklusive-totalt-valdeltagande-riksdagsvalet-2022.xlsx",
            "blad": "roster_RD",
            "kalla": ("Valmyndigheten, Röster per distrikt, slutligt antal "
                      "röster inklusive totalt valdeltagande, riksdagsvalet "
                      "2022"),
            "las": "lang",
        },
        2026: {
            "kalla": ("Valmyndigheten, resultatfiler för valen 2026, "
                      "riksdagsvalet"),
            "las": "json2026",
        },
    },
}

JAMFORBARHET = {
    "2014-2018": {
        "url": HISTORIK_2018 + "mappning_2014_2018.zip",
        "kalla": "Valmyndigheten, Mappning av valdistrikt mellan 2014 och 2018",
        "sidaUrl": RADATA_2002_2022,
    },
    "2018-2022": {
        "url": "https://www.val.se/download/18.162047b519a91d0533119148/1666857349837/jamforelser-2018-och-2022-valdistrikt-och-uppsamlingsdistrikt-v2.xlsx",
        "blad": "Fysiska valdistrikt",
        "kalla": "Valmyndigheten, Jämförelser mellan valdistrikt 2018 och 2022",
        "sidaUrl": RADATA_2002_2022,
    },
}


def sida_for(ar: int) -> str:
    return RADATA_2026 if ar == 2026 else RADATA_2002_2022
