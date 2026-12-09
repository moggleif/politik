#!/usr/bin/env python3
"""Bygger docs/data-rodalinjer.json: riksdagspartiernas röda linjer i
regeringsfrågan, som en matris över två frågor.

Läser:
  data/rodalinjer/besked.json   (skrivs för hand, ett besked per rad)

Skriver:
  docs/data-rodalinjer.json

**Två frågor, åtta partier.** Varje parti får för varje annat parti ett
svar på vardera frågan:

  regera      Kan partiet sitta i samma regering som det andra?
  samarbeta   Kan partiet rösta ja till och stödja en regering som
              innehåller det andra? Det är bara vad partiet *gör* vid
              regeringsomröstningen som räknas, inte om det förhandlar
              eller pratar med det andra partiet. SD:s stöd 2022–2026 till
              en regering av M, KD och L är exemplet på ett ja.

**Tre svar:** `ja`, `nej` och `oklart`. Ett `ja` eller `nej` finns bara
där en källa säger det för just den frågan och just det partiet. Allt som
inte har ett besked i filen blir `oklart` – partiet har inte sagt något vi
funnit, eller har hållit frågan öppen. Det är inte samma sak som ett nej,
och sidan ritar det därför som ett eget läge. Ett `oklart` kan ändå ha ett
besked i filen, med en källa som visar *varför* det är oklart.

**Inget härleds.** Att ett parti vill sitta i regering med ett annat
räknas inte om till ett svar på samarbetsfrågan, och att S utesluter
samarbete med SD räknas inte om till något om V. Varje ja och nej bär sina
egna källor. Partierna lägger inte samma betydelse i "samarbeta", och
sidan använder bara den som står ovan.

Bygget stannar hellre än sparar något som inte går ihop: okänt parti eller
fråga, ett parti som svarar om sig självt, två besked för samma ruta, ett
ja eller nej utan källa, en källa som inte finns eller inte används, en
källa utan adress, och ett parti som svarat ja på att regera med ett annat
men nej på att samarbeta med det (de två svaren motsäger då varandra).

Kontrollerna och de partier och frågor som får förekomma ligger i
rodalinjer_kontroll.py.

Körs:  python3 scripts/build_rodalinjer.py
"""

from itertools import product
from pathlib import Path

from filer import lasa_json, skriv_json
from rodalinjer_kontroll import FRAGEKODER, FRAGOR, KODER, PARTIER, SVAR, kontrollera

ROT = Path(__file__).resolve().parent.parent
IN = ROT / "data" / "rodalinjer" / "besked.json"
UT = ROT / "docs" / "data-rodalinjer.json"


def las_indata():
    return lasa_json(IN)


def rutor():
    """Varje fråga, parti och annat parti, i matrisens ordning."""
    return [(p, om, f) for f, p, om in product(FRAGEKODER, KODER, KODER)
            if p != om]


def cell(ruta, b, nummer):
    """En ruta i matrisen. Källorna numreras i den ordning de först används
    i matrisen, så att sidans fotnoter går 1, 2, 3 …
    """
    ks = list(b["kallor"]) if b else []
    for k in ks:
        nummer.setdefault(k, len(nummer) + 1)
    p, om, f = ruta
    return {
        "parti": p, "om": om, "fraga": f,
        "svar": b["svar"] if b else "oklart",
        "kallor": [nummer[k] for k in ks],
        "not": b["not"] if b and b.get("not") else None,
    }


def rakna(celler):
    raknare = {f: {s: 0 for s in SVAR} for f in FRAGEKODER}
    for c in celler:
        raknare[c["fraga"]][c["svar"]] += 1
    return raknare


def kallposter(kallor, nummer):
    falt = ("rubrik", "utgivare", "url", "datum", "anmarkning")
    return [{"nr": nummer[k], **{f: kallor[k][f] for f in falt}}
            for k in sorted(nummer, key=nummer.get)]


def bygg(indata):
    kallor, sedda = kontrollera(indata)
    nummer = {}
    celler = [cell(r, sedda.get(r), nummer) for r in rutor()]
    return {
        "hamtad": indata["hamtad"],
        "lage": indata["lage"],
        "partier": [{"kod": k, "kort": a, "namn": n} for k, a, n in PARTIER],
        "fragor": [{"id": i, "rubrik": r, "fraga": t} for i, r, t in FRAGOR],
        "celler": celler,
        "antal": rakna(celler),
        "kallor": kallposter(kallor, nummer),
    }


def main():
    ut = bygg(las_indata())
    skriv_json(UT, ut)
    a = ut["antal"]
    print(f"Skrev {UT.relative_to(ROT)}: " + "; ".join(
        f"{f}: {a[f]['ja']} ja, {a[f]['nej']} nej, {a[f]['oklart']} oklart" for f in a))


if __name__ == "__main__":
    main()
