#!/usr/bin/env python3
"""Bygger docs/data-fullmaktige.json: kommunfullmäktiges inspelade möten.

Läser:
  data/fullmaktige/kommunsidan.json   (från hamta_fullmaktige.py)
  data/fullmaktige/screen9.json
  data/fullmaktige/youtube.json

Skriver:
  docs/data-fullmaktige.json

**Ett möte per datum.** Mötets datum är det som står i inspelningens
titel ("Kommunfullmäktige 11 augusti 2026"), och det som står i länken
på kommunens sida (årsrubriken plus "11 augusti"). Inspelningarna på
Screen9 och på YouTube förs till mötet med samma datum. Möten 2024 finns
på båda ställena och får därför två inspelningar.

Tre avvikelser mellan källorna redovisas i stället för att rättas:

  - En länk på kommunens sida som leder till en inspelning med ett annat
    datum i titeln. Mötet i länktexten står då kvar, men utan inspelning,
    och inspelningen förs till sitt eget datum.
  - En YouTube-video vars sändningsdatum ("Streamades live 8 feb. 2022")
    inte är datumet i titeln. Titelns datum gäller; sändningsdatumet
    följer med och visas.
  - Spellistan anger fler videor än den visar – en dold eller privat
    video räknas i YouTubes tal men går inte att se.

**Mötets längd** är inspelningens längd. Har mötet två inspelningar
används Screen9:s, eftersom det är den kommunen själv länkar till i dag;
YouTube-längden redovisas ändå vid sidan av. Längden är hela sändningen,
inklusive ajourneringar som sänts, och säger inget om hur länge själva
sammanträdet pågick.

**Ärenden och inlägg** kommer ur Screen9:s kapitelmarkeringar. Nivå 0 är
ett ärende på dagordningen, nivå 1 ett inlägg inom det. Ett inlägg har
formen "Namn (Parti)", med tillägget " - Replik" eller
" - Ordningsfråga" när det är något annat än ett anförande.
Partibeteckningen skrivs som i källan: "KB" och "Kbabo" slås inte ihop,
eftersom det vore en gissning. Ett inlägg utan beteckning inom parentes
räknas för sig, som "utan partibeteckning". Markeringarna finns bara för
sändningarna från 2025 och framåt.

**Visningarna** gäller bara YouTube: Screen9 visar inga visningstal
publikt. Talet är en ögonblicksbild från hämtningen och växer så länge
videon ligger uppe, så äldre videor har haft längre tid på sig.

Stegen ligger i egna moduler: datumen i fullmaktige_datum.py, mötena
per källa i fullmaktige_moten.py, årssummorna i fullmaktige_ar.py och
ärendena och inläggen per parti i fullmaktige_inlagg.py.

Körs:  python3 scripts/build_fullmaktige.py
"""

from pathlib import Path

from filer import lasa_json, skriv_json
from fullmaktige_ar import ar_for_ar
from fullmaktige_inlagg import partier
from fullmaktige_moten import Moten, las_kommunlankar, las_screen9, las_youtube

ROT = Path(__file__).resolve().parent.parent
DATA = ROT / "data" / "fullmaktige"
UT = ROT / "docs" / "data-fullmaktige.json"


def moten_per_datum(kommunsidan: dict, screen9: dict, youtube: dict) -> Moten:
    """De tre källorna förda till mötet med samma datum."""
    moten = Moten()
    per_url = las_screen9(moten, screen9)
    las_kommunlankar(moten, kommunsidan, per_url)
    las_youtube(moten, youtube)
    return moten


def bygg(kommunsidan: dict, screen9: dict, youtube: dict) -> dict:
    """Hela data-fullmaktige.json.

    Stegen: mötena per datum ur varje källa, årssummorna och inläggen per
    parti.
    """
    moten = moten_per_datum(kommunsidan, screen9, youtube)
    lista = moten.lista()
    return {
        "kallor": {
            "kommunsida": kommunsidan["url"],
            "spellista": youtube["spellista"],
        },
        "hamtad": {
            "kommunsidan": kommunsidan["hamtad"],
            "screen9": screen9["hamtad"],
            "youtube": youtube["hamtad"],
        },
        "youtubeAngivet": youtube["antalEnligtSpellistan"],
        "youtubeSynliga": len(youtube["videor"]),
        "moten": lista,
        "ar": ar_for_ar(lista),
        "partier": partier(screen9["sandningar"]),
        "anmarkningar": sorted(moten.anmarkningar, key=lambda x: x["datum"]),
    }


def las(namn: str) -> dict:
    return lasa_json(DATA / namn)


def las_indata() -> tuple[dict, dict, dict]:
    return las("kommunsidan.json"), las("screen9.json"), las("youtube.json")


def main():
    ut = bygg(*las_indata())
    skriv_json(UT, ut)
    inspelade = sum(1 for m in ut["moten"] if m["sekunder"] is not None)
    print(f"Skrev {UT.relative_to(ROT)}: {len(ut['moten'])} möten, {inspelade} inspelade, "
          f"{len(ut['anmarkningar'])} anmärkningar")


if __name__ == "__main__":
    main()
