"""Kandidaternas partier, namnens säkerhet och orten ur uppgiftsraden.

Hör till build_efter_valet.py.
"""

PARTIER = {
    "M": "Moderaterna", "S": "Socialdemokraterna", "C": "Centerpartiet", "L": "Liberalerna",
    "KD": "Kristdemokraterna", "MP": "Miljöpartiet", "SD": "Sverigedemokraterna",
    "V": "Vänsterpartiet", "KB": "Kungsbackaborna",
}
PARTI_AB = {
    "Moderaterna": "M", "Moderata Samlingspartiet": "M", "Arbetarepartiet-Socialdemokraterna": "S",
    "Centerpartiet": "C", "Liberalerna (tidigare Folkpartiet)": "L", "Folkpartiet liberalerna": "L",
    "Kristdemokraterna": "KD", "Miljöpartiet de gröna": "MP", "Sverigedemokraterna": "SD",
    "Vänsterpartiet": "V", "Kungsbackaborna": "KB",
}

# Personfilernas säkerhetsgrader, i den ordning prefixen prövas.
SAKERHET = [("bestämd", "bestämd"), ("trolig", "stark"), ("mycket trolig", "stark"),
            ("stark", "stark"), ("möjlig", "möjlig")]


def sakerhetsord(s):
    """Normaliserar personfilernas säkerhetsgrad ('stark', 'möjlig', 'bestämd …') till tre värden."""
    if not s:
        return None
    s = s.lower()
    return next((ord_ for prefix, ord_ in SAKERHET if s.startswith(prefix)), None)


# Orter som förekommer i Valmyndighetens uppgiftsrader 2014–2026 (kandidatens egen
# uppgift; Billdal ligger i Göteborg men stod så på valsedeln). Uppgiftsraden är
# fritext och ordningen skiljer mellan partier ("59, Kolla, Kommunalråd",
# "57 år, trädgårdsmästare, Onsala", "kommunalråd, Kullavik, 55 år"), så orten
# känns igen på namnet, inte på platsen i raden. Valmyndighetens eget ortfält
# (2018) är folkbokföringskommunen och används inte.
ORTER = {
    "Kungsbacka", "Onsala", "Fjärås", "Vallda", "Åsa", "Kullavik", "Frillesås", "Särö", "Älvsåker",
    "Gällinge", "Förlanda", "Anneberg", "Hanhals", "Malevik", "Hammerö", "Södra Hammarö", "Hede",
    "Kolla", "Hjälm", "Innerstaden", "Presse", "Varla", "Alslöv", "Björkris", "Gottskär", "Idala",
    "Skällared", "Spårhaga", "Tölö", "Västra Villastaden", "Östra Villastaden", "Billdal", "Bröndome",
    "Budskär", "Centrum", "Fors", "Forsbäck", "Iserås", "Signeskulle", "Strannegården", "Tingberget",
    "Vallda Sandö", "Ölmanäs",
}


def ort_ur(k: dict):
    """Orten ur uppgiftsraden: den del (mellan kommatecken) som är en känd ort, annars
    en del vars sista ord är det ("lärare. Frillesås"). None där ingen ort står
    (2010 saknar uppgiftsrad; enstaka kandidater anger bara ålder och yrke)."""
    delar = [d.strip() for d in (k.get("uppgift") or "").split(",") if d.strip()]
    hela = next((d for d in delar if d in ORTER), None)
    return hela or next((d.split()[-1] for d in delar if d.split()[-1] in ORTER), None)
