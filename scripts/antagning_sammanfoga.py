"""Sammanfogningen i extrahera_antagning.py: rapportens två sorteringar
slås ihop, tal som inte stämmer flaggas och rader som delats av en
sidbrytning tas bort."""

from antagning_rader import kod, tal
from pdftabell import fet


def matning(poang, medel, fetmarkering: bool) -> dict:
    return {
        "antagningspoang": tal(poang),
        "antagningspoangKod": kod(poang),
        "medelmeritvarde": tal(medel),
        # Fetstilen finns bara i de nyare rapporterna. I de äldre går
        # samma sak att läsa ur koden 1) (alla behöriga antagna), så
        # fältet lämnas tomt i stället för att gissa.
        "utanLedigaPlatser": fet(poang) if fetmarkering else None,
    }


def komplettera(gammal: dict, ny: dict) -> list:
    """Fyller gammal med nya fält och ger [(fält, gammalt, nytt)] där de
    skiljer sig."""
    avvikande = []
    for falt in ny:
        if gammal[falt] is None:
            gammal[falt] = ny[falt]
        elif ny[falt] is not None and ny[falt] != gammal[falt]:
            avvikande.append((falt, gammal[falt], ny[falt]))
    return avvikande


def ar_fragment(sammanslaget: dict, nyckel: tuple) -> bool:
    """Ett namn som bryts mot en radlinje ger en extra rad med avhugget
    namn ("… - Svetsteknik," eller "… - Bageri") och sidfotstext i
    talkolumnerna. Den fullständiga raden finns i rapportens andra
    sortering. Tre kännetecken måste stämma samtidigt, så att en riktig
    utbildning vars namn råkar vara ett prefix av en annan inte tas bort:

      * namnet är ett äkta prefix av ett annat namn på samma skola
      * brottet ligger vid en ordgräns (nästa tecken är blanksteg eller
        komma) – annars är det två skilda namn
      * raden saknar egna mätvärden; det som står i talkolumnerna kommer
        från sidfoten och blir aldrig ett tal
    """
    post = sammanslaget[nyckel]
    if post["antagningspoang"] is not None or post["medelmeritvarde"] is not None:
        return False
    skola, utbildning = nyckel
    return any(s2 == skola and u2 != utbildning and u2.startswith(utbildning)
               and u2[len(utbildning):len(utbildning) + 1] in (" ", ",")
               for s2, u2 in sammanslaget)


def sammanfoga(rader, fetmarkering: bool):
    """Slår ihop rapportens två sorteringar och flaggar tal som inte stämmer."""
    sammanslaget, avvikande = {}, []
    for skola, utbildning, poang, medel in rader:
        ny = matning(poang, medel, fetmarkering)
        gammal = sammanslaget.setdefault((skola, utbildning), ny)
        if gammal is not ny:
            avvikande += [(skola, utbildning, *a) for a in komplettera(gammal, ny)]
    for nyckel in [n for n in sammanslaget if ar_fragment(sammanslaget, n)]:
        del sammanslaget[nyckel]
    return sammanslaget, avvikande
