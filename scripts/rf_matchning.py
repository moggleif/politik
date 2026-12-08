"""Kopplar ett namn ur Valmyndighetens filer eller Region Hallands beslut till
platser på partiets valsedlar.

Valsedlarna saknar kandidatnummer, så kopplingen görs på namn inom partiet.
Namnen skrivs olika i källorna: mellannamn står i Valmyndighetens filer men
inte på valsedeln ("Agnes Agnieszka Polak Ljung" mot "Agnes Polak Ljung"),
accenter och tecken skiljer ("Babic´" mot "Babic") och besluten har egna
stavningar ("Charlotta Jonsson" mot "Charlotta Jonson", "Agnes Hulthén" mot
"Agnes Hultén"). Därför prövas tre steg, och det första som ger en träff
gäller:

  1. "säker": samma ord, i samma ordning, efter att accenter och tecken tagits bort;
  2. "säker": det kortare namnets ord (minst två) ingår i det längre, och
     efternamnet är detsamma – fler förnamn i Valmyndighetens fil ("Anna
     Margit Bik" mot valsedelns "Margit Bik");
  3. "osäker": det kortare namnets ord ingår i det längre och förnamnet är
     detsamma, men efternamnet skiljer ("Louise Uvenfeldt Hermelin" mot
     "Louise Uvenfeldt"): ett tillagt efternamn, eller en annan person;
  4. "osäker": samma förnamn och ett efternamn som liknar (eller tvärtom), likhet
     enligt difflib.

Smeknamn och tilltalsnamn som inte står i den andra källan ("Lars-Göran
Nilsson" mot valsedelns "Bobbo Nilsson") kopplas inte.

En träff är en *person*: samma namn på två av partiets valsedlar räknas som
samma person bara om uppgiftsraden också är densamma (mellanslag oräknade),
så att Sverigedemokraternas två valsedlar 2026 kopplas ihop. Ger ett steg
flera personer är kopplingen tvetydig och görs inte; detsamma om ingen
träff finns. Platser utan samtycke ("inte lämnat förklaring") kopplas aldrig.
"""

import difflib
import re
import unicodedata

LIKHET_FORNAMN = 0.75
LIKHET_EFTERNAMN = 0.85


def ord_i(namn: str) -> list:
    rent = "".join(t for t in unicodedata.normalize("NFD", namn.casefold()) if unicodedata.category(t) != "Mn")
    return re.sub(r"[^a-z0-9 ]+", " ", rent.replace("-", " ")).split()


def likt(a: str, b: str, grans: float) -> bool:
    return difflib.SequenceMatcher(None, a, b).ratio() >= grans


def steg(namn: list, lista: list) -> str | None:
    if namn == lista:
        return "säker"
    kort, lang = sorted((namn, lista), key=len)
    delmangd = len(kort) >= 2 and set(kort) <= set(lang)
    if delmangd and kort[-1] == lang[-1]:
        return "säker"
    if delmangd and kort[0] == lang[0]:
        return "osäker"
    if namn[0] == lista[0] and likt(namn[-1], lista[-1], LIKHET_EFTERNAMN):
        return "osäker"
    if namn[-1] == lista[-1] and likt(namn[0], lista[0], LIKHET_FORNAMN):
        return "osäker"
    return None


def personnyckel(kandidat: dict) -> tuple:
    return (" ".join(ord_i(kandidat["namn"])), re.sub(r"\s+", "", (kandidat.get("uppgift") or "").casefold()))


def koppla(namn: str, platser: list) -> dict:
    """platser: [{lista, plats, namn, uppgift, samtycke}] för partiets alla valsedlar.
    Svar: {"sakerhet": "säker"|"osäker", "platser": [(lista, plats), …]} eller
    {"sakerhet": None, "skal": "saknas"|"tvetydig"}."""
    sokt = ord_i(namn)
    for niva in ("säker", "osäker"):
        traffar = [p for p in platser if p["samtycke"] and steg(sokt, ord_i(p["namn"])) == niva]
        personer = {personnyckel(p) for p in traffar}
        if len(personer) > 1:
            return {"sakerhet": None, "skal": "tvetydig"}
        if traffar:
            return {"sakerhet": niva, "platser": [(p["lista"], p["plats"]) for p in traffar]}
    return {"sakerhet": None, "skal": "saknas"}
