#!/usr/bin/env python3
"""Bygger docs/data-platser.json: platser per program och läsår.

Nämnden för Gymnasium & Arbetsmarknad fastställer varje höst hur många
platser Kungsbackas två kommunala gymnasieskolor erbjuder på varje
program inför nästa läsår. Talen läses ur nämndhandlingarna med
extrahera_utbud.py och ligger i data/utbud/.

Tre val styr hur serierna byggs, och alla tre står också på metodsidan:

**Året är antagningsåret**, alltså läsårets första år: beslutet i oktober
2025 gäller läsåret 2026/2027 och hamnar på 2026, samma år som GR:s
antagning till det läsåret. Då går platserna att lägga bredvid
meritvärdena år för år.

**Serien följer programmet, inte skolan.** Kommunen flyttar program
mellan sina skolor, och en serie per skola skulle brytas av en
organisationsförändring i stället för av att utbildningen ändrats. Samma
princip som på meritvärdes- och slutbetygssidorna.

**Platserna summeras över skolorna.** Låg programmet på båda skolorna
samma år blir seriens värde summan. Det är ett avsteg från
meritvärdessidan, som i stället håller isär skolorna – men två
antagningspoäng går inte att slå ihop, medan platser är additiva. Summan
är det tal som svarar på frågan hur många som kan söka programmet i
Kungsbacka. Vilka skolor som ingår följer med varje år.

**Platserna paras med hur många som började.** Skolverkets rapport
*Antal elever, per program* (data/gymnasieelever/, hämtad av
hamta_gymnasieelever.py) har kolumnen "Antal elever skolår 1": eleverna
som gick första året på programmet den 15 oktober. Huvudmannatypen
Kommunal är just Aranäsgymnasiet och Elof Lindälvs gymnasium, alltså
precis de skolor nämndens utbudsbeslut gäller, och läsåret märks med
samma år som platserna. Talen läggs därför rakt bredvid platserna, år
för år.

De två serierna är olika långa, och det är inte ett fel som ska döljas:
platserna finns från 2024, eleverna från 2011. Nybörjartalen får därför
ett eget block med en egen årslista, medan de år som finns i båda också
läggs in bredvid platserna. Sista platsåret saknar elevtal tills
Skolverket publicerar läsåret, vilket sker våren efter.

**Bara de nationella programmen får nybörjartal.** På
introduktionsprogrammen är skolår 1 ingen årskurs – de redovisar i
praktiken hela elevgruppen där – och den anpassade gymnasieskolan är en
annan skolform som rapporten inte täcker. Lärlingsutbildningen ligger
inbakad i respektive program och har ingen egen rad. De tre
utbildningarna utanför programserierna står därför kvar utan nybörjartal,
och det är riktigare än att para dem med ett tal som betyder något annat.

**Skillnaden räknas fram, med sin varning intill.** De år som har både
ett utbudsbeslut och räknade elever får `skillnad` = började − platser,
per program, och en `jamforelse` i sammanfattningen med samma subtraktion
på totalerna. Talen mäter inte samma sak: platserna är ett beslut fattat
hösten innan, eleverna är en räkning gjord den 15 oktober läsåret därpå,
och mellan dem ligger ansökan, antagningen, omvalen och avhoppen.
Skillnaden är alltså inte "outnyttjade platser" utan avståndet mellan
plan och utfall, och sidan skriver ut det.

**Jämförelsen täcker bara de program som har båda talen.** Totalerna i
`jamforelse` summeras över samma programlista på båda sidorna – ett
program utan elevtal det året får inte räknas med bland platserna och
sedan saknas bland eleverna, för då vore differensen ett artefakt av
vilka rader som fanns.

Stegen ligger i egna moduler: namntolkningen i platser_namn.py,
nybörjartalen i platser_elevtal.py, serierna per program i
platser_serier.py och summan per år, nybörjarblocket och källorna i
platser_utdata.py.

Körs:  python3 scripts/build_platser.py
"""

import json
import pathlib
import sys

from platser_elevtal import elevtal
from platser_serier import programserier
from platser_utdata import arssumma, nyborjare, platskalla
from program import SKOLOR

ROT = pathlib.Path(__file__).resolve().parent.parent
KALLA = ROT / "data" / "utbud"
ELEVKALLA = ROT / "data" / "gymnasieelever"
UT = ROT / "docs" / "data-platser.json"


def las_argangar():
    argangar = []
    for fil in sorted(KALLA.glob("utbud_*.json")):
        with open(fil, encoding="utf-8") as f:
            argangar.append(json.load(f))
    if not argangar:
        sys.exit(f"Hittade inga årgångar i {KALLA}")
    return sorted(argangar, key=lambda a: a["antagningsar"])


def las_elevargangar():
    """Skolverkets elevtal, ett läsår per fil. Saknas de är det inte ett fel.

    Hämtningen är ett eget steg (hamta_gymnasieelever.py), och sidan ska
    gå att bygga utan den – då blir nybörjardelen tom i stället för att
    bygget stannar.
    """
    argangar = []
    for fil in sorted(ELEVKALLA.glob("gymnasieelever_*.json")):
        with open(fil, encoding="utf-8") as f:
            argangar.append(json.load(f))
    return sorted(argangar, key=lambda a: a["ar"])


def bygg(argangar, elevargangar=None):
    """Hela data-platser.json, och de utbildningsnamn som inte gick att tolka.

    Stegen: elevtalen per program, serierna per program, summan per år och
    till sist utdatat med källorna.
    """
    elevargangar = elevargangar or []
    elev_per_program, elev_summor, elevar = elevtal(elevargangar)
    program, okanda = programserier(argangar, elev_per_program)
    ar_lista = [a["antagningsar"] for a in argangar]
    return {
        "kommun": "Kungsbacka",
        "serie": "Platser på gymnasieprogrammen",
        "ar": ar_lista,
        "skolor": [s["kort"] for s in SKOLOR],
        "program": program,
        "sammanfattning": [arssumma(program, ar, elev_summor) for ar in ar_lista],
        "borjade": nyborjare(elevar, elev_summor, elevargangar),
        "kallor": [platskalla(a) for a in argangar],
    }, okanda


def main() -> None:
    argangar = las_argangar()
    elevargangar = las_elevargangar()
    data, okanda = bygg(argangar, elevargangar)
    for namn in sorted(okanda):
        print(f"# VARNING: okänt program: {namn}", file=sys.stderr)
    with open(UT, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=1)
    borjade = data["borjade"]
    print(f"{UT.relative_to(ROT)}: {len(data['program'])} program, "
          f"{len(data['ar'])} platsår ({data['ar'][0]}–{data['ar'][-1]}), "
          + (f"{len(borjade['ar'])} elevår "
             f"({borjade['ar'][0]}–{borjade['ar'][-1]})"
             if borjade else "inga elevår"))


if __name__ == "__main__":
    main()
