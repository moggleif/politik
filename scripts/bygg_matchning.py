"""Föreslår vem som stod på vilken plats på valsedlarna 2010, 2014 och 2018,
där Valmyndigheten gallrat namnen. Det är FÖRSLAG med säkerhetsgrad, inte
fakta: inget här skrivs in i personfilerna förrän någon avgjort.

Idén i tre steg:

1. **Länka kandidaturer mellan valen.** Samma person står ofta på samma
   partis lista i två val i rad. Platserna 2010/2014/2018 har ålder (och
   2014/2018 ort och yrke), 2022/2026 har namn, ålder, ort och yrke. Ett par
   (plats i val t, plats i val t+1) får poäng för: ålder +4 år (±1 med
   avdrag), samma ort/yrke-ord, samma kön där båda är kända. Länken godtas
   bara om den är parets bästa åt båda håll (ömsesidig) och tydligt bättre
   än näst bästa. Länkarna ger spår: en person över flera val.
2. **Lägg på namn.** Ett spår som når 2022 eller 2026 får det namnet och
   går därmed bakåt till 2018, 2014 och 2010.
3. **Bekräfta mot protokollen.** Ett föreslaget namn kontrolleras mot de
   namn som står för partiet i kommunens protokoll för perioden: fullmäktiges
   närvarologg första mötet (2014, 2022), valbesluten och närvarolistorna.
   Finns namnet inte där är förslaget märkt `ej_i_protokoll`. För de 61
   valda 2014 används loggens namnlista dessutom som begränsning: de som
   inte fått namn av stegen ovan fördelas bland de loggade namn som inte
   redan är placerade, och bara det som då är entydigt (per parti, med ålder
   där den är känd) föreslås.

Träffsäkerheten mäts på 2022→2026, där namn finns i båda valen: samma
metod körs utan att titta på namnen, och förslagen jämförs med att namnet är
detsamma. Resultatet sparas i filen (`kalibrering`) och bestämmer vad
"stark" och "möjlig" betyder.

Koden är delad efter stegen: matchning_grund.py (normalisering och
uppslag), matchning_las.py (filerna), matchning_lankar.py (steg 1 och 2),
matchning_valda.py och matchning_logg.py (steg 3). Här byggs förslagen
ihop och skrivs.

Skriver data/matchning/forslag.json.
Körs: python3 scripts/bygg_matchning.py
"""

import json
import sys
from collections import Counter
from datetime import date

from matchning_las import DATA, las_kandidater, lasa_bestamda, protokollnamn
from matchning_lankar import bygg_spar, kalibrera, namnge
from matchning_logg import LOGGORDNING_KONTROLL
from matchning_valda import valda_val

UT = DATA / "matchning"

# Platser där ett föreslaget namn inte ska fryssas som kandidatur, med skälet.
UTESLUTNA = {
    ("S", 2018, 48): "Renée Sylvan är kvinna på S 9 både 2010 och 2014 (två oberoende förslag) men 2018 plats 48 är en man; "
                     "kön-kontrollen i kontrollera_matchning.py visade att 2018-länken är fel.",
    ("M", 2018, 18): "Ann-Helene Reimertz är den enda lediga ledamoten i loggen 2019-08-13, men ett sökutdrag "
                     "anger henne som ersättare (som rykte upp); hon har sannolikt inte stått på plats 18.",
}


BEKRAFTAD_STATUS = ("härledd ur fullmäktiges loggordning, verifierad mot kända namn; frusen enligt "
                    "uppdragsgivarens val 2026-11-08")


def tidigare_bekraftade() -> dict:
    """Additivt: tidigare bekräftade platser behålls."""
    fil = UT / "bekraftade.json"
    if not fil.exists():
        return {}
    return {(b["parti"], b["val"], b["plats"]): b
            for b in json.loads(fil.read_text(encoding="utf-8"))["platser"]}


def lagg_till_spar(poster: dict, namngivna: list, bara_ar) -> None:
    for sp in (sp for sp in namngivna if not sp["avvisad_av_protokoll"]):
        for pl in sp["platser"]:
            if pl["namn_i_kallan"] is None and (bara_ar is None or pl["val"] == bara_ar):
                poster.setdefault((sp["parti"], pl["val"], pl["plats"]), {
                    "parti": sp["parti"], "val": pl["val"], "plats": pl["plats"], "namn": sp["namn"],
                    "sakerhet": pl["sakerhet"], "grund": "spår"})


def bekraftad_vald(r: dict, ar: int) -> dict:
    post = {"parti": r["parti"], "val": ar, "plats": r["listplats"], "namn": r["namn_forslag"],
            "sakerhet": r["sakerhet"], "grund": r["grund"]}
    if r["grund"].startswith(("loggordning", "loggplats")):
        post["status"] = BEKRAFTAD_STATUS
    return post


def lagg_till_valda(poster: dict, valda: dict, bara_ar) -> None:
    for ar, rs in valda.items():
        if bara_ar is not None and ar != bara_ar:
            continue
        for r in rs:
            if r["namn_forslag"] and (r["parti"], ar, r["listplats"]) not in poster:
                poster[(r["parti"], ar, r["listplats"])] = bekraftad_vald(r, ar)


def skriv_bekraftade(namngivna: list, valda: dict, bara_ar: int | None = None) -> None:
    """Fryser nuvarande förslag som bekräftade (görs bara med --bekrafta, efter
    att uppdragsgivaren godkänt dem). Avvisade förslag tas inte med."""
    poster = tidigare_bekraftade()
    lagg_till_spar(poster, namngivna, bara_ar)
    lagg_till_valda(poster, valda, bara_ar)
    for k in UTESLUTNA:
        poster.pop(k, None)
    (UT / "bekraftade.json").write_text(json.dumps({
        "forklaring": "Namnförslag som uppdragsgivaren bekräftat (\"alla namn du har stämmer\", 2026-11-08). "
                      "Frysta: byggs inte om av bygg_matchning.py utan --bekrafta. Avvisade förslag ingår inte.",
        "bekraftat_av": "uppdragsgivaren", "bekraftat": "2026-11-08",
        "platser": [poster[k] for k in sorted(poster, key=lambda k: (k[0], k[1], k[2]))]},
        ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"Bekräftade: {len(poster)} platser (data/matchning/bekraftade.json)")


def alla_valda(namngivna: list, kand: dict) -> dict:
    """De valda 2010, 2014 och 2018. 2014 löses först: en länk som
    protokollet visat vara fel för 2014 smittar resten av spåret."""
    for sp in namngivna:
        sp["avvisad_av_protokoll"] = False
    valda = {2014: valda_val(2014, namngivna, kand)}
    avvisade = {(r["parti"], r["listplats"], r["avvisat_forslag"]) for r in valda[2014] if "avvisat_forslag" in r}
    for sp in namngivna:
        sp["avvisad_av_protokoll"] = any((sp["parti"], pl["plats"], sp["namn"]) in avvisade
                                         for pl in sp["platser"] if pl["val"] == 2014)
    valda[2010] = valda_val(2010, namngivna, kand)
    valda[2018] = valda_val(2018, namngivna, kand)
    return {ar: valda[ar] for ar in (2010, 2014, 2018)}


def statistik(namngivna: list) -> dict:
    """Antal namnförslag per val och säkerhet, för platser utan namn i källan."""
    stat = {}
    for sp in (sp for sp in namngivna if not sp["avvisad_av_protokoll"]):
        for pl in (pl for pl in sp["platser"] if pl["namn_i_kallan"] is None):
            g = pl["sakerhet"] if pl["sakerhet"] == "bestämd" else sp["sakerhet_bakat"]
            stat.setdefault(pl["val"], {}).setdefault(g, 0)
            stat[pl["val"]][g] += 1
    return stat


def rapportera(kal: dict, totalt: dict, stat: dict, valda: dict) -> None:
    print("Kalibrering 2022→2026:", json.dumps(kal, ensure_ascii=False))
    for ar in (2010, 2014, 2018):
        print(f"{ar}: {totalt[ar]} platser; med namnförslag {sum(stat.get(ar, {}).values())} {stat.get(ar, {})}")
    for ar, rs in valda.items():
        print(f"Valda {ar}: {sum(1 for r in rs if r['namn_forslag'])}/{len(rs)} med namnförslag",
              dict(Counter(r["grund"] for r in rs)))


def bekrafta_enligt_argumenten(namngivna: list, valda: dict) -> None:
    for arg in sys.argv[1:]:
        if arg == "--bekrafta":
            skriv_bekraftade(namngivna, valda)
        elif arg.startswith("--bekrafta="):
            skriv_bekraftade(namngivna, valda, int(arg.split("=")[1]))


def main() -> None:
    kand = las_kandidater()
    kal = kalibrera(kand)
    bestamda = lasa_bestamda(kand)
    namngivna = namnge(bygg_spar(kand), protokollnamn())
    valda = alla_valda(namngivna, kand)
    stat = statistik(namngivna)
    totalt = {ar: sum(len(v) for v in per.values()) for ar, per in kand.items()}
    rapportera(kal, totalt, stat, valda)
    UT.mkdir(parents=True, exist_ok=True)
    bekrafta_enligt_argumenten(namngivna, valda)
    (UT / "forslag.json").write_text(json.dumps({
        "byggd": date.today().isoformat(),
        "forklaring": "Förslag, inte fakta. Se scripts/bygg_matchning.py. Säkerhet: säker (namn i båda valen), stark, möjlig.",
        "kalibrering": kal, "loggordning_kontroll": {str(k): v for k, v in LOGGORDNING_KONTROLL.items()},
        "bestamda_platser": bestamda, "platser_totalt": totalt, "statistik_namnforslag": stat,
        "spar": [dict(sp) for sp in namngivna], "valda": {str(a): r for a, r in valda.items()}},
        ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
