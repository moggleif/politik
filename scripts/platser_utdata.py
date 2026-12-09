"""Sammanfattningen per år, nybörjarblocket och källorna i data-platser.json.

Hör till build_platser.py, vars docstring säger varför jämförelsen bara
täcker de program som har båda talen.
"""

from platser_elevtal import ELEVHUVUDMAN


def summa(program, ar, falt):
    return sum(p["varden"][ar][falt] for p in program)


def jamforelse(nationella, ar):
    """Beslut mot utfall över de program som har båda talen det året.

    Räknas över dem på båda sidorna. Ett program utan elevtal får alltså
    inte heller sina platser med: annars vore differensen delvis ett mått
    på vilka rader som fanns. Null de år elevtalen ännu inte publicerats.
    Antalet program följer med: det är inte självklart lika med
    antalProgram.
    """
    jamforbara = [p for p in nationella if p["varden"][ar]["borjade"] is not None]
    if not jamforbara:
        return None
    return {
        "antalProgram": len(jamforbara),
        "platser": summa(jamforbara, ar, "platser"),
        "borjade": summa(jamforbara, ar, "borjade"),
        "skillnad": summa(jamforbara, ar, "skillnad"),
    }


def arssumma(program, ar, elev_summor):
    """Summan ett år: hur många platser kommunen sätter totalt.

    De utbildningar som ligger utanför programserierna räknas för sig, så
    att totalen går att läsa både med och utan dem. `platserOvrigt` är
    null, inte noll: handlingarna från 2025 och framåt räknar inte upp
    utbildningarna utanför programmen, och att skriva noll vore att påstå
    att de lagts ned. `borjade` är Skolverkets summering, inte summan av
    programserierna: rapporten räknar också program som inte står i
    handlingen.
    """
    s = str(ar)
    nationella = [p for p in program if p["typ"] != "okant" and s in p["varden"]]
    ovriga = [p for p in program if p["typ"] == "okant" and s in p["varden"]]
    return {
        "ar": ar,
        "platser": summa(nationella, s, "platser"),
        "platserOvrigt": summa(ovriga, s, "platser") if ovriga else None,
        "antalProgram": len(nationella),
        "borjade": elev_summor.get(s, {}).get("nationella"),
        "jamforelse": jamforelse(nationella, s),
    }


ELEVKALLFALT = ("ar", "lasar", "rapportTitel", "kalla", "kallaUrl",
                "statistikUrl", "hamtad")


def nyborjare(elevar, elev_summor, elevargangar):
    """Nybörjarserien för sig, med sin egen årslista.

    Den är längre än platsserien och får inte tvinga in tomma år i
    platsdiagrammen. Null när det inte finns några elevtal alls.
    """
    if not elevar:
        return None
    return {
        "matt": "Antal elever i årskurs 1 den 15 oktober",
        "huvudman": ELEVHUVUDMAN,
        "ar": elevar,
        "sammanfattning": [
            dict(ar=a, **elev_summor.get(str(a), {})) for a in elevar
        ],
        "kallor": [{f: a[f] for f in ELEVKALLFALT} for a in elevargangar],
    }


def platskalla(a):
    """Ett utbudsbesluts källa, med kolumnen i nämndhandlingen om den finns."""
    return {
        "lasar": a["lasar"],
        "ar": a["antagningsar"],
        "status": a["status"],
        "form": a["form"],
        "kolumn": a.get("kolumnINamnden"),
        "namnd": a["namnd"],
        "mote": a["mote"],
        "paragraf": a["paragraf"],
        "diarienummer": a["diarienummer"],
        "arendenamn": a["arendenamn"],
        "beslut": a["beslut"],
        "not": a["not"],
        "handlingUrl": a["handlingUrl"],
        "protokollUrl": a["protokollUrl"],
        "lokalPdf": a["lokalPdf"],
        "hamtad": a["hamtad"],
    }
