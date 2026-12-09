"""Den gemensamma hämtningen för hämtskripten: en User-Agent, en tidsgräns
och omförsök med växande paus.

Omförsök görs vid 429 och 5xx – Valmyndigheten stryper med 429 när
belastningen är hög, och YouTube gör detsamma vid täta anrop – och när
kopplingen bryts eller tiden går ut, vilket händer vid hundratals anrop i
rad och mitt i Skolverkets svar. Andra HTTP-fel, som 404, är svar: de går
direkt till den som anropar, som avgör vad de betyder.

Där en sajt kräver något eget (rubriker, längre paus) är det ett argument.
Den som läser år för år använder `las_aret`: ett år som inte gick att
hämta skrivs ut och hoppas över, men bara vid nätfel – ett fel i
tolkningen stoppar körningen.
"""

import json
import ssl
import time
import urllib.error
import urllib.request

ANVANDARAGENT = "kungsbacka-i-siffror/1.0"
TIDSGRANS = 300
FORSOK = 4
OMFORSOK_HTTP = {429, 500, 502, 503, 504}
NATFEL = (urllib.error.URLError, ConnectionError, TimeoutError)

oppna = urllib.request.urlopen
vanta = time.sleep


def ska_forsoka_igen(fel: Exception) -> bool:
    if isinstance(fel, urllib.error.HTTPError):
        return fel.code in OMFORSOK_HTTP
    return True


def begar(req: urllib.request.Request, paus: float = 2) -> bytes:
    """Svaret på `req`. Efter försök n väntar den paus · 2ⁿ sekunder."""
    for n in range(FORSOK):
        try:
            with oppna(req, timeout=TIDSGRANS, context=ssl.create_default_context()) as svar:
                return svar.read()
        except NATFEL as fel:
            if n == FORSOK - 1 or not ska_forsoka_igen(fel):
                raise
            vantetid = paus * 2 ** n
            print(f"  {fel} för {req.full_url}, väntar {vantetid:g} s …")
            vanta(vantetid)
    raise AssertionError("oåtkomlig")


def hamta(url: str, rubriker: dict | None = None, paus: float = 2) -> bytes:
    return begar(urllib.request.Request(
        url, headers={"User-Agent": ANVANDARAGENT, **(rubriker or {})}), paus)


def hamta_text(url: str, rubriker: dict | None = None, paus: float = 2) -> str:
    return hamta(url, rubriker, paus).decode("utf-8-sig")


def hamta_json(url: str):
    return json.loads(hamta_text(url))


def posta(url: str, kropp: dict):
    req = urllib.request.Request(
        url, data=json.dumps(kropp).encode("utf-8"), method="POST",
        headers={"User-Agent": ANVANDARAGENT, "Content-Type": "application/json"})
    return json.loads(begar(req).decode("utf-8-sig"))


def las_aret(ar: int, las):
    """`las(ar)`, eller None med en rad om varför: nätfel eller inga rader."""
    try:
        data = las(ar)
    except NATFEL as fel:
        print(f"  {ar}: kunde inte hämta ({fel})")
        return None
    if data is None:
        print(f"  {ar}: inga rader – året verkar inte publicerat ännu")
    return data


def las_aren(aren, las):
    """(år, data) för de år i `aren` som gick att läsa; de andra får sin
    rad från las_aret."""
    for ar in aren:
        data = las_aret(ar, las)
        if data is not None:
            yield ar, data
