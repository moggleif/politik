"""Grupperna, frågeområdena och de uteslutna raderna på enkätsidan.

Hör till build_enkater.py, vars docstring säger varför raderna utesluts.
"""

# (källa, år, årskurs): rader som tas med i CSV:en men inte i serierna.
UTESLUTNA = {
    ("GR-enkäten", 2025, "åk 5"):
        "Kungsbacka mätte via Skolinspektionen 2025; raden bygger troligen på enstaka enheter",
    ("GR-enkäten", 2025, "åk 8"):
        "Kungsbacka mätte via Skolinspektionen 2025; raden bygger troligen på enstaka enheter",
}

# Grupperna, med fälten id, respondentgrupp, årskurs, namn och skolform.
GRUPPER = [
    ("elever-ak2", "Elever", "åk 2", "Elever åk 2", "grundskola"),
    ("elever-ak5", "Elever", "åk 5", "Elever åk 5", "grundskola"),
    ("elever-ak8", "Elever", "åk 8", "Elever åk 8", "grundskola"),
    ("elever-ak9", "Elever", "åk 9", "Elever åk 9 (till och med 2021)", "grundskola"),
    ("elever-gy2", "Elever", "gymnasiet år 2", "Elever gymnasiet år 2", "gymnasium"),
    ("larare-grundskola", "Undervisande lärare", "grundskola",
     "Lärare i grundskolan", "grundskola"),
    ("larare-gymnasium", "Undervisande lärare", "gymnasieskola",
     "Lärare i gymnasieskolan", "gymnasium"),
    ("vh-forskoleklass", "Vårdnadshavare", "förskoleklass",
     "Vårdnadshavare, förskoleklass", "grundskola"),
    ("vh-grundskola", "Vårdnadshavare", "grundskola",
     "Vårdnadshavare, grundskola", "grundskola"),
    ("vh-anpassad", "Vårdnadshavare", "anpassad grundskola",
     "Vårdnadshavare, anpassad grundskola", "grundskola"),
]
GRUPP_AV = {(g[1], g[2]): g[0] for g in GRUPPER}

# Harmoniserade frågeområden i visningsordning. De som saknas här men finns
# i mappningen (tom harmoniserad kolumn) hamnar under "ovrigt".
OMRADEN = [
    ("trygghet", "Trygghet"),
    ("studiero", "Studiero"),
    ("stöd", "Stöd"),
    ("stimulans", "Stimulans"),
    ("bemötande", "Bemötande"),
    ("inflytande", "Inflytande"),
    ("elevhälsa", "Elevhälsa"),
    ("kränkningar", "Förhindra kränkningar"),
    ("information_bedömning", "Information och bedömning"),
    ("kritiskt_tänkande", "Kritiskt tänkande"),
    ("nöjdhet", "Nöjdhet med skolan"),
    ("skola_framtid", "Skola och framtid"),
    ("jämställdhet", "Jämställdhet"),
    ("samverkan", "Samverkan"),
    ("pedagogiskt_ledarskap", "Pedagogiskt ledarskap"),
    ("fritidshem", "Fritidshem"),
]
OVRIGT = "ovrigt"

KALLKOD = {"Skolenkäten": "SI", "GR-enkäten": "GR"}
