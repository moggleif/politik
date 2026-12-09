#!/usr/bin/env python3
"""Bygger docs/data-feriejobb.json: kommunens feriejobb år för år – hur
många som sökte, hur många som fick ett jobb och hur många platser
verksamheterna anmälde – och vad feriearbetarna svarade i enkäten.

Läser:
  data/feriejobb/uppgifter.json   (skrivs för hand, en uppgift per rad)
  data/kolada/invanare_15_16.json  (från hamta_kolada.py --del invanare)

Skriver:
  docs/data-feriejobb.json

**Varje tal är ett citat.** En uppgift är ett år, ett mått, ett tal och
den mening ur nämndens handlingar där talet står, ordagrant. Bygget
kontrollerar att talet finns i meningen. Ett tal som är en summa av två
tal i texten (2026: "200 samt 24 extra platser") har sina delar
utskrivna, och då ska varje del stå i meningen och summan stämma.

**Källorna kan säga olika.** Samma år och mått kan ha uppgifter ur flera
handlingar – delårsrapporten, årsredovisningen, kvalitetsberättelsen och
protokollet återger ofta samma tal. När de inte är samma tal väljer
bygget inget av dem: året får ett lägsta och ett högsta värde, båda talen
visas med sina källor, och sidan ritar spannet mellan dem i stället för
en punkt. Ett tal som ingen källa gett blir aldrig ritat.

**Tre mått, så som källorna skriver dem.** "Sökande" är i texterna
omväxlande ungdomar som "fullföljde sin ansökan", "ansökte" och "sökte";
de räknas som samma mått men kan vara räknade på olika sätt. "Tillsatta"
är jobb som tillsattes, ungdomar som anställdes, matchades eller
placerades. "Anmälda platser" är de platser verksamheterna erbjöd, som
kan vara fler än de jobb som tillsattes. Ett år utan uppgift är `null`.

Enkäten är nämndens egen: medelvärden på en skala 1–5, en källa per år.

**Övriga sommarjobb.** Feriejobben är inte alla jobb kommunen har för
unga på sommaren. Nämnden för Vård & Omsorg anställer också 17-åringar,
gymnasieelever i riktade lovjobb och sommarvikarier, och är den enda
förvaltning vars handlingar redovisar hur många. Grupperna och deras
ålder står i indatat, ålder med citat där handlingen anger den. Varje
tal är ett citat på samma sätt som feriejobben; för vikarierna kan en
uppgift också ha hur många verksamheterna beställde (`behov`) och hur
många som bara anmält sig tillgängliga (`tillganglighet`), och de talen
ska stå i samma citat. Grupperna räknas inte ihop med feriejobben eller
med varandra: de mäts på olika sätt och vid olika tidpunkter, vilket en
`anmarkning` på uppgiften säger där det behövs. En grupp har en uppgift
per år.

**Hur många som kunde söka.** Nämndens handlingar säger vem som får
söka – elever i årskurs 1 på gymnasiet, folkbokförda i Kungsbacka –
men inte hur många de är. Sidan visar i stället årskullen ur Kolada
(N01832, SCB:s folkmängd): de som är folkbokförda i kommunen den 31
december året före sommaren och då är 15 år. Det är de som går första året när
sommaren kommer, om de följt skolan i sin årskull. Talet är en
uppskattning åt båda håll: några i årskullen går inte i gymnasiet eller
går i en annan årskurs, och några ettor är födda ett annat år. Samma sätt
ger 17-åringarna som Vård & Omsorg anställer: 16 år den 31 december året
före (N01833), alltså 17 under sommaren. Ett år som Kolada ännu inte har
är `null`.

**Noter.** Det som står kring ett tal – att 75 tackade nej, att platserna
budgeterades till 200, att 24 av platserna gick till Kultur & Fritid –
följer med som en kort not på året och måttet, med sin källa och sitt
citat. Varje tal i noten ska stå i citatet. Noten är en återgivning av
handlingen, inget eget omdöme.

**Var feriearbetarna jobbade.** Några förvaltningar skriver i sina
egna delårsrapporter och årsredovisningar hur många feriearbetare de tog
emot. De talen visas förvaltning för förvaltning och år för år, men
räknas aldrig ihop: de flesta förvaltningar anger inget, och en
förvaltning som inte nämns har inte haft noll. Ett tal som handlingen
anger ungefärligt ("ett femtiotal") märks `ungefar`.

**Tal med bokstäver.** Handlingarna skriver små tal som ord ("fyra
feriearbetare"). Kontrollen att ett tal står i sitt citat godtar därför
också talordet för 1–12.

**2023 i initiativet.** Initiativet om feriejobb (GA 2024-04-17) anger
419 sökande och 321 erbjudna platser för 2023, medan kvalitetsberättelsen
anger 310 sökande. Båda står kvar som olika uppgifter för året.

Bygget stannar hellre än sparar något som inte går ihop: okänt mått eller
okänd källa, ett tal som inte står i sitt citat, delar som inte summerar
till talet, en källa som ger två tal för samma år och mått, en källa som
inte används, enkätvärden utanför skalan eller för okända frågor, och en
sommarjobbsgrupp som är okänd eller har två uppgifter för samma år, en
not med ett tal som inte står i citatet och en förvaltning med två tal
samma år. Kontrollerna står i feriejobb_kontroll.py och
feriejobb_kontroll_sommarjobb.py, utdatans delar i feriejobb_delar.py.

Körs:  python3 scripts/build_feriejobb.py
"""

from pathlib import Path

from feriejobb_delar import (
    MATT,
    MATTKODER,
    Noter,
    Numrering,
    arsspann,
    bygg_forvaltningar,
    enkat,
    kallista,
    sommarjobb,
    varden,
)
from feriejobb_kontroll import (
    kontrollera_enkat,
    kontrollera_forvaltningar,
    kontrollera_kallor,
    kontrollera_noter,
    kontrollera_uppgifter,
)
from feriejobb_kontroll_sommarjobb import kontrollera_sommarjobb
from filer import lasa_json, skriv_json

ROT = Path(__file__).resolve().parent.parent
IN = ROT / "data" / "feriejobb" / "uppgifter.json"
UT = ROT / "docs" / "data-feriejobb.json"
KOLADA = ROT / "data" / "kolada" / "invanare_15_16.json"


def las_indata():
    return lasa_json(IN)


def anvanda_kallor(indata) -> set:
    sj = indata["sommarjobb"]
    return ({u["kalla"] for u in indata["uppgifter"]}
            | {a["kalla"] for a in indata["enkat"]["ar"]}
            | {u["kalla"] for u in sj["uppgifter"]}
            | {n["kalla"] for n in indata["noter"]}
            | {u["kalla"] for u in indata["forvaltningar"]}
            | {g["alder_kalla"] for g in sj["grupper"] if g["alder_kalla"]})


def kontrollera(indata):
    """Alla kontroller av indata; ger källorna per id."""
    kallor = kontrollera_kallor(indata["kallor"])
    kontrollera_uppgifter(indata["uppgifter"], kallor)
    kontrollera_enkat(indata["enkat"], kallor)
    kontrollera_sommarjobb(indata["sommarjobb"], kallor)
    kontrollera_noter(indata["noter"], kallor)
    kontrollera_forvaltningar(indata["forvaltningar"], kallor)
    anvanda = anvanda_kallor(indata)
    for k in kallor:
        if k not in anvanda:
            raise SystemExit(f"Källan {k} används inte")
    return kallor


def matt_noter(indata, ar, nr) -> Noter:
    noter = Noter(indata["noter"], nr)
    for a in ar:
        for m in MATTKODER:
            noter.lagg_till(m, a)
    return noter


def bygg(indata):
    """Hela data-feriejobb.json utom årskullarna.

    Delarna byggs i sidans läsordning, eftersom källorna numreras i den
    ordning de först används: talen år för år och mått för mått, noterna,
    enkäten, sommarjobben grupp för grupp och förvaltningarna.
    """
    kallor = kontrollera(indata)
    ar = arsspann(indata["uppgifter"])
    numrering = Numrering()
    nr = numrering.nr
    arsvarden = varden(indata["uppgifter"], ar, nr)
    noter = matt_noter(indata, ar, nr)
    enkaten = enkat(indata["enkat"], noter, nr)
    sommaren = sommarjobb(indata["sommarjobb"], nr)
    forvaltningar = bygg_forvaltningar(indata["forvaltningar"], nr)
    return {
        "hamtad": indata["hamtad"],
        "ar": ar,
        "matt": [{"id": i, "namn": n, "forklaring": f} for i, n, f in MATT],
        "varden": arsvarden,
        "noter": noter.per_matt,
        "enkat": enkaten,
        "sommarjobb": sommaren,
        "forvaltningar": forvaltningar,
        "kallor": kallista(numrering.nummer, kallor),
    }


# Kolada-nyckeltalet för åldern den 31 december året före sommaren
ARSKULLAR = [("feriejobb", "N01832"), ("sjuttonaringar", "N01833")]
KOMMUNKOD = "1384"


def arskullar(kolada, ar):
    serier = {n["kolada"]: n["omraden"][KOMMUNKOD] for n in kolada["nyckeltal"]}

    def antal(nyckeltal, a):
        v = serier[nyckeltal].get(str(a - 1))
        return None if v is None else int(v)

    return {
        "matt": kolada["matt"], "kalla": kolada["kalla"], "kallaUrl": kolada["kallaUrl"],
        "hamtad": kolada["hamtad"],
        "varden": {namn: {str(a): antal(n, a) for a in ar} for namn, n in ARSKULLAR},
    }


def las_kolada():
    return lasa_json(KOLADA)


def bygg_fil(indata, kolada):
    ut = bygg(indata)
    ut["arskullar"] = arskullar(kolada, ut["ar"])
    return ut


def main():
    ut = bygg_fil(las_indata(), las_kolada())
    skriv_json(UT, ut)
    olika = sum(1 for m in ut["varden"].values() for v in m.values() if v and v["olika"])
    print(f"Skrev {UT.relative_to(ROT)}: {ut['ar'][0]}–{ut['ar'][-1]}, "
          f"{len(ut['kallor'])} källor, {olika} år där källorna anger olika tal")


if __name__ == "__main__":
    main()
