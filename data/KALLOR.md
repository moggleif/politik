# Källor och insamlingsstatus

Den här filen dokumenterar var varje siffra kommer ifrån, vad som är hittat
och vad som återstår.

## Status

| Del | Status |
|---|---|
| Statisk hemsida (`docs/`) | Klar |
| Skript (`scripts/`) | Klara och körda |
| Faktisk folkmängd 2000–2025 (SCB), totalt samt 0–15 och 16–19 år | Klar |
| Prognoser 2015–2026, samtliga tolv årgångar | Klara |
| Varberg: faktisk folkmängd 2000–2025 (SCB), totalt samt 0–15 och 16–18 år | Klar |
| Varberg: prognoser 2017–2026, nio årgångar (2022 saknas) | Klara, se avsnittet om Varberg |
| Meritvärden 2017 och 2019–2026 (GR) | Klara, 2018 saknas |
| Slutbetyg 2014–2025 (Skolverket) | Klara, samtliga läsår |
| Kursbetyg per program 2014–2026, Kungsbacka och riket (Skolverket) | Klara, samtliga läsår |
| Ämnesbetyg åk 9, 2013–2025 (Skolverket) | Klara, samtliga läsår |
| Årskurs 9 per skolenhet, 2017–2026 (Skolverket) | Klara, samtliga läsår |
| Grundskolans kostnader 1998–2025, Kungsbacka och riket (Kolada) | Klara |
| Grundskolans kostnader 2002–2024, Kungsbacka (Skolverket, kontrollkälla) | Klara |
| Konsumentprisindex 1980–2025, fastställda årsmedeltal (SCB) | Klart |
| Avvikelse från referenskostnaden 1998–2025, budgetandel 2010–2025 (Kolada) | Klara |
| Invånare 15 och 16 år 1998–2025 (Kolada, N01832 och N01833) | Klara |
| BNP 2000–2024 och rikets folkmängd (SCB) | Klart |
| Förtidsröster 2010, 2014, 2018 och 2022 (Valmyndigheten) | Klara, historiska |
| Ångerröster 2018 och 2022, riket (Valmyndigheten) | Klara, avskrivna |
| Förtidsröster 2026 (Valmyndigheten) | Hämtas automatiskt två gånger om dagen t.o.m. 16 september 2026 |
| Röstberättigade 2022 och 2026 (Valmyndigheten) | Klara |
| Kommunfullmäktiges inspelade möten 2022–2026 (kommunen, Screen9, YouTube) | Klara, hämtas om för hand |
| Kandidatlistor till kommunfullmäktige 2022 och 2026 (Valmyndighetens valpresentation) | Klara, `data/kandidater/`. 2010, 2014 och 2018 saknas: samma adress ger 404, listorna måste hämtas ur annan källa |
| Valbeslut i fullmäktige, decembermötena 2014, 2022 och 2026 (arkivet Kungsbacka kommun) | Klara, `data/uppdrag/kf_val_<datum>.json`. 2018 och 2010 saknas, se Luckor |
| Förtroendevalda och uppdrag, nuläget (kommunens register Troman) | Hämtat 2026-11-08, `data/uppdrag/`. Bara nuläget; se "Luckor" i avsnittet Kandidater och uppdrag |

Prognosdelen bygger på tolv prognosårgångar (2015–2026) och ger 54
jämförelsepunkter mot faktiskt utfall. Meritvärdesdelen bygger på nio
årgångar av GR:s slutantagning, slutbetygsdelen på tolv läsår ur
Skolverkets statistik.

**Kommunbudgeten är nyckeln till de äldre årgångarna.** Varje års
kommunbudget innehåller ett avsnitt med den årets befolkningsprognos som
åldersfördelad tabell – rubriken är "Befolkningsprognos" i de nyare och
"Befolkningsförändringar" i de äldre. Kommunbudget år N innehåller
prognosen gjord år N−1. Det gör att årgångar vars fristående rapport är
raderad ändå går att återskapa.

## Faktisk folkmängd (SCB)

Hämtas med `python3 scripts/hamta_scb.py` ur två av SCB:s tabeller:

- 2000–2024: `BefolkningNy` via det äldre doris-API:t
- 2025: `TAB5557` via PxWeb API 2.0 (SCB lägger de senaste åren i egna tabeller)

Tabellen i Statistikdatabasen:
<https://www.statistikdatabasen.scb.se/pxweb/sv/ssd/START__BE__BE0101__BE0101A/BefolkningNy/>

Siffrorna är dubbelkontrollerade mot kommunens egna årsredovisningar, som
anger exakt samma folkmängd (2021: 85 301, 2022: 85 801, 2023: 85 653,
2024: 85 792, 2025: 86 332).

Två åldersgrupper hämtas vid sidan av totalen, båda summerade ur SCB:s
ettårsklasser: **16–19 år** (gymnasieåldern) och **0–15 år** (förskole- och
grundskoleåldern). 0–15 hämtas medvetet som en enda grupp och bryts inte ned
på förskole-, låg-, mellan- och högstadieålder.

Sidan `barn-och-unga.html` bygger enbart på det här utfallet. Den innehåller
inga prognossiffror alls, och ett test i `tests/` stämmer av att ordet
"prognos" inte förekommer någonstans i dess datafil.

## Förtidsröster (Valmyndigheten)

Hämtas med `python3 scripts/hamta_fortidsroster.py` (2026) och
`--ar <år>` (de historiska) till `data/fortidsroster/mottagna_<år>.csv`,
orörda. Filerna täcker hela landet: en rad per röstningslokal (2 621–3 346
beroende på år) i alla 290 kommuner, plus en SUMMA-rad för riket utan
lokal-id, som bygget sorterar bort. Länskoderna är de vanliga 01–25
(21 län); inga utlandsrader förekommer. Bygget ger en fil per kommun,
län och rike.

| Val | Fil | Format |
|---|---|---|
| 2026 | <https://data.val.se/filer/val2026/rostmottagning/mottagna-fortidsroster-val2026.csv> | UTF-8 med BOM, LF, rubriker `2026-08-26` … `2026-09-13`, `TOTAL` |
| 2022 | <https://data.val.se/filer/val2022/rostmottagning/fortidsroster.csv> | Latin-1, enbart CR som radbrytning, rubriker `2022-08-24 00:00:00` … |
| 2018, 2014, 2010 | `https://historik.val.se/val/val<år>/rostmottagning/fortidsrostning/mottagna_fortidsroster.skv` | Latin-1, LF, rubriker `lan;län;kom;kommun;lokalid;lokal;<datum>…;Totalt` |

Alla har kolumnerna `LÄNSKOD;LÄN;KOMMUNKOD;KOMMUN;LOKALID;LOKAL` följt
av en kolumn per dag och sist `TOTAL`. Länsnamnen skrivs "Halland" i
2026 års fil och "Hallands län" i de äldre; bygget använder den
fullständiga formen, eftersom den korta krockar med kommunerna
Stockholm, Uppsala, Gotland, Kalmar, Jönköping och Örebro i adressen
`?omrade=`. Håbo och Habo får länet efter sig av samma skäl. Kungsbacka
är länskod 13 och kommunkod 84 alla åren; lokal-id:na är däremot olika serier (`1384xxx`
2026, `1000086xx` 2022) och lokalerna matchas därför aldrig mellan åren.
2026 års fil listar 26 lokaler, 2022 års 24. Filen för 2026 uppdateras
kl. 06 och 14 varje dag under förtidsröstningen, och Valmyndigheten
anger att siffrorna är preliminära och kan justeras fram till den 16
september 2026. Filerna hittades via val.se:s sidor
[Rådata val 2026](https://www.val.se/valresultat-och-statistik/statistik-och-data/radata-val-2026)
och [Rådata från val 2002–2022](https://www.val.se/valresultat-och-statistik/statistik-och-data/radata-fran-val-2002-2022).

Dagar som ännu inte inträffat står som 0 i 2026 års fil. Dagens egen
siffra är ofullständig fram till nästa morgons uppdatering. Båda filerna
har en kolumn för valdagen: förtidsröster får lämnas även då.

**Röstberättigade** hämtas med `python3 scripts/hamta_rostberattigade.py`
till `data/fortidsroster/rostberattigade.json`, ur två Excel-filer på
val.se som läses med standardbiblioteket:

- 2026: *Antal röstberättigade per valdistrikt och valtyp, 14 augusti
  2026* (kvalifikationsdagen), 6 312 valdistrikt. Summeras per kommun,
  län och rike. Kungsbacka: 66 505 röstberättigade i riksdagsvalet,
  67 149 i kommun- och regionvalen, 68 696 i minst ett val, 46
  valdistrikt. Riket: 8 046 725 i riksdagsvalet. Gotland saknar
  regionval (kommunen är också region) och har tom cell i den kolumnen.
- 2022: *Röster per distrikt, slutligt antal röster inklusive totalt
  valdeltagande, riksdagsvalet 2022*. Antalet röstberättigade upprepas på
  varje partirad och summeras därför per distrikt; uppsamlingsdistrikten
  (0 röstberättigade) räknas inte som valdistrikt. Kungsbacka: 64 298,
  riket 7 775 390. Röstlängden fastställs på kvalifikationsdagen (12
  augusti 2022), så talet är detsamma som under förtidsröstningen.

Alla fem valen har 19 dagar från onsdagen 18 dagar före valdagen till
och med valdagen, så "dagar kvar"-skalan är densamma. Länken till de
äldre filerna finns under respektive år på val.se:s rådatasida, som
hänvisar till valpresentationerna på historik.val.se.

**Ångerröster** (förtidsröstare som röstat igen i sin vallokal på
valdagen) publicerar Valmyndigheten bara för hela landet. Ur
erfarenhetsrapporten från valen 2022 (2023-02-15, dnr VAL-686, avsnittet
intill tabell 15): 7 626 personer 2022, 0,12 % av alla röstande, mot
10 193 (0,16 %) 2018; mottagna förtidsröster i riket 3 135 775 respektive
2 918 072. Avskrivet till `data/fortidsroster/angerroster.json`.

Andelen på sidan räknas mot röstberättigade i riksdagsvalet, som finns
för båda åren. Förtidsröster får lämnas i vilken kommun som helst, så
andelen är ungefärlig: den räknar röster mottagna i Kungsbackas lokaler,
inte Kungsbackabors röster.

## Valresultat per valdistrikt, tre val (Valmyndigheten)

Samma valdistrikt röstar i tre val samma dag, och sidan visar ett i taget.
Hämtas med `python3 scripts/hamta_valresultat.py` till
`data/kommunval/<år>.json`, `data/regionval/<år>.json` och
`data/riksdagsval/<år>.json`, och byggs till `docs/data-kommunval.json`,
`docs/data-regionval.json` och `docs/data-riksdagsval.json` med
`python3 scripts/bygg_valresultat.py`. Femton filer i fem format &ndash;
tre val gånger fem valår:

**Kommunfullmäktige**

| Val | Fil | Format |
|---|---|---|
| 2010 | <https://historik.val.se/val/val2010/statistik/slutligt_valresultat_valdistrikt_K_antal.skv> | skv, Latin-1, semikolon, en kolumn per parti (1,9&nbsp;MB) |
| 2014 | <https://historik.val.se/val/val2014/statistik/2014_kommunval_per_valdistrikt.skv> | skv, Latin-1, semikolon, kolumnparen `M tal`/`M proc` (4,2&nbsp;MB) |
| 2018 | <https://historik.val.se/val/val2018/statistik/2018_K_per_valdistrikt.xlsx> | xlsx, bladet `K antal`, en kolumn per parti (5,9&nbsp;MB) |
| 2022 | <https://www.val.se/download/18.162047b519a91d0533118f4e/1764337121617/roster-per-distrikt-slutligt-antal-roster-inklusive-totalt-valdeltagande-kommunval-2022.xlsx> | xlsx, bladet `roster_KF`, en rad per distrikt och parti (20,4&nbsp;MB) |
| 2026 | `https://resultat.val.se/resultatfiler/val2026/<gren>/kf/Val_2026_<räkning>_1384_KF.zip` | zip med JSON, en fil per kommun (22&nbsp;kB) |

**Regionfullmäktige** (landstingsval till och med 2018)

| Val | Fil | Format |
|---|---|---|
| 2010 | <https://historik.val.se/val/val2010/statistik/slutligt_valresultat_valdistrikt_L.skv> | skv, Latin-1, semikolon, kolumnparen `M tal`/`M proc` (1,4&nbsp;MB) |
| 2014 | <https://historik.val.se/val/val2014/statistik/2014_landstingsval_per_valdistrikt.skv> | skv, Latin-1, semikolon, kolumnpar (1,5&nbsp;MB) |
| 2018 | <https://historik.val.se/val/val2018/statistik/2018_L_per_valdistrikt.xlsx> | xlsx, bladet `L antal`, en kolumn per parti (2,8&nbsp;MB) |
| 2022 | <https://www.val.se/download/18.162047b519a91d0533118f4d/1764336772618/roster-per-distrikt-slutligt-antal-roster-inklusive-totalt-valdeltagande-regionval-2022.xlsx> | xlsx, bladet `roster_RF`, en rad per distrikt och parti (14,3&nbsp;MB) |
| 2026 | `https://resultat.val.se/resultatfiler/val2026/<gren>/rf/Val_2026_<räkning>_13_RF.zip` | zip med JSON, en fil per län (81&nbsp;kB) |

**Riksdagen**

| Val | Fil | Format |
|---|---|---|
| 2010 | <https://historik.val.se/val/val2010/statistik/slutligt_valresultat_valdistrikt_R.skv> | skv, Latin-1, semikolon, kolumnpar, `OVR`/`BL` i stället för `ÖVR`/`BLANK` (1,0&nbsp;MB) |
| 2014 | <https://historik.val.se/val/val2014/statistik/2014_riksdagsval_per_valdistrikt.skv> | skv, Latin-1, semikolon, kolumnpar, egen valkretskolumn (1,1&nbsp;MB) |
| 2018 | <https://historik.val.se/val/val2018/statistik/2018_R_per_valdistrikt.xlsx> | xlsx, bladet `R antal`, en kolumn per parti (2,1&nbsp;MB) |
| 2022 | <https://www.val.se/download/18.162047b519a91d0533118f4b/1764336897948/Roster-per-distrikt-slutligt-antal-roster-inklusive-totalt-valdeltagande-riksdagsvalet-2022.xlsx> | xlsx, bladet `roster_RD`, en rad per distrikt och parti (15,9&nbsp;MB) |
| 2026 | `https://resultat.val.se/resultatfiler/val2026/<gren>/rd/Val_2026_<räkning>_00_RD.zip` | zip med JSON, en enda fil för hela riket, 6&nbsp;626 valdistrikt (2,1&nbsp;MB) |

Filerna hittades via val.se:s sidor
[Rådata från val 2002–2022](https://www.val.se/valresultat-och-statistik/statistik-och-data/radata-fran-val-2002-2022)
och [Rådata val 2026](https://www.val.se/valresultat-och-statistik/statistik-och-data/radata-val-2026).
Formatet för 2026 beskrivs i
[Teknisk beskrivning av resultatfiler](https://www.val.se/valresultat-och-statistik/statistik-och-data/teknisk-beskrivning-av-resultatfiler).

**Bara Kungsbackas rader sparas.** Det är ett avsteg från hur
förtidsrösterna hanteras, där Valmyndighetens rikstäckande filer ligger
orörda i `data/` &ndash; de är små. Här är riksfilerna tillsammans över
100&nbsp;MB, och innehåller Kungsbackas dryga fyrtio rader per val.
Skriptet strömmar därför riksfilen i minnet och sparar bara Kungsbackas
rader, ordagrant som de står i källan och utan några framräknade tal. För
att det ändå ska gå att räkna efter sparas exakt vilken fil och vilket
blad raderna kommer ur, plus `raderIKallan` &ndash; antalet rader hela
källan hade. Byts källan ut mot en annan märks det där.

Varje år kontrolleras dessutom mot sig självt innan det sparas: summan av
partiernas röster ska bli källans egen siffra för giltiga röster, och
giltiga plus blanka plus ogiltiga ska bli antalet röstande. Stämmer det
inte avbryts hämtningen. Giltiga röster i Kungsbacka:

| Val | 2010 | 2014 | 2018 | 2022 |
|---|---|---|---|---|
| Kommunfullmäktige | 48&nbsp;313 | 51&nbsp;812 | 55&nbsp;589 | 56&nbsp;949 |
| Regionfullmäktige | 47&nbsp;712 | 51&nbsp;304 | 55&nbsp;000 | 56&nbsp;537 |
| Riksdagen | 49&nbsp;187 | 52&nbsp;386 | 56&nbsp;049 | 57&nbsp;603 |

**Två fällor i filerna.**

1. *Tomma celler i xlsx.* Tomma celler skrivs inte ut i xlsx-filens XML.
   I 2018 års fil saknar kommuner med en enda valkrets både `VALKRETSKOD`
   och `VALKRETSNAMN` &ndash; och Kungsbacka är en sådan. Läses cellerna i
   den ordning de står glider varenda partikolumn två steg åt vänster, och
   felet är tyst: siffror på fel parti. `val.las_blad` läser därför
   cellreferensen `r="D5"` och placerar cellen efter den.
2. *Röstberättigade i två betydelser.* Kommunvalets röstberättigade i
   Kungsbacka 2022 är 65&nbsp;237, riksdagsvalets 64&nbsp;298. Det är den
   senare som ligger i `data/fortidsroster/rostberattigade.json`. Talen
   ska inte blandas: i kommunvalet röstar också folkbokförda utan svenskt
   medborgarskap.

**Riksdagsvalets filer skriver några kolumner kortare** än de två andra
valens: `OVR` i stället för `ÖVR` och `BL` i stället för `BLANK` (2010 och
2014). 2014 års riksdagsfil har dessutom en valkretskolumn som
landstingsvalets fil saknar, så kolumnerna ligger två steg åt höger. Var
varje kolumn står ligger i tabellen `KALLOR` i `valhamtning_kallor.py`, en
post per val och år; läsarna själva är tre, en per format.

**Partierna** skrivs olika: förkortning 2010, 2014 och 2018
(`M`, `FP`, `Kbabo`), hela partibeteckningen 2022
(`Liberalerna (tidigare Folkpartiet)`), och både förkortning, beteckning
och partikod 2026. Förkortningarna visar sig vara sig lika hela vägen,
också de lokala &ndash; `Kbabo` står för Kungsbackaborna i alla fem valen
&ndash; så förkortningen är kanonisk nyckel och beteckningarna översätts
dit i `scripts/val.py`. Folkpartiet bytte namn till Liberalerna 2015;
det är samma parti och redovisas som en serie. Ett parti som inte går att
tolka läggs i `ÖVR`, men bara om det är försumbart: går det över 0,5&nbsp;%
av de giltiga rösterna avbryter hämtningen i stället, för då har källan
bytt skrivsätt på något som spelar roll.

**Tröskel på 3&nbsp;%.** `bygg_valresultat.py` redovisar ett parti för sig
om det någon gång i de fem valen nått över 3&nbsp;% av de giltiga rösterna
i hela kommunen. **Tröskeln gäller de tre valen tillsammans**, inte ett i
taget: når ett parti över den i något av valen redovisas det för sig i
alla tre. Nio partier klarar den &ndash; M, S, SD, C, L, KD, MP,
Kungsbackaborna och V. Vänsterpartiet ligger närmast kanten
(3,29&nbsp;% i kommunvalet 2022 och 3,02&nbsp;% 2026). De som inte klarar
det läggs i `ÖVR` tillsammans med källornas egen ÖVR-post, så att summan
av partierna fortfarande blir antalet giltiga röster &ndash; det
kontrolleras av ett test. Utan tröskeln blir sidans partilista tjugonio
namn, varav tjugo har en handfull röster.

Att tröskeln räknas på valen tillsammans och inte på ett i taget gör två
saker. Partilistan blir densamma i de tre valen, så ett byte av val inte
också byter parti. Och sidans diagram över hur ett parti gått i de tre
valen &ndash; som gäller de partier som ställer upp i alla tre, i
Kungsbacka de åtta riksdagspartierna &ndash; kan avgöra vilka partier som
hör hemma där på rätt grund: *ställde partiet upp i alla tre valen?*, inte
*var det stort nog i vart och ett?* **Kungsbackaborna** visar varför. De
ställde upp i regionvalet 2010&ndash;2022 (2,26, 1,88, 1,82 och
1,26&nbsp;%) men nådde aldrig tre procent där, och till riksdagen ställer
de inte upp alls. Med en tröskel per val hade de legat i `ÖVR` i
regionvalet, och sidan hade sagt att partiet saknades där &ndash; vilket
är fel.

**Ett parti utan röster ett valår får `null`, inte 0.** Valmyndigheten
redovisar bara partier som fick röster, så noll röster i *hela kommunen*
betyder att partiet inte stod på den valsedeln. Kungsbackaborna ställde
upp i regionvalet till och med 2022 men inte 2026, och en kurva som föll
till noll hade sett ut som ett sammanbrott i stället för ett parti som
inte var med. Noll röster i ett enskilt *valdistrikt* är däremot en
riktig nolla, så länge partiet fick röster någon annanstans i kommunen.
Restposten `ÖVR` undantas: den är ingen rad på en valsedel, och ett år
utan övriga röster betyder att inga röster föll utanför.

Tröskeln mäts på kommunen, inte på enskilda valdistrikt. Ett enda parti
under tröskeln har någon gång gått över den i ett distrikt: **Din Förening
fick 4,3&nbsp;% i Fjärås Södra 2010** (kommunen: 1,26&nbsp;%). Näst störst
bland de bortvikta är SPI Välfärden med 2,92&nbsp;% i Tingberget 2010.
Samtliga partiers röster ligger kvar oavkortat i
`data/<valets mapp>/<år>.json`; det är bara de byggda
`docs/data-*.json` som viker ihop dem.

**Valdistrikten ritas om mellan valen**, och det är den verkliga gränsen
för hur långt bakåt en trend går att läsa &ndash; inte tillgången på data.
Kungsbacka hade 41 valdistrikt 2010, 43 år 2018 och 46 i dag.
Valmyndigheten publicerar själv sin bedömning av vilka distrikt som går
att jämföra, och den bedömningen används &ndash; aldrig distriktets namn.
Den hör till distrikten och inte till valet, och ligger därför för sig i
`data/valdistrikt/jamforbarhet.json`, gemensam för de tre valen. Att den
verkligen säger samma sak i alla tre kontrolleras hellre än antas: de två
övergångar som räknas fram ur resultatfilerna (2010&rarr;2014 och
2022&rarr;2026) jämförs mellan valen, och skiljer de sig avbryts
hämtningen. Detsamma gäller härkomsten i
`data/valdistrikt/harkomst.json`, som är ren geografi.

| Övergång | Källa | Jämförbara |
|---|---|---|
| 2010 &rarr; 2014 | Ingen fil finns. Hämtskriptet kontrollerar i stället att varje distrikt har samma kod *och* samma namn båda åren | 41 av 41 |
| 2014 &rarr; 2018 | <https://historik.val.se/val/val2018/statistik/mappning_2014_2018.zip> &ndash; viktad mappning (`13840102` delas 62/38) plus `vd-indelning-2018.skv` med `O`/`M`/`S`/`N` | 39 av 43 |
| 2018 &rarr; 2022 | <https://www.val.se/download/18.162047b519a91d0533119148/1666857349837/jamforelser-2018-och-2022-valdistrikt-och-uppsamlingsdistrikt-v2.xlsx> | 35 av 46 |
| 2022 &rarr; 2026 | Ligger inbyggd i 2026 års JSON, som `valdistriktskodForegaendeVal` och `statusJamforelse` | 46 av 46 |

Bedömningen är strängare än namnen antyder. Elva distrikt underkänns
mellan 2018 och 2022, och sju av dem heter precis likadant båda åren
(Vallda Bröndome, Frillesås Landsbygd, Ölmevalla Östra, Ölmanäs, Åsa
Centrum, Gottskär, Vässingö/Röda Holme). Hade distrikten matchats på namn
skulle sidan ha ritat en obruten kurva tvärs över en distriktsändring.

Valdistriktskoden är åtta siffror &ndash; länskod, kommunkod och
distriktsnummer &ndash; men skrivs olika: 2010 nollutfyllt (`0301`), 2014
och 2018 utan nollor (`201`, `101`), 2022 och 2026 som hela koden med ett
inledande blanksteg 2022. Koden i sig är stabil i Kungsbacka: alla 41
distrikt 2010 finns kvar med samma kod 2014, 41 av dem 2018, och
koderna 2022 och 2026 är identiska. Två distrikt bytte bara namn mellan
2022 och 2026 (Västra Onsala &rarr; Onsala Västra, Södra Onsala &rarr;
Onsala Södra). Ett distrikt, Kolla (`13840108`), fanns 2018 och delades
sedan i Kolla Norra och Kolla Södra; det redovisas inte som egen rad på
sidan men ingår i kommunens siffror.

**2026 är preliminärt.** Hämtskriptet läser
`https://resultat.val.se/resultatfiler/val2026/index.md5` och tar den
slutliga räkningen (`./s/…`) om den finns *och* omfattar Kungsbackas alla
valdistrikt, annars den preliminära (`./p/…`). Det senare ledet behövs:
riksdagsvalets slutliga fil täcker hela riket och publiceras så fort det
första distriktet i landet är räknat, så den fanns med i indexet redan
dagen efter valet med 15 av 6&nbsp;626 distrikt räknade &ndash; en fil som
säger mindre om Kungsbacka än den preliminära gör. Den preliminära räkningen innehåller bara rapportpartier
&ndash; de partier som väntas kunna ta mandat &ndash; och de sent inkomna
förtidsrösterna och brevrösterna, som räknas på onsdagen efter valdagen,
är inte med. Antalet röster är därför för lågt och andelarna kan ändras.
Vilken räkning som ligger i filen står i `rakningstillfalle`, och sidan
skriver ut det. Bytet till den slutliga räkningen sker inte av sig självt:
kör om `hamta_valresultat.py` och `bygg_valresultat.py` när räkningen är
fastställd.

**Äldre val än 2010** finns, men togs inte med. Per valdistrikt går valen
att få tillbaka till 2006, då i ett fjärde format (en XML-fil per kommun,
`https://historik.val.se/val/val2006/slutlig/xml/slutresultat_1384K.xml`).
2002 och tidigare finns inte som rådata per valdistrikt hos
Valmyndigheten &ndash; bara som webbsidor på riks- och länsnivå.

**Valgeografin**, alltså valdistriktens gränser som kartfiler, finns för
alla fem valen på samma sidor (`valdistrikt-<län>-<år>.zip`). Ingen karta
ritas i dag; filerna är noterade här för den som vill lägga till en.

## Prognosrapporterna

Alla tolv årgångar finns som lokala kopior i `docs/rapporter/` och är
inlästa till `data/prognoser/`. Varje JSON-fil anger originallänk,
arkivlänk och sidhänvisning. Årgångarna är sorterade efter det år
prognosen gjordes.

| Prognosår | Källa | Hittad var |
|---|---|---|
| 2015 | Kommunbudget 2016 | Wayback |
| 2016 | Kommunbudget 2017–2019 | Wayback |
| 2017 | Kommunbudget 2018 | Wayback |
| 2018 | Kommunbudget 2019 | Wayback |
| 2019 | Kommunbudget 2020 (KS-handling) | Wayback |
| 2020 | Kommunbudget 2021 | Wayback |
| 2021 | Befolkningsprognos 2021–2050 (Sweco) | Wayback |
| 2022 | Befolkningsprognos 2022–2050 | Wayback |
| 2023 | Kommunbudget 2024 | Kommunens webbplats, aktuell fil |
| 2024 | Befolkningsprognos 2024–2033 | Wayback |
| 2025 | Befolkningsprognos 2025–2034 | Wayback (ögonblicksbild 2026-01-05) |
| 2026 | Befolkningsprognos 2026–2035 | Kommunens webbplats, aktuell fil |

Två slags källor används. De fristående prognosrapporterna läses med
`scripts/extrahera_prognos.py`, kommunbudgetarna med
`scripts/extrahera_budget.py`.

### Kvalitetskontroll

Varje källa inleder sin tabell med föregående års **utfall**. De raderna
rensas bort ur prognosserierna, och de kontrolleras mot SCB vid
inläsningen. Samtliga stämde exakt – för både total folkmängd och
åldersgruppen 16–19 – vilket bekräftar att rätt rad lästs av och att
gränsen mellan utfall och prognos dragits rätt.

**Korskontroll budget mot fristående rapport:** Kommunbudget 2025 och den
fristående *Befolkningsprognos 2024–2033* redovisar samma prognos, med som
mest en persons skillnad per år (2033: 94 064 i båda, samma siffra som
underlaget till bostadsförsörjningsplanen anger). De två källtyperna
bekräftar alltså varandra.

### Att tänka på vid hämtning

**Kommunen skriver över filerna.** Samma URL-nod återanvänds när en ny
årgång publiceras, så äldre versioner finns bara i Wayback. Sökningen som
hittade dem:

```bash
curl -g "https://web.archive.org/cdx/search/cdx?url=kungsbacka.se&matchType=domain\
&fl=timestamp,original&collapse=urlkey&filter=urlkey:.*befolkning.*&limit=1000"
```

Hämta sedan varje träff med `https://web.archive.org/web/<timestamp>id_/<url>`.

**Wayback-fällan:** varje dokument har flera arkivkopior, och de kapas
ibland tyst vid 1 MiB. För budgetarna gäller att kopiorna från september
2020 är obrukbara medan de från mars 2022 är kompletta. Kontrollera alltid
att filen slutar med `%%EOF` innan du litar på den – annars får du en halv
tabell utan att märka det. Wayback bryter också anslutningen ofta, så kör
med omförsök.

**Prognoshorisonten växer över tid.** Kommunbudget 2016 redovisar fyra år
framåt, 2018–2019 åtta år, och från 2020 elva–tolv år. De äldsta
årgångarna ger därför färre jämförelsepunkter, och budgettabellerna är ett
tunnare underlag än de fristående rapporterna.

**Producent:** 2015 års prognos är enligt Kommunbudget 2016 framtagen av
kommunstyrelsens förvaltning i februari 2015, och 2016 års av
kommunledningskontoret i april 2016 – alltså internt. Först 2021 anlitades
konsult (Sweco). Det förklarar varför inga fristående rapporter
publicerades före hösten 2020: prognosen var ett internt planeringsunderlag
som redovisades i budgeten.

## Åldersgruppen 16–19 år (gymnasieåldern)

Utfallet hämtas från samma SCB-tabell, summerat över ettårsklasserna
16, 17, 18 och 19. Prognossiffrorna kommer ur tabellen "Antal per
åldersgrupp" i varje rapports bilaga – inte ur tabellerna i löptexten,
som i 2026 års rapport ger något andra tal. Bilagetabellen har en egen
årsrubrik och dess kolumner summerar till totalprognosen.

**2021 års rapport ingår inte.** Sweco redovisar där åldersgruppen
16–18 år i stället för 16–19, vilket inte går att jämföra rakt av.

Kontroll mot SCB av rapporternas utfallsrader:

| Rapport | Utfallsår | Rapporten | SCB |
|---|---|---|---|
| 2022 | 2021 | 4 749 | 4 749 |
| 2024 | 2023 | 4 971 | 4 971 |
| 2025 | 2024 | 5 011 | 5 011 |
| 2026 | 2025 | 5 046 | 5 043 |

De tre första stämmer exakt. 2026 års rapport avviker med tre personer,
troligen genom avrundning vid summering av delområden. Sidan använder
genomgående SCB som facit.

## Årgångar som saknas – och varför

Efter en genomsökning av Wayback, kommunens webbplats, nämndhandlingar och
regionala källor är bilden den här:

### 2015–2019: kommunen publicerade sannolikt ingen prognosrapport

Wayback-ögonblicksbilder av befolkningssidan från januari 2015 till augusti
2020 länkar **enbart** faktabladen "Kungsbacka FAKTA / BARN / i siffror"
(2014–2019). Ingen prognosfil förekommer. Den första prognosfilen dyker upp
i oktober 2020. Det handlar alltså inte om att rapporterna tagits bort –
de verkar aldrig ha legat på webben. Eventuella prognossiffror för de åren
finns i så fall i faktabladen eller i budgetunderlag.

### 2020 och 2023: filerna är identifierade men raderade

Båda är utpekade med exakt filnamn i arkiverade versioner av kommunens
sidor, men filerna finns varken kvar live eller i Wayback:

| År | Filnamn | Period | Publicerad |
|---|---|---|---|
| 2020 | `befolkningsprognos-2020-2029.xlsx` | 2020–2029 | hösten 2020 |
| 2023 | `Befolkningsprognos Kungsbacka 2023-2032.pdf` | 2023–2032 | ca 2023-09-22 |

2023 års fil låg på
`https://kungsbacka.se/download/18.605f308f18a930360c4166c8/1695374703094/Befolkningsprognos%20Kungsbacka%202023-2032.pdf`
(ger 404 i dag). Belägg för att den funnits: Wayback-kopior av
befolkningsstatistiksidan från 2023-12-09 och 2024-06-12 länkar den, medan
kopian från 2023-06-09 fortfarande länkar 2022 års rapport.

### Så kan de hämtas

Kommunen har ett **öppet webbdiarium**, `ciceronsok.kungsbacka.se`
(ärenden från och med 2019-11-27), med anslagstavla och e-arkiv på
`ciceronanslagstavla.kungsbacka.se` respektive `arkiv.kungsbacka.se`.
Befolkningsprognosen ingår som bilaga till ärendet "Underlag till
kommunbudget". Relevanta diarienummer:

- **KS 2022-00723** – underlag kommunbudget 2024, bör innehålla 2023 års prognos
- **KS 2023-00686** – underlag kommunbudget 2025
- **KS 2025-00785** – underlag kommunbudget 2027

Diarietjänsterna nås inte från den här utvecklingsmiljön, men fungerar i en
vanlig webbläsare. Alternativt går filerna att begära ut som allmän handling
(`kommunarkivet@kungsbacka.se`) – ange de exakta filnamnen ovan.

Nämndsidorna listar bara omkring två år bakåt, och 2023 års kallelser och
handlingar ger 404 live. Deras URL:er går dock att återvinna ur
Wayback-kopior av nämndsidorna (t.ex. 2023-12-02 för kommunstyrelsen).

### Övriga källor som undersökts utan resultat

| Källa | Utfall |
|---|---|
| Göteborgsregionen (GR) | Publicerar bara utfall, inga kommunvisa prognoser |
| Region Halland | Statistik via Shiny-app och Power BI, inga årgångsvisa PDF:er; politikerportalens träffar rör inte Kungsbacka |
| Sweco / Statisticon | Inga ytterligare årgångar publicerade |
| Kommunens sökfunktion | Serverrenderad på `/om-webbplatsen/sok?query=…&startAtHit=…`; 28 träffar på "befolkningsprognos", men bara den senaste rapporten finns kvar |
| Wayback, dokumentmappar | 56 filer under `fakta-om-kommunen`, 78 under `for-fortroendevalda`, 1 886 under `moten-handlingar-och-protokoll` – inga fler prognoser |
| Kommunbudgetunderlag | Bara mappen för budget 2023 är arkiverad; från budget 2024 flyttades underlagen till diariet |
| Mynewsdesk | Pressmeddelandena länkar till sidan, inte till PDF:erna |

### En mellanversion värd att känna till

`2.-uppdaterad-befolkningsprognos-2021-2030-.pdf` (bilaga till
kommunbudgetunderlag 2023, arkiverad 2022-03-19) är en presentation där
2021 års prognos reviderats under våren 2022. Den redovisar folkmängd
**96 897 år 2030**, mot 98 017 i 2021 års rapport och 95 497 i 2022 års.
Siffrorna finns bara som bilder, och eftersom den ligger mellan två
årgångar vi redan har är den inte inlagd som en egen prognosserie.

## Varberg

Sidorna om Varberg (`varberg-befolkningsprognos.html`,
`varberg-gymnasiealdern.html`, `varberg-barn-och-unga.html`) är byggda med
samma skript och samma beräkningar som Kungsbackas. Två saker skiljer:

- **Gymnasieåldern är 16–18 år, inte 16–19.** Varbergs prognoser delar in
  ungdomarna i 16–18 och 19–24 år (budgettabellerna 2017–2021 såväl som
  Swecos rapporter 2023–2026), så 16–19 går inte att läsa ut ur dem.
  SCB-utfallet hämtas därför för 16–18 år (`hamta_scb.py --kommun varberg`
  läser gymnasiegruppen ur `KOMMUNER`), och kohortframskrivningen skriver
  fram 16–18-åringar. Sidan `varberg-barn-och-unga.html` jämför av samma
  skäl 0–15 med 16–18 år.
- **Budgettabellerna redovisar bara ett urval år.** Varbergs kommunbudgetar
  2018–2022 innehåller en tabell "Folkmängd, totalprognos" med prognosens
  första år och några "utblicksår" (t.ex. 2018, 2023, 2025, 2030, 2032),
  inte varje år. De årgångarna ger färre jämförelsepunkter och ritas
  streckade med punkter i diagrammen; linjen mellan punkterna är dragen
  rakt och är inga prognosvärden.

### Faktisk folkmängd

`python3 scripts/hamta_scb.py --kommun varberg` hämtar regionkod 1383 ur
samma två SCB-tabeller som Kungsbacka och skriver
`data/scb/folkmangd_varberg.json`. Kontroll mot kommunens egna uppgifter:
Varbergs webbplats anger 69 070 invånare 2024 (stämmer) och 69 462 för
2025, medan SCB:s tabell (uppdaterad 2026-02-24) ger 69 460 – två
personers skillnad, som SCB:s efterjusteringar förklarar. Sidorna använder
genomgående SCB som facit.

### Prognosrapporterna

Filerna ligger i `data/prognoser/varberg/`, de lokala kopiorna i
`docs/rapporter/varberg-*.pdf`.

| Prognosår | Källa | Redovisade år | Hittad var |
|---|---|---|---|
| 2017 | Budget 2018 (sid 18), "Folkmängd, totalprognos 2017-2030" | 2017, 2020, 2025 (2030 utesluten, se nedan) | Wayback |
| 2018 | Budget 2019 (sid 17), "Folkmängd, totalprognos 2018-2032" | 2018, 2023, 2025, 2030, 2032 | Wayback |
| 2019 | Budget 2020 (sid 19), "Folkmängd, totalprognos 2019-2033" | 2019, 2024, 2030, 2033 | Kommunens webbplats, aktuell fil (10 MB) |
| 2020 | Budget 2021 (sid 22), "Folkmängd, totalprognos 2020-2034" | 2025, 2030, 2034 | Kommunens webbplats, aktuell fil |
| 2021 | Budget 2022 (sid 22), "Folkmängd, totalprognos 2021-2036" | 2026, 2031, 2036 | Kommunens webbplats, aktuell fil |
| 2022 | *Varberg befolkningsprognos 2022–2037* (Sweco) | – | **Saknas**, se nedan |
| 2023 | *Varberg befolkningsprognos 2023–2038* (Sweco, 2023-04-06) | 2023–2038 | Wayback |
| 2024 | *Varberg befolkningsprognos 2024–2039* (Sweco, 2024-04-09) | 2024–2039 | Wayback |
| 2025 | *Varberg befolkningsprognos 2025–2040* (Sweco, 2025-04-09) | 2025–2040 | Kommunens webbplats, aktuell fil |
| 2026 | *Befolkningsprognos 2026–2041* (Sweco, 2026-04-22) | 2026–2041 | Kommunens webbplats (sidan Budget), aktuell fil |

**Totalprognosen** i Swecos rapporter tas ur tabellen "Demografiska
komponenter" i tabellbilagan, som har folkmängden för varje prognosår.
Tabellen "Folkmängd: planeringsåldersklasser" redovisar bara vissa år
(t.ex. 2025–2031, 2035 och 2040) och används för **16–18 år**; därför har
åldersgruppen luckor även i Sweco-årgångarna. Årsvärdena i "Demografiska
komponenter" stämmer med planeringsåldersklassernas summarad i de år båda
har, och med de årsvisa totaler kommunen själv trycker i Budget 2025
(2024–2029), Budget 2026 (2026–2030) och Planeringsförutsättningar inför
Budget 2027 (2026–2031).

**Utfallskolumnerna.** Budget 2021 och 2022 inleder tabellen med
"Utfall 2019" respektive "Utfall 2020"; Swecos tabeller inleder med en
SCB-kolumn för året före prognosen. De kontrollerades mot SCB och togs
inte med bland prognosvärdena:

| Källa | Utfallsår | Rapporten, totalt | SCB | Rapporten, 16–18 | SCB |
|---|---|---|---|---|---|
| Budget 2021 | 2019 | 64 601 | 64 601 | 2 144 | 2 144 |
| Budget 2022 | 2020 | 65 397 | 65 397 | 2 169 | 2 169 |
| Sweco 2023 | 2022 | 67 800 | 67 800 | 2 266 | 2 266 |
| Sweco 2024 | 2023 | 68 325 | 68 325 | 2 292 | 2 292 |
| Sweco 2025 | 2024 | 69 070 | 69 070 | 2 372 | 2 372 |
| Sweco 2026 | 2025 | 69 489 | 69 460 | 2 432 | 2 427 |

Alla utom 2026 års rapport stämmer exakt. 2026 års rapport anger 29
personer fler än SCB:s tabell för 2025 (och fem fler 16–18-åringar);
Sweco har uppenbarligen räknat på ett tidigare uttag än det SCB nu
publicerar. Sidorna använder SCB.

Budget 2018, 2019 och 2020 inleder i stället med kolumnen "Prognos
2017/2018/2019" – prognosens eget startår, gjord under året – och de
kolumnerna är prognosvärden (avstånd 0 år) precis som i Kungsbackas
material. 2030-kolumnen i Budget 2018 utelämnas: budgetens fotnot säger
att "2030 års siffror är ingen prognos utan endast en utblick", och texten
beskriver prognosen som "2017-2021 med utblick mot 2030". I de senare
budgetarna kallas alla kolumner efter den första "Utblick" trots att de
ligger inom rapportens prognosperiod (2018–2032 osv.), och de tas med.

### Årgångar som saknas – och varför

**2022.** Rapporten *Varberg befolkningsprognos 2022–2037_TotalPrognos*
länkades från kommunens befolkningssida (arkiverade sidversioner från
december 2022 och mars 2023 pekar på
`varberg.se/download/18.3fa8c94182e8fb56d42cc3b/1662725335868/…`), men
själva filen är raderad och har ingen kopia i Wayback. Budget 2023
återger bara avrundade uppgifter i löptext ("70 000 invånare år 2025",
"över 80 000 under 2036", "drygt 81 500 år 2037"), vilket inte räcker för
en jämförelse. Budget 2024 (november 2023) återger 2023 års prognos,
inte 2022 års.

**Före 2017.** Budget 2016 och Budget 2017 (www2.varberg.se) finns bara i
Wayback, och alla kopior är kapade vid 1 MiB – samma fälla som för
Kungsbackas budgetar, men här utan någon komplett kopia från något
datum. Detsamma gäller Budget 2012–2015. Den fristående rapporten för
2017 ("Befolkningsprognos 2017-2030 exkl. bilagor") är raderad och finns
bara som omdirigering i Wayback; 2018 års rapport
(*Varberg_Byggbaserad_180405*, april 2018) finns arkiverad men bara som
inskannade bilder utan text; 2020 års (*Varberg_Byggbaserad_Kommun_20200303*)
bara som kapad kopia. För 2019 och 2021 har ingen fristående rapport
hittats alls. I samtliga fall räcker budgettabellerna till siffrorna.

Sökningarna som gjordes: Wayback CDX över `varberg.se` (filter på
`prognos`, `befolkning`, `budget`, `byggbaserad` och `application/pdf`),
arkiverade versioner av kommunens befolkningssida 2019–2023 (urlkey
`kommunpolitik/kommunfakta/befolkning*`), kommunens sökfunktion samt
sidorna Budget, Befolkningsstatistik och Analys Varberg på varberg.se.

## Lägga in en ny rapport

1. Spara PDF:en i `docs/rapporter/` (måste ligga under `docs/` för att
   GitHub Pages ska kunna servera den).
2. Kör `python3 scripts/extrahera_prognos.py <pdf>` för ett JSON-utkast.
3. Kontrollera siffrorna mot rapporten, fyll i metadatafälten och spara som
   `data/prognoser/prognos_<prognosår>.json`:

```json
{
  "prognosAr": 2015,
  "rapportTitel": "Befolkningsprognos 2015–2024",
  "publicerad": "2015-05",
  "kallaUrl": "https://kungsbacka.se/…/rapport.pdf",
  "arkivUrl": null,
  "lokalPdf": "rapporter/befolkningsprognos-2015.pdf",
  "sidhanvisning": "Tabell 1, sid 7",
  "prognos": { "2015": 79800, "2016": 80600 }
}
```

`prognosAr` är året prognosen gjordes. `lokalPdf` anges relativt `docs/`.
Ta bara med prognosår – rapporterna inleder ofta tabellen med föregående
års **utfall**, som inte hör hemma i prognosserien.

4. Kör `python3 scripts/bygg_data.py` och kontrollera sidan lokalt:
   `cd docs && python3 -m http.server 8000`

## Platser på gymnasieprogrammen (nämndens utbudsbeslut)

Varje höst fastställer **nämnden för Gymnasium & Arbetsmarknad** hur många
platser kommunens två gymnasieskolor ska erbjuda på varje program nästa
läsår. Talen läggs in i antagningssystemet Indra innan ansökan öppnar i
december.

Handlingarna läses med `scripts/extrahera_utbud.py` och sätts ihop till
tidsserier med `scripts/bygg_platser.py`.

**Talen står i handlingarna, inte i protokollet.** Protokollet återger
inte tabellen; det belägger att beslutet fattades. Båda länkas från sidan.

| Läsår | Möte | Ärende | Status | Form |
|---|---|---|---|---|
| 2024/2025 | 2024-11-20 | Utbudsplanering 25/26 (GA-2024-00194) | Redovisad som jämförelsekolumn | bilaga-2024 |
| 2025/2026 | 2024-11-20 § 146 | Utbudsplanering 25/26 (GA-2024-00194) | Beslutad | bilaga-2024 |
| 2026/2027 | 2025-10-16 § 119 | Planerat utbud på gymnasieskolorna läsår 2026/2027 (GA-2025-00040) | Beslutad | tabell-2025 |
| 2027/2028 | 2026-10-22 | Planerat utbud på gymnasieskolorna läsår 2027/2028 (GA-2026-00039) | Förslag till beslut; protokollet inte publicerat än | lista-2026 |

**Ärendet ligger inte på samma möte varje år.** 2024 hette det
"Utbudsplanering 25/26" och låg på novembermötet; 2025 hette det "Planerat
utbud …" med information i september och beslut i oktober; 2026 följer
samma ordning som 2025. Leta därför i kallelsen, som är en liten fil,
innan hela handlingarna hämtas – de är 3–33 MB.

**Tjänsteskrivelsen kan ändras mellan mötena.** 2026 hade Försäljnings- och
serviceprogrammet 52 platser i septemberhandlingen och 64 i
oktoberhandlingen. Läs alltid in den senaste.

**Handlingen har haft tre former**, som alla tre läses av skriptet:

- `bilaga-2024`: en bifogad tabell per skola med fem talkolumner –
  organisationen för innevarande läsår, antalet elever i årskurs 1 i
  oktober, den planerade organisationen för nästa läsår, och hur många av
  platserna som är sökbara via introduktionsprogrammens programinriktade
  val respektive yrkesintroduktion. Ger två läsår i ett dokument.
- `tabell-2025`: en tabell per skola med två talkolumner, antal platser
  och varav sökbara via programinriktat val.
- `lista-2026`: samma uppgift som punktlista i löptext.

De två IM-kolumnerna i `bilaga-2024` saknar eget läsår i rubriken. De står
till höger om den planerade organisationen och läses som en del av den.

**Nationell idrottsutbildning (NIU)** räknas upp i 2026 års lista men är
inte ett program – platserna ligger inom programmen och skulle
dubbelräknas. De läses därför inte in.

**Anpassade gymnasieskolan, lärlingsprogrammet och individuellt
alternativ** finns med i `bilaga-2024` men inte i de senare formerna. De
läses in och redovisas för sig på sidan, utanför programserierna:
anpassade gymnasieskolan är en egen skolform, lärlingsutbildning är en
form snarare än ett program, och individuellt alternativ är ett
introduktionsprogram.

### Serien börjar läsåret 2024/2025

Kommunens webbplats listar bara nämndens handlingar från 2024 och framåt,
och de äldre `/download/`-noderna har tagits bort i samband med ett
plattformsbyte – de svarar 404 i dag, också de adresser som söktjänsterna
fortfarande har i sitt index. Kvar finns bara Internet Archive.

Vad som söktes och vad som hittades:

| Årgång | Status | Anmärkning |
|---|---|---|
| 2018 | Hittad, men tom | `handlingar/2018/publicering-2018-10-23-webb.pdf` finns i Wayback och är komplett. Mötet har inget utbudsärende alls – ärende 6 var "Utfall av antagningen till gymnasieskolan läsåret 2018/2019", och det som muntlig föredragning |
| 2019–2020 | **Saknas** | Inga arkiverade dokumentmappar |
| 2021 | Adresser kända, filerna inte hämtade | Wayback har `handlingar/2021/` med mötena 2021-09-15, 2021-10-13, 2021-11-10 och 2021-12-08 |
| 2022–2023 | **Saknas** | Inga arkiverade dokumentmappar. 2023-10-18 års handlingar har en känd adress ur en söktjänsts index, men den svarar 404 live, och Wayback-kopian är tyst kapad vid 1 MiB |
| 2024– | Inläst | Kommunens webbplats |

Den formella utbudsplaneringen med platstabell tycks vara en nyare praxis:
2024 års tjänsteskrivelse hänvisar uttryckligen till Skolverkets krav på
regional planering och dimensionering, som trädde i kraft 2023.

**Wayback är ostadig härifrån.** Anslutningen bryts oftare än den svarar,
och kopiorna kapas ibland tyst vid 1 MiB. Kontrollera alltid att filen
slutar med `%%EOF` innan du litar på den – annars får du en halv handling
utan att märka det.

### Göteborgsregionen duger inte som källa för platserna

GR sköter antagningen och vet hur många platser varje utbildning har –
årshjulet har både "utbildningsutbudet rapporteras från gymnasieskolorna"
och "sista dag att rapportera ändringar i antal utbildningsplatser". Men
av de tre publika rapporterna redovisar ingen platser per skola och
program:

| Rapport | Vad den säger om platser |
|---|---|
| *Sökandestatistik februari* | Söktryck per gymnasiekommun, platser bara på regionnivå |
| *Antagningsstatistik* (prel./slut/reserv) | "Inom Göteborgsregionen erbjuds 12 615 platser", uppdelat på kommunala och fristående |
| *Antagningspoäng och medelvärde* | Inga platser alls; från 2025 bara en fetstilsmarkering för utbildningar utan lediga platser kvar |

Uppgiften per utbildning finns i GR:s verktyg **Antagningsanalys**, som
kräver inloggning för medlemskommunerna. Kontrollerat i 2026 års
februari- och slutantagningsrapporter.

### Så läggs en årgång till

1. Hitta mötet där utbudet beslutas – kallelsen listar ärendena.
2. Hämta handlingarna och plocka ut tjänsteskrivelsens sidor med `pypdf`,
   till `docs/rapporter/utbud-<läsår>.pdf`. Handlingarna i sin helhet är
   för stora för repot.
3. Kör `python3 scripts/extrahera_utbud.py docs/rapporter/utbud-<läsår>.pdf`
   och spara utdatan som `data/utbud/utbud_<antagningsår>.json` med
   källuppgifterna ifyllda. Har handlingen bilagans tabellform ger
   `--kolumn innevarande` respektive `--kolumn planerad` de två läsåren.
4. Kör `python3 scripts/bygg_platser.py` och kontrollera sidan lokalt:
   `cd docs && python3 -m http.server 8000`


## Meritvärden på gymnasiet (GR:s antagningsstatistik)

Gymnasieantagningen för Kungsbacka sköts av Göteborgsregionen (GR), som
efter varje antagningsomgång publicerar rapporten *Antagningspoäng och
medelvärde*. Sidan använder genomgående **slutantagningen** – omgången i
juni – eftersom siffrorna skiljer sig åt mellan preliminär-, slut- och
reservantagning.

Rapporterna läses med `scripts/extrahera_antagning.py` och sätts ihop till
tidsserier med `scripts/bygg_meritvarden.py`.

| Antagningsår | Status | Hittad var |
|---|---|---|
| 2017 | Inläst | Wayback (originalet borttaget) |
| 2018 | **Saknas** | Varken original eller arkivkopia hittad |
| 2019 | Inläst | GR:s webbplats, avlistad men kvar |
| 2020 | Inläst | GR:s webbplats, avlistad men kvar |
| 2021 | Inläst | Wayback (originalet borttaget) |
| 2022 | Inläst | GR:s webbplats, aktuell fil |
| 2023 | Inläst | GR:s webbplats, aktuell fil |
| 2024 | Inläst | GR:s webbplats, aktuell fil |
| 2025 | Inläst | GR:s webbplats, aktuell fil |
| 2026 | Inläst | GR:s webbplats, aktuell fil |

GR:s sida med antagningsstatistik listar bara de tre senaste åren, men
avlistade filer ligger kvar på sina adresser. Årgångarna 2019 och 2020
laddades upp på nytt i oktober 2021 (nodid `18.7da94c2d17c11704d8743…`)
och svarar fortfarande, trots att inget längre länkar till dem. Notera att
Internet Archive svarar 404 på just de adresserna – det säger ingenting om
originalet, som svarar 200. Kontrollera alltid källan direkt innan en
årgång skrivs av som förlorad.

Kvar saknas bara 2018. Den filen låg under GR:s förra webbplats
(`18.2e7e10e71643e5052412bc7d`, uppladdad 2018-06-27) och togs bort vid
webbplatsbytet utan att fångas av Internet Archive. Kungsbackas nämnd för
Gymnasium & Arbetsmarknad fick antagningen redovisad för sig den 23 oktober
2018 – ärende 6, "Utfall av antagningen till gymnasieskolan läsåret
2018/2019" – men som muntlig föredragning, så siffrorna finns inte i
handlingarna. Nämndens handlingar för 2019 och 2020 finns inte heller kvar
på webben, varken hos kommunen eller i Internet Archive. Dyker rapporten
upp räcker det att spara PDF:en i `docs/rapporter/`, köra
extraheringsskriptet och bygga om.

**Rapporternas layout har bytt form tre gånger**, vilket skriptet hanterar:

- 2017–2024: en avdelning per kommun, med samma tabell tryckt två gånger
  (sorterad per skola respektive per utbildning). Att den trycks två gånger
  används som kontroll – skriptet läser båda och jämför.
- 2025: en rad per utbildning, med kommun och skola i egna kolumner, och
  bara slutantagningens två tal.
- 2026: som 2025, men med både preliminär- och slutantagning.

**Ett mått bytte form 2025.** Till och med 2024 skrev rapporten fotnoten
"1) Alla behöriga sökande är antagna" i stället för en antagningspoäng. Från
2025 skrivs poängen alltid ut, och de utbildningar som inte hade några
lediga platser kvar markeras i stället med fet stil. Skriptet läser båda
formerna – fetstilen ur teckensnittet – och sidan redovisar öppet att
serien vilar på två olika markörer.

**Skolorna som ingår** är Kungsbackas två kommunala gymnasieskolor,
Aranäsgymnasiet och Elof Lindälvs gymnasium. Rapporterna täcker hela
Göteborgsregionen; urvalet görs i `scripts/extrahera_antagning.py`.

**Ett program som bytt namn förs ihop.** Handels- och
administrationsprogrammet ersattes av Försäljnings- och serviceprogrammet i
2021 års gymnasiereform, och GR:s rapporter använder det nya namnet från och
med antagningen 2022. Serierna förs ihop till en, och vilket namn som gällde
vilket år följer med i utdatan så att sidan kan skriva ut det. Tabellen står
i `PROGRAM_BYTT_NAMN` i `scripts/program.py`.

**Inriktningar som bytt namn förs ihop på samma sätt**, under det namn de
har i dag. Tabellen står i `INRIKTNING_BYTT_NAMN` i
`scripts/bygg_meritvarden.py` och omfattar reformerna 2021 och 2025:
Karosseri och lackering blev Fordonsskadeteknik och lackering, Plåtslageri
blev Byggnadsplåtslageri, Hästhållning fick lärlingsmarkering, barn- och
fritidsprogrammets Pedagogiskt arbete och Socialt arbete blev en enda
inriktning, och lärlingsspåren på hotell- och turismprogrammet respektive
försäljnings- och serviceprogrammet blev ett spår var.

Till skillnad från programnamnen förs de gamla raderna **inte** ihop i
utbildningslistan. Där står varje rad kvar som rapporten skrev den, med sin
egen antagningspoäng: 2017 gick det att söka till pedagogiskt och till
socialt arbete var för sig, och de hade var sin antagning. Namnet används i
stället när inriktningarna vägs ihop till serier, precis som flera
inriktningar under samma program annars vägs ihop. De år då två inriktningar
som sedan slagits ihop båda hade antagning blir seriens värde ett ovägt
medelvärde av dem, och antalet syns i diagrammets ruta.

**Serien följer programmet, inte skolan.** Kommunen flyttar program mellan
sina två gymnasieskolor, och en serie per skola skulle då brytas av en
organisationsförändring i stället för av att utbildningen ändrats.
`bygg_meritvarden.py` grupperar därför så här (regeln står i
`normalisera_program` i `scripts/meritvarden_program.py`):

- Har ett program legat på flera skolor **utan** att något år finnas på
  båda, förs åren ihop till en normaliserad serie, hemmahörande på den skola
  som har programmet i dag – det gamla datat följer med.
- Fanns programmet på **båda** skolorna samma år är det två utbildningar med
  var sin antagning. Då hålls skolorna isär, en serie var, och skolans namn
  skrivs ut i etiketten.

Den första punkten är en **analyskonvention**, inte ett belägg. Att raderna
aldrig sammanfaller i tid är ett mönster i datat: en utbildning som lagts ned
på den ena skolan och senare startats på den andra ser precis likadan ut som
en som bytt hus, och antagningsstatistiken skiljer inte på fallen.

I dagens data överlappar samtliga program som funnits på båda skolorna
(barn- och fritids-, bygg- och anläggnings-, natur-, teknik- och vård- och
omsorgsprogrammet), så regeln slår inte ihop någonting. Ett test i
`tests/test_analyskonventioner_matt.py` faller den dag den börjar göra det, så att en
sammanslagning inte smyger in osedd.


## Slutbetyg från gymnasiet (Skolverkets utbildningsstatistik)

Skolverket publicerar varje höst hur det gick för dem som gick ut
gymnasiet i juni: *Gymnasieskola – Avgångselever, nationella program*,
per skolenhet och program. Statistiken börjar läsåret 2013/14, när
Gy 2011-reformens första kull gick ut, och finns till och med 2024/25.

Filerna hämtas med `scripts/hamta_slutbetyg.py` och sätts ihop till
tidsserier med `scripts/bygg_slutbetyg.py`.

### Hämtningen

Uppgifterna ligger inte i Skolverkets PxWeb-databas
(`statistikdatabasen.skolverket.se`) – den redovisar gymnasieskolan bara
på kommunnivå, utan uppdelning per skola och program. Statistiken per
skolenhet finns däremot i exporttjänsten bakom "Sök statistik", som
svarar med CSV utan inloggning eller nyckel:

```
https://siris.skolverket.se/siris/reports/export_api/runexport/
    ?pFormat=csv&pExportID=88&pAr=<år>&pKommun=1384&pFlikar=0
```

`pExportID=88` är rapporten *Avgångselever, nationella program*, `pAr` det
år eleverna gick ut och `pKommun` skolkommunen. Andra rapport-ID:n i samma
tjänst som kan bli aktuella: 58 (antal elever per program), 82
(personalstatistik) och 54 (äldre slutbetyg till och med 2012/13, alltså
programmen före Gy 2011).

Ett år som ännu inte publicerats svarar med en tom tabell i stället för
ett fel – hämtningen stannar då av sig själv. Läsåret publiceras i
november.

**Ett tredje alternativ, som inte används:** Skolverkets
`planned-educations`-API (`api.skolverket.se`) redovisar också betygspoäng
per skolenhet och program, men bara fem år bakåt och med luckor. Det gör
det olämpligt som tidsserie.

### Vad som behövde hanteras i inläsningen

**En serie per utbildning, inte per skola.** Samma regel som på
meritvärdessidan: redovisas ett program på två skolor samma år är det två
utbildningar som får varsin serie med skolan i namnet; redovisas det bara
på en skola i taget blir det en serie som tar de gamla åren med sig.
Vilken skola varje år hör till följer med i utdatan. Med statistiken till
och med 2024/25 blir det 22 serier, varav 8 delade på skola – det är
parallella utbildningar (naturvetenskaps-, teknik-, samhällsvetenskaps-
samt bygg- och anläggningsprogrammen), inte flyttar.
Kommunens omflyttningar från antagningen 2026 syns här först tre år
senare, när den första kullen gått ut.

**Skolenheter, inte skolor.** Skolverket redovisar per skolenhet.
Aranäsgymnasiet har haft sex enheter samtidigt och Elof Lindälv sex, och
ett program kan ligga på två enheter samma år. `bygg_slutbetyg.py` väger
ihop enheterna till skola med antalet avgångselever som vikt. Att antalet
elever redovisas är en skillnad mot GR:s antagningsrapporter, där
meritvärdessidan måste nöja sig med ett ovägt snitt.

**Skolnamnen skrivs olika mellan åren.** Fyra av de sju gymnasieskolorna
i exporten har bytt namn i statistiken utan att byta skola:

| Skrivs till och med | Skrivs från och med |
|---|---|
| Elof Lindälvs gymn | Elof Lindälvs Gymnasium (2021/22) |
| Praktiska Kungsbacka | Praktiska Gymnasiet Kungsbacka (2018/19) |
| Drottning Blankas Gymn. Kungsbacka | Drottning Blankas Gymnasieskola Kungsbacka (2018/19) |
| LBS Ljud & Bildskolan Kungsbacka | LBS Kreativa Gymnasiet Kungsbacka (2018/19) |

Namnen slås ihop i `SKOLNAMN` i `slutbetyg_skolor.py`. Listan tar med
också de skolor som sorteras bort, just för att en bortsorterad skola ska
gå att skilja från en okänd: ett skolnamn som inte står där ger en
varning vid bygget – annars skulle skolan tyst bli två linjer i stället
för en.

**Dubbelprickning.** Uppgifter som bygger på färre än tio elever
redovisas inte, utan skrivs `..` (`.` betyder att uppgiften saknas helt).
Små program syns därför bara de år de var tillräckligt stora, och
Kungsbackas IB-elever är så få att programmet aldrig redovisas. Sidan
skriver ut den begränsningen. Rapportens egna summeringar –
"Nationella program", "Yrkesprogram" och "Högskoleförberedande program" –
räknar däremot med de dolda programmen, och används därför till
avsnitten om examensgrad och programgrupper.

**Bara Aranäs och Elof Lindälv.** Skolverkets export gäller skolkommun –
urvalet är skolor som ligger i Kungsbacka, alltså även de fristående och
Beda Hallbergs gymnasium. Sidan visar samma två skolor som
meritvärdessidan, så `bygg_slutbetyg.py` sorterar bort övriga skolors
rader. Det gäller också rapportens summeringsrader, som hör till sin
skolenhet: annars skulle avsnitten om examensgrad och programgrupper
räkna på fler elever än programmen. Kungsbackaelever som går i skola i en
annan kommun ingår inte i något av fallen.

**Programnamn** hanteras som på meritvärdessidan: Handels- och
administrationsprogrammet ersattes av Försäljnings- och serviceprogrammet
vid gymnasiereformen 2021, och raderna förs ihop till en normaliserad serie
under det nya namnet. Det är en räkneregel som gör serien följbar, inte ett
påstående om att utbildningen är densamma före och efter reformen. I slutbetygen sker bytet 2025 och i
antagningen 2022 – tre års skillnad, eftersom slutbetygen avser den kull
som antogs tre år tidigare.

## Kursbetyg per program i gymnasiet (Skolverkets utbildningsstatistik)

Skolverkets rapport *Avgångselever, nationella program* finns per
skolenhet (88) och per kommun (89). Båda har, utöver examen och
betygspoäng, andelen avgångselever med minst E i var och en av de
gymnasiegemensamma kurserna och gymnasiearbetet. Kolumnerna finns sedan
läsåret 2013/14. Kursbetygssidan läser rapport 89:

```
https://siris.skolverket.se/siris/reports/export_api/runexport/
    ?pFormat=csv&pExportID=89&pAr=<år>&pKommun=1384&pFlikar=0
```

**Kommunens egna skolor.** Sidan visar huvudmannatypen Kommunal. Det är de
skolor nämnden ansvarar för, och samma urval som kursbetygstabellen i
nämndens huvudmannarapport.

**Riket finns inte som egen rad.** Med tom `pKommun` ger rapporten en rad
per kommun, program och huvudmannatyp. Rikets andel räknas ur kommunernas
rader för Samtliga, vägda med antalet avgångselever. Att nämnaren är
avgångseleverna går att se i Kungsbackas egna tal: 59,5 % av 37 elever på
Fordons- och transportprogrammet 2025/26 är exakt 22 elever. Kommuner där
talet eller antalet är prickat vägs inte in; hur många det är per kurs
sparas i `utanVarde`. Rikets yrkesprogram hamnar på 89–92 % i Historia 1
och Religionskunskap 1, vilket stämmer med huvudmannarapportens "cirka
90 %" 2026.

**Avstämt mot nämndens huvudmannarapport** (datapoolen
kungsbackakommun, `data/kungsbacka/ga/`):

| Rapport | Tabell | Programgrupperna | Enskilda program |
|---|---|---|---|
| 2024-12-19, s. 23 | `handlingar.tabeller/23-24-1.csv` | Samma tal | Skiljer |
| 2025-12-18, s. 41 | `handlingar.tabeller/41-42-1.csv` | 12 tal skiljer, högst 1,1 enheter | Skiljer |
| 2026-12-17, s. 21 | `handlingar.tabeller/21-22-1.csv` | Samma tal | Skiljer |

Rapporternas rader för enskilda program skiljer sig från Skolverkets.
Rapporterna har lärlingsutbildningen som en egen rad, medan Skolverket
räknar lärlingarna till sina program, och programgruppernas summor är
desamma i båda. El- och energiprogrammet 2026 har exakt samma tal i båda. Rapporterna visar också värden som
Skolverket prickar (färre än tio elever), till exempel Svenska som
andraspråk 1, och 2024 och 2025 delar de Natur- och Teknikprogrammen per
skola. Programgruppernas tal hålls av `tests/test_kursbetyg_filer.py`
mot en avskrift i `tests/fixtures/kursbetyg_namnden.json`.

## Slutbetyg per ämne i årskurs 9 (Skolverkets utbildningsstatistik)

Där gymnasiet bara redovisas med ett samlat betygssnitt redovisas
grundskolan **ämne för ämne**: genomsnittlig betygspoäng (0–20) och
andelen som fick godkänt (A–E), per ämne och läsår. Statistiken börjar
läsåret 2012/13 och finns till och med 2024/25.

Filerna hämtas med `scripts/hamta_amnesbetyg.py` och sätts ihop till
tidsserier med `scripts/bygg_amnesbetyg.py`.

### Hämtningen

Samma exporttjänst som gymnasiets slutbetyg, men rapport 92:

```
https://siris.skolverket.se/siris/reports/export_api/runexport/
    ?pFormat=csv&pExportID=92&pAr=<år>&pKommun=1384&pFlikar=0
```

`pAr` är det år eleverna gick ut nian. Ett år som ännu inte publicerats
svarar med en tom tabell i stället för ett fel – hämtningen stannar då av
sig själv. Läsåret publiceras i november.

Rapport **93** är samma statistik per skolenhet. Den används medvetet
inte: små skolor och små ämnen skulle till stor del döljas av
sekretessgränsen, och sidan skulle bli mest tomma rutor.

### Vad som behövde hanteras i inläsningen

**Kommunnivå, inte skolenhet.** Urvalet är skolkommun, alltså alla skolor
som ligger i Kungsbacka – även de fristående. Rapporten redovisar tre
huvudmannatyper (Samtliga, Kommunal, Enskild); alla tre sparas i
`data/amnesbetyg/`, men sidan använder **Samtliga**.

**Arton ämnen har hela tidsserien.** Fyra ämnen har det inte:

| Ämne | Läsår med värde |
|---|---|
| Svenska som andraspråk | 11 av 13 |
| Moderna språk, elevens val | 1 av 13 |
| Moderna språk, skolans val | 0 av 13 |
| Teckenspråk | 0 av 13 |

De två sista redovisas aldrig för Kungsbacka – de bygger genomgående på
färre än tio elever. Sidan skriver ut vilka ämnen det gäller i stället
för att tyst utelämna dem.

**Dubbelprickningen flyttade sig 2024/25.** Till och med 2023/24 dolde
Skolverket bara små ämnen. Från läsåret 2024/25 dubbelprickas dessutom
**elevantalet** i engelska, matematik och svenska, medan betygen för samma
ämnen fortfarande redovisas.

Det gör att årssnittet inte kan elevviktas: en viktning skulle tyst
utesluta just de tre ämnena, och matematik är ett av de lägsta – snittet
skulle lyftas av att ett lågt ämne försvann, inte av att betygen
förbättrats. Snittet räknas därför som ett ovägt medelvärde över ett
**fast ämnesurval**: de ämnen som redovisas samtliga läsår. Då beror
förändringen på betygen och inte på vilka ämnen som råkade redovisas ett
visst år. Ämnena läses av samma årskull och är nästan lika stora, så det
ovägda snittet ligger mycket nära ett elevviktat.

**Två mått, två skalor.** Betygspoäng (0–20) och andel med A–E (0–100 %)
visas aldrig i samma diagram.

## Årskurs 9 per skolenhet (Skolverkets utbildningsstatistik)

Meritvärde och behörighet till gymnasiet för varje skolenhet i Kungsbacka,
läsåren 2016/17–2025/26 (utgångsåren 2017–2026). Filerna hämtas med
`scripts/hamta_grundskolor.py` och sätts ihop till skolor med
`scripts/bygg_grundskolor.py`; `scripts/program.py` (`GRUNDSKOLOR`) säger
vilka enheter som hör ihop.

### Hämtningen

Två rapporter i samma exporttjänst som ämnesbetygen:

```
https://siris.skolverket.se/siris/reports/export_api/runexport/
    ?pFormat=csv&pExportID=<rapport>&pAr=<år>&pKommun=1384&pFlikar=0
```

| Rapport | Innehåll |
|---|---|
| 139 | Slutbetyg årskurs 9, samtliga elever, per skolenhet: antal elever, meritvärde (17 ämnen), andel behöriga till yrkesprogram |
| 5 | Behörighet till gymnasieskolan, per skolenhet och kön; raden Samtliga: yrkesprogram och de tre högskoleförberedande programgrupperna |

| 138 | Samma som 139 men för Kungsbacka som helhet: en rad för samtliga, kommunala och fristående skolor |
| 53 | Samma som 5 men för Kungsbacka som helhet, per huvudmannatyp |

138 och 53 ger sidans **kommunsnitt**. De är Skolverkets egna tal, inte ett
medelvärde av skolorna, och bygget använder dem som kontroll: summan av
enheternas elevantal är exakt kommunens varje år (1 105 till 1 293 elever,
alla huvudmannatyper) och det elevviktade meritvärdet ligger högst 0,14 från
kommunens – avrundningen. Det bekräftar både att inga enheter saknas i
`program.GRUNDSKOLOR` och att viktningen är rätt. Rikssnitt finns inte som
egen rad i exporten och hämtas inte.

Rapport 139 ("samtliga elever") tar med nyinvandrade. Rapport 110, som
ger samma mått *utan* nyinvandrade och elever med okänd bakgrund, används
inte här: siffrorna i skolornas och tidningarnas tabeller är de med alla
elever. Kontrollerat mot läsåret 2025/26: 139 ger exakt de tal som
Skolverkets skoltabeller visar (till exempel Internationella Engelska
Skolan 265,5, KMS Kullaviks Montessoriskola 274,0, Maleviksskolan 270,9).

### Vad som behövde hanteras

**Skolenheter är inte skolor.** Skolverket redovisar per enhet. Varlaskolan
var Varlaskolan norra/södra till 2022 och Nord/Syd/Sydväst från 2023;
Skårbyskolan är två enheter; Hålabäcks-, Kullaviks- och Hedeskolans enheter
växlar mellan jämna och udda år. Enhetskoderna byts också när en skola byter
namn eller årskurser (Åsaskolan 4-9 → 6-9 → 7-9 → 7-9AD/7-9FI), men inte
alltid: Gottskär Grundskola heter Onsala Montessoriskola till 2021 med
samma kod, medan Fullriggaren Malevik blir Maleviksskolan med ny kod 2025.
Mappningen är därför gjord för hand ur koderna.

**Enheter räknas samman elevviktat**, så att Varlaskolans meritvärde 2025/26
blir 240,3 och Skårbyskolans 217,4. Är någon enhets värde dolt blir skolans
värde dolt.

**Ett år utan rad är inte ett dolt värde.** Skolenheter utan årskurs 9 ett
visst år saknas helt i rapporten, och skolan får då ingen post för året.
Det är något annat än `..` (färre än tio elever) och visas som ett
tankstreck i stället för en lucka med förklaring.

**`~100`.** I rapport 5 och 139 skrivs `~100` när 1–4 elever saknade
behörigheten. Det gäller 63 av skolornas årsvärden för yrkesbehörigheten,
både fristående och kommunala skolor. Sidan skriver ≈100 % men ritar 99 %. Det verkliga värdet
ligger över 100 − 4/n och under 100 %.

**Skolor som inte längre har årskurs 9.** De är sällan nedlagda; skolan har
oftast bara tappat högstadiet. Belagt i kommunens pressmeddelanden
(länkade från `program.GRUNDSKOLOR`, fältet `kalla`):

- **Åsa Gårdsskola** (16824824): högstadiet avvecklades och flyttades till
  Åsaskolan (beslut juni 2021; flytt av alla samtidigt utreddes nov 2021,
  pressmeddelande 10 nov 2021). Skolan finns kvar som F–6. Serien slutar
  2023; Åsaskolan 7-9AD/7-9FI börjar 2024. Vilket läsår flytten gjordes och
  när de två enheterna infördes har inte kontrollerats mot nämndens protokoll.
- **Hedeskolan** och **Älvsåkersskolan** blev F–6 när Skårbyskolan (4–9)
  öppnade hösten 2023; deras högstadium finns där (pressmeddelande 11 jan
  2022). Björkris skola (F–3) skickar också elever dit men har ingen
  årskurs 9, och ingår därför inte.
- **Toråsskolan** blev F–6 hösten 2022 och dess elever i årskurs 7–9 fick
  Varlaskolan (pressmeddelande 19 aug 2020). Varlaskolans serie är obruten,
  så ingen streckad linje – bara en anmärkning.

Att Onsala Montessoriskola blev Gottskär Grundskola (samma enhetskod) och
Fullriggaren Malevik Maleviksskolan (ny enhetskod 2025) är härlett ur
Skolverkets koder och namn, inte belagt i handlingar. Maleviksskolan är och
förblir F–9.

**Kontroller i hämtningen.** Kolumnrubrikerna jämförs mot de förväntade;
båda rapporterna ska redovisa samma enheter, och andelen behöriga till
yrkesprogram ska vara densamma i båda. Avviker något stannar hämtningen.

## Kostnaden per elev i grundskolan (Kolada, SCB och Skolverket)

Vad grundskolan kostar per elev, år för år, för Kungsbacka och för riket
– omräknat till fasta priser så att åren går att jämföra.

Hämtas med `scripts/hamta_kolada.py` (kostnaderna), `scripts/hamta_kpi.py`
(prisomräkningen) och `scripts/hamta_kostnader.py` (kontrollkällan), och
sätts ihop med `scripts/bygg_kostnader.py`.

### Varför Kolada och inte Skolverket

Skolverket är den myndighet som publicerar kostnadsstatistiken för
kommunala skolor, och deras export (rapport 32) hade räckt för
Kungsbacka. Men den redovisar **en rad per kommun och inget rikstal**.
Ett riksgenomsnitt hade då fått vägas ihop här, ur 290 kommuners
kostnader och elevantal – en beräkning som inte kommer ur någon källa och
som ingen kan stämma av mot en publicerad siffra.

Kolada, som drivs av Rådet för främjande av kommunala analyser (RKA),
publicerar samma underlag – kommunernas räkenskapssammandrag – och har
**riket som ett eget område** (kommunkod `0000`). Dessutom är talen
oavrundade och serierna längre: Kungsbacka finns från 1998, mot 2002 i
Skolverkets export.

Skolverkets tal hämtas ändå, som **kontrollkälla**. Ett test i
`tests/test_kostnader.py` stämmer av att de två källorna säger samma sak
om Kungsbacka, år för år: Koladas oavrundade tal ska bli Skolverkets när
det avrundas till hundratal kronor. Det gör de för samtliga 23 gemensamma
år. Skulle någondera räkna om en serie utan att det syns, faller testet.

### Hämtningen

```
https://api.kolada.se/v3/data/kpi/<nyckeltal>/municipality/1384,0000
```

API-version 3; version 2 är avvecklad och svarar med ett felmeddelande.
Svaret sidbryts vid 5000 poster och `next_url` följs tills den tar slut.
Poster med status `Missing` saknar värde och hoppas över i stället för att
bli nollor.

Nio nyckeltal hämtas:

| Nyckeltal | Vad det är | Kungsbacka | Riket |
|---|---|---|---|
| N15006 | Kostnad, hemkommun, kr/elev | 1998–2025 | 2016–2025 |
| N15008 | Kostnad, kommunens egna skolor, kr/elev | 1998–2025 | 2010–2025 |
| N15011 | därav undervisning | 1998–2025 | 2010–2025 |
| N15009 | därav lokaler och inventarier | 1998–2025 | 2010–2025 |
| N15010 | därav övrigt | 1998–2025 | 2010–2025 |
| N15013 | därav måltider | 1998–2025 | 2010–2025 |
| N15012 | därav lärverktyg och skolbibliotek | 1998–2025 | 2010–2025 |
| N15014 | därav elevhälsa | 1998–2025 | 2010–2025 |
| U15015 | skolskjuts och inackordering, kr/elev | 2013–2025 | 2018–2025 |

Rikets serier börjar senare än kommunens. Sidan ritar Kungsbackas hela
span och låter rikets linje börja där den börjar, med en not om vilka år
som inte går att jämföra.

### Två mått, för att de svarar på olika frågor

**Hemkommun (N15006)** är vad kommunen lägger på de elever som *bor* i
kommunen, oavsett var de går i skolan: ersättningen till fristående
skolor och till andra kommuner ingår, liksom skolskjutsen.

**Kommunal huvudman (N15008)** är vad kommunens *egna* skolor kostar, per
elev i dem. Skolskjuts ingår inte. Det är det mått Skolverket publicerar,
och det enda som går att bryta ned på kostnadsslag.

De två får aldrig ritas som samma linje. Sidan har en väljare, och valet
ligger i adressen (`?matt=`).

**Kostnadsslagen summerar exakt till N15008** – undervisning, lokaler,
övrigt, måltider, lärverktyg och elevhälsa. Bygget kontrollerar det för
varje år och område, och ett test gör det mot de riktiga filerna. Går de
isär har något nyckeltal bytt innebörd, och då är den staplade bilden fel.

**Bara kommunala skolor har kostnadsredovisning.** De fristående skolornas
kostnader hålls inne med hänvisning till ekonomisk statistisksekretess.
Det som syns i hemkommunmåttet är alltså vad kommunen *betalar* de
fristående skolorna, inte vad de gör av med pengarna.

### Prisomräkningen (SCB:s konsumentprisindex)

```
https://api.scb.se/OV0104/v2beta/api/v2/tables/TAB4352/data
```

Tabell TAB4352, "Konsumentprisindex (KPI) fastställda årsmedeltal,
totalt, 1980=100", statistikprodukt PR0101. **Fastställda årsmedeltal** är
den serie SCB anvisar för omräkning mellan år: den är slutgiltig och
revideras inte, till skillnad från månadstalen. Årsmedeltalet passar
kostnadsstatistiken, som avser hela kalenderår och inte en tidpunkt i
dem.

Omräkningen:

```
fast pris = nominell kostnad × KPI(prisnivåår) / KPI(året)
```

Prisnivåret är det senaste år som har både kostnadstal och ett fastställt
KPI-årsmedeltal – 2025 i skrivande stund. Ett kostnadsår utan KPI-tal får
**inget** fast pris, i stället för ett tal räknat på fel nivå. Det
inträffar mellan Koladas publicering i augusti och SCB:s fastställande i
januari, om ett kostnadsår hunnit komma men inte sitt indextal.

Basåret 1980 spelar ingen roll: bara kvoten mellan två år används, och
den är densamma oavsett bas.

**Indexet är något annat.** Utöver kronorna räknas ett indextal fram med
det första år *båda* områdena redovisas som 100 (2010 för kommunens egna
skolor, 2016 för hemkommunmåttet). Det behövs för att Kungsbacka och
riket ligger på nästan samma kostnadsnivå: kronlinjerna löper parallellt
och visar inte vilken som stigit snabbast. Basåret är gemensamt för båda
serierna – två serier med var sitt basår mäter inte samma sak. Indexet
räknas på de fasta priserna; ett index på löpande priser hade mätt
inflationen.

**Vad omräkningen inte gör.** KPI mäter hushållens priser, inte kommunens
kostnader. Lönerna, som är den största posten i en skola, följer inte
KPI. En kostnad som ligger stilla i fasta priser betyder att den följt
konsumentpriserna – inte att kommunen köpt lika mycket skola. Sidan säger
det i klartext i stället för att låta "fasta priser" läsas som
"volymjusterat".

### Vad som behövde hanteras

**Kostnad per elev är en kvot.** Den ändras både när kostnaden ändras och
när elevantalet gör det. Sidan delar inte upp rörelsen på de två
orsakerna; den säger att kvoten är en kvot.

**Elevvård blev elevhälsa 2013.** Kolumnen heter *Elevvård per elev* till
och med 2012 och *Elevhälsa per elev* därefter i Skolverkets export.
Kolumnerna letas därför upp på sina rubriker och aldrig på position, och
båda namnen godtas. Serien ritas som källorna redovisar den; äldre år
räknas inte om.

**Skolverket avrundar, Kolada inte.** Skolverket skriver ut kostnaden per
elev i hela hundratal kronor (133 700), elevhälsan i tiotal. Avstämningen
mellan källorna jämför därför totalen på hundratalet. Kostnadsslagen
stäms inte av mot Skolverket: där ligger enstaka år någon promille
utanför avrundningen, eftersom talen räknats fram vid olika tillfällen.
Att slagen hänger ihop kontrolleras i stället inom Kolada, där de
summerar exakt.

**Publiceringstakten skiljer.** Kolada la ut 2025 års kostnader i slutet
av augusti 2026; Skolverkets export svarade då fortfarande med tom tabell
för samma år. Kontrollkällan ligger alltså normalt ett år efter, och
avstämningen görs på de år båda har.

## Resurserna till skolan (Kolada och SCB)

Kostnadssidan svarar på vad grundskolan kostade. Den här delen svarar på en
annan fråga: vad kommunen *valde*. Skillnaden är inte akademisk – kostnaden
per elev rör sig när elevantalet ändras, när avtalen höjer lönerna och när
priserna stiger, och inget av det är ett beslut.

Hämtas med `scripts/hamta_kolada.py --del resurser` och byggs med
`scripts/bygg_resurser.py`.

### Varför de här måtten

| Nyckeltal | Vad det är | Kungsbacka | Riket |
|---|---|---|---|
| N15001 | Avvikelse från referenskostnaden, % | 1998–2025 | – |
| N15045 | Samma avvikelse i miljoner kronor | 2010–2025 | – |
| U15011 | Kommunens **nettokostnad** per elev, F–9 | 2013–2025 | 2016–2025 |
| N15058 | Referenskostnad per elev, samma avgränsning | 2016–2025 | – |
| N10103 | Grundskolans andel av kommunens driftkostnad, % | 2010–2025 | 2010–2025 |
| N15025 | Grundskolans kostnad per invånare, F–9 | 1999–2025 | 2004–2025 |

**Referenskostnaden** är vad utjämningssystemet räknar fram att en kommun
med en viss demografi, socioekonomi och struktur förväntas lägga. Avvikelsen
från den är det som återstår när omständigheterna räknats bort – alltså
ungefär det utrymme där kommunen bestämmer själv.

**Riket saknas för avvikelsemåtten, och det är riktigt.** Rikets avvikelse är
noll per konstruktion. Nollinjen i diagrammet *är* riket, och sidan skriver
ut det – annars ser det ut som att data fattas.

### Ingen prisomräkning, och det är poängen

Inget mått på sidan räknas om till fasta priser. Varje tal är en jämförelse
inom samma år: en avvikelse mot en referenskostnad för samma år, eller en
andel av samma års driftkostnad. Inflationen finns i båda leden och tar ut
sig själv.

Det gör måtten oberoende av valet av prisindex – ett val som på
kostnadssidan i sig påverkar svaret, och som inte har något självklart
facit. Ett test vaktar att `bygg_resurser.py` inte börjar läsa KPI-filen.

### Den nationella nivån: andel av BNP

Referenskostnaden är en **relativ** måttstock. Den räknas fram ur vad
kommunerna faktiskt lägger, så drar alla kommuner ner samtidigt sjunker
referensen med dem – och en kommun kan närma sig noll utan att ha lagt en
krona mer. Avvikelsen mäter avstånd till genomsnittet, aldrig genomsnittets
nivå. Det är en blind fläck som bara går att fylla med en nämnare utanför
kommunsektorn.

BNP är den naturliga. Grundskolans kostnad i riket som andel av BNP räknas
som:

```
andel av BNP = kostnad per invånare (N15025, riket) × folkmängd / BNP
```

Alla tre talen avser samma år och **löpande priser**. Fasta priser i
täljaren eller nämnaren, men inte båda, vore ett räknefel. BNP och rikets
folkmängd hämtas med `scripts/hamta_bnp.py` ur SCB:s nationalräkenskaper
(TAB5621, BNP till marknadspris) respektive befolkningsstatistik.

Serien går 2004–2024 och har **luckor**: Kolada saknar rikstal för 2006,
2007, 2008, 2012 och 2013. De åren ritas som avbrott i linjen, inte som en
rak sträcka mellan de år som finns. Slutåret är 2024 eftersom BNP-serien
slutar där; kostnadstalet finns för 2025.

### Skolålderns andel av befolkningen

Det enda som räknas fram i bygget: antalet 6–15-åringar, summerade ur SCB:s
ettårsklasser, delat med folkmängden. Åldersgruppen 0–15 som redan finns i
SCB-filen duger inte – den innehåller förskolebarnen, och referenskostnaden
avser F–9.

Den behövs för att skolans andel av budgeten ska gå att läsa. En budgetandel
kan falla utan att någon nedprioriterat skolan: det räcker att barnen blir
färre. Faller budgetandelen i takt med barnandelen är det demografi; faller
den snabbare är det ett val.

De två andelarna mäter olika saker – andel av en budget och andel av en
befolkning – och deras nivåer säger ingenting om varandra. De delar därför
aldrig axel, utan ställs mot varandra som index med ett gemensamt basår, där
bara rörelsen jämförs. Basåret måste vara gemensamt; två index med var sitt
basår mäter inte samma period.

### Vad som behövde hanteras

**Modellen har byggts om.** Kostnadsutjämningen ändrades med verkan från
1 januari 2014 ([bet. 2019/20:FiU18 anger att den föregående större
ändringen trädde i kraft då](https://www.riksdagen.se/sv/dokument-och-lagar/dokument/betankande/andringar-i-kostnadsutjamningen-for-kommuner-och_H701FiU18/html/))
och från 1 januari 2020 ([prop. 2019/20:11](https://www.riksdagen.se/sv/dokument-och-lagar/dokument/proposition/andringar-i-kostnadsutjamningen-for-kommuner-och_H70311/html/)).
En ändrad modell flyttar avvikelsen utan att kommunen gjort något. Åren
markeras i diagrammen med `regimmarkering` – samma mekanism som betygssidorna
använder för läroplansbyten – men räknas aldrig bort. Att märka ut ett brott
och att justera för det är två olika saker, och det senare kräver antaganden
sidan inte gör.

**Avvikelsen är inget rent mått på ambition.** Den fångar också effektivitet,
kostnadsstruktur som modellen inte träffar och skillnader i redovisningspraxis
mellan kommuner. En kommun som driver skola billigt får negativ avvikelse
utan att ha valt bort något. Det står på sidan, och ett test vaktar att det
står kvar.

**Två nivåer av politik.** Riktade statsbidrag beslutas av riksdagen men syns
i kommunens redovisning. Måtten här skiljer inte de två åt, så en nationell
satsning kan se ut som ett lokalt beslut. Sidan säger det i stället för att
låtsas att den mäter enbart kommunfullmäktige.

**Netto, inte brutto – och det gick fel en gång.** Avvikelsen är definierad
mot *nettokostnaden*, alltså efter intäkter, avgifter och riktade statsbidrag.
Först ritades bruttokostnaden per elev (N15027) bredvid referenskostnaden,
och då motsade sidan sig själv: staplarna visade en kostnad under
referensen medan linjen låg över den. Kungsbackas bruttokostnad per elev
ligger nämligen över referenskostnaden samtidigt som nettokostnaden ligger
under den. Rätt serie är U15011. Ett test räknar av att nettokostnad delad
med referenskostnad ger avvikelsen, år för år.

**Källans serier hänger inte ihop för 2016 och 2017.** För de åren ger
nettokostnad delad med referenskostnad inte den avvikelse Kolada redovisar –
skillnaden är flera procentenheter, och referenskostnaden per elev verkar
räknad på en annan grund. De åren utelämnas därför ur linjediagrammet, men
ingår i avvikelsediagrammet, som bygger på ett publicerat tal. Åren är inte
hårdkodade: bygget prövar kvoten mot avvikelsen år för år med en tolerans på
0,1 procentenheter, så de kommer tillbaka av sig själva om källan rättas.
Ett test kontrollerar både att de godkända åren håller och att de utelämnade
verkligen inte gör det.

**Ändpunkter är inte en trend.** Budgetandelen och barnandelen står 2025
nästan exakt lika, men de har gått isär och mötts igen under vägen. Sidan
räknar därför fram det största avståndet under perioden och skriver ut det
bredvid ändpunkterna; ett test vaktar att den inte går tillbaka till att
bara jämföra början och slutet.

## Kommunfullmäktiges inspelade möten (kommunen, Screen9 och YouTube)

Tre källor, alla publika och utan inloggning, hämtade med
`scripts/hamta_fullmaktige.py` till `data/fullmaktige/`:

- **Kommunens sida** [*Webbsändningar från kommunfullmäktige*](https://kungsbacka.se/kommun-och-politik/politik-och-demokrati/politiska-moten-och-sammantraden/kommunfullmaktiges-sammantraden/webbsandningar-fran-kommunfullmaktige)
  har en rubrik per år (2024, 2025, 2026) med en länk per möte. Länkarna
  går till Screen9, antingen som `qcnl.tv/p/…` eller, för de äldre,
  `api.screen9.com/preview/…`. Under rubriken 2022–2023 finns bara en
  länk till YouTube-spellistan. Sparas i `kommunsidan.json`.
- **Screen9** (QC Network). Varje sändningssida skickar med spelarens
  inställningar i klartext: sändningens längd (`duration`) och
  kapitelmarkeringarna (`chapters.cuepoints`) med titel, starttid och
  nivå. Nivå 0 är ett ärende, nivå 1 ett inlägg. Kapitlen finns för
  sändningarna 2025 och framåt; 2024 års sändningar har inga. Screen9
  visar inga visningstal publikt. Sparas i `screen9.json`.
- **YouTube**, spellistan
  [*Kungsbacka kommunfullmäktige*](https://www.youtube.com/playlist?list=PLR8w9H5fc00oBGucMV-UzR7SuCO4kzfGU)
  på kanalen [@Kungsbackakommun](https://www.youtube.com/@Kungsbackakommun).
  Längden läses ur spellistan, visningarna och sändningsdatumet ur varje
  videos egen sida. Sparas i `youtube.json`.

### Avvikelser som hittades vid första hämtningen (23 september 2026)

- Kommunens länk för **4 november 2025** leder till samma sändning som
  länken för 7 oktober 2025. Någon inspelning av mötet 4 november är
  alltså inte länkad från kommunens sida.
- YouTube-videon med titeln **8 januari 2022** sändes enligt YouTube
  8 februari 2022. 8 januari 2022 var en lördag.
- Budgetmötena **14 juni 2023** och **13 juni 2024** sändes enligt YouTube
  dagen före datumet i titeln.
- Spellistan anger 29 videor men visar 28. Den 29:e är dold eller privat.
- Möten 2024 finns både på YouTube och på Screen9, och de två
  inspelningarna av samma möte är inte exakt lika långa (9 april 2024:
  4 h 23 min på YouTube, 4 h 29 min på Screen9).
- Kapitelmarkeringarna skriver partiet som både "KB" och "Kbabo". De slås
  inte ihop.

Sidan redovisar avvikelserna i stället för att rätta dem.

### Det som inte går att hämta

Hur många som tittade direkt, hur länge de tittade och hur många som sett
Screen9-sändningarna syns bara för kanalens ägare. Uppgifterna finns hos
kommunen och kan begäras ut som allmänna handlingar.


## Elevenkäter (Skolinspektionen, Göteborgsregionen, Skolverket)

Inventeringen av vad som finns, för vilka år och på vilken nivå, står i
`data/enkater/INVENTERING.md`. Varje hämtad fil, med adress och
kontrollsumma, står i `data/enkater/KALLFILER.csv`.

- **Skolenkäten**: Excelfiler per respondentgrupp, hösten 2015–2026, på
  <https://www.skolinspektionen.se/skolenkaten/resultat-fran-skolenkaten/>.
  Kungsbacka och dess skolor finns HT 2015, VT 2017, VT 2019, 2021, 2023 och
  2025; fristående gymnasier har egen cykel. Före HT 2015 finns inget
  publicerat per skola. Index 0–10. Elever i åk 5 har index först från
  HT 2018.
- **Regiongemensam elevenkät (GR)**: PDF-rapporter 2022–2026 på
  <https://goteborgsregionen.se/kunskapsbank/>; Kungsbacka som en rad
  bland GR:s kommuner i tabellen "Frågeområde per enhet". Skolrapporter
  publiceras inte. Skalan: 2022 0–100, 2023 0–10, 2024– 0–100. Kungsbacka-
  raden för åk 5 och åk 8 2025 är utesluten (se `bygg_enkater.py`).
- **Skolenhetsregistret (Skolverket)**:
  <https://api.skolverket.se/skolenhetsregistret/v2/school-units?municipality_code=1384>
  – 135 enheter. Registret har inga efterträdarfält; sammanslagningar förs
  för hand i `scripts/program.py` (`ENKATSKOLOR`).
- **Nämndhandlingar**: nämnden för Förskola & Grundskola redovisar
  kommunnivå (protokoll 2025-06-11 §67; delårsrapport augusti 2025). Inga
  skolvärden från GR-enkäten har hittats i handlingarna.

## Röda linjer i regeringsfrågan (partiernas uttalanden)

Inga filer hämtas automatiskt. `data/rodalinjer/besked.json` skrivs för
hand, och varje ja och nej har en eller flera källor med adress, utgivare
och datum. `scripts/bygg_rodalinjer.py` bygger matrisen och stannar om ett
besked saknar källa. Det som inte har något besked i filen visas som ?.

Hur beskeden lästes:

- **Frågorna** är två: *I regering* och *Samarbeta*, där samarbeta betyder
  att partiet röstar ja till och stödjer en regering som innehåller det
  andra partiet. Partierna använder inte orden lika. Där en källa bara
  säger att partiet "kan samarbeta" (S, C) står det som det sagts, utan
  att sidan lägger till att partiet röstar ja; läsaren ser formuleringen i
  källans anmärkning.
- **Källorna är olika sorter.** Partiets egen text (Centerpartiet), nyhets-
  rapportering (SVT, TV4, Altinget, Placera/TT), en löpande sammanställning
  (Valresultatet.se) och Wikipedia som sammanställning. Wikipedia används
  för V:s och MP:s besked om SD, där den hänvisar till Sveriges Radio
  (18 april 2026) och SVT (10 augusti 2026); de originalen är inte lästa.
  De bör ersättas med originalen när de hittats.
- **TV4-artikeln om M och SD** (1 april 2026) har rubriken "Uppgifter" men
  återger i texten en gemensam pressträff, och räknas därför som besked.
- **Thand Ringqvist i SVT** anger inget datum i den text som lästes, och
  datumet står därför som saknat.
- **Det som är oklart:** KD har hållit frågan om SD i regering öppen
  (Busch 8 september 2026). Allt annat som saknas har inte hittats i någon
  källa, vilket inte betyder att partiet inte sagt något.
- **Dessutom:** flera sökningar i den här omgången gav sammanfattningar
  som inte går ihop med varandra, och alla besked bygger därför på sidor
  som lästes direkt. Läget är den 2 oktober 2026.
- **Valkompassen (L) och Corren (V):** Liberalernas svar i SVT:s valkompass
  anger V, MP och S som partier L absolut inte vill se i regeringen, och
  Gabrielssons uttalande (28 september 2026) gäller bara att V inte röstar
  på Kristersson som statsminister. Det senare förs in som "samarbeta: nej"
  för V mot M, med noten, och inte som ett nej till att sitta i regering.
- **Det som inte har ett besked:** inget parti bland M, KD och SD har hittats
  utesluta S, V eller MP. Statsvetares bedömning att blockgränsen är svår att
  korsa (Oscarsson, Bjereld) och ledarsidors åsikter räknas inte som besked
  från partierna, och ger därför inget ja eller nej.

## Feriejobb för ettorna (nämnden för Gymnasium & Arbetsmarknad)

Inga filer hämtas automatiskt. `data/feriejobb/uppgifter.json` skrivs för
hand ur nämndens handlingar, så som de finns som text i datapoolen
[kungsbackakommun](https://github.com/moggleif/kungsbackakommun)
(`data/kungsbacka/ga/`). Varje tal har mötesdatum, sida och meningen där
det står. `scripts/bygg_feriejobb.py` stannar om talet inte finns i
meningen.

Var talen hittades:

- **Kvalitetsberättelsen** (april, avsnittet *Feriearbetsplatser* under
  *Brukarundersökningar*): sökande, tillsatta och enkätens medelvärden.
  Kvalitetsberättelsen för 2023 har enkätens värden bakåt till 2020; den
  för 2020 (mötet 2021-04-14) har antal svarande och kön, som står som en
  not under enkäten.
- **Delårsrapporten** (augusti) och **årsredovisningen**: ett stycke
  *Feriejobb(en)* under arbetsmarknad. Årsredovisningen upprepar oftast
  delårsrapportens mening ordagrant.
- **Protokollet 2025-10-16 § 116** (Återrapport feriejobb 2025) och
  **uppföljningen av arbetsmarknadsprocessen** kvartal 2 2026.
- **Årsredovisningen 2020** (mötet 2021-02-10, sidan 57): 192 platser i
  början av året, avbokningarna under covid och de 183 som tackade ja.
- **Initiativet om feriejobb** (C, KD, L, M; mötet 2024-04-17, sidan 35):
  sommaren 2023 budget för 200, 321 erbjudna platser och 419 sökande.
  Kvalitetsberättelsen anger 310 sökande samma år; båda talen står kvar.
  Tjänsteskrivelsen på sidan 33 säger att ramen avser 200 platser.
- **Uppföljningen april 2021** (sidan 94) och **protokollet 2022-05-18
  § 56**: kostnaden för utökningen 2021 och att 2022 hade fler platser än
  budgeterat. De står som noter, inte som anmälda platser.

Förvaltningarnas egna feriearbetare står i deras delårsrapporter och
årsredovisningar och visas i en egen tabell, utan att räknas ihop:
Service (`data/kungsbacka/service/`, 2023–2026), Vård & Omsorg (2023 och
2024), Kultur & Fritid (svaret på initiativet om fler ferieplatser,
2025-11-19), Teknik (delårsrapporten 2024) och Bygg (delårsrapporten
2026). Övriga förvaltningar anger inget antal.

Det som inte fanns:

- Nämndens handlingar 2015–2017 och 2019 finns inte i datapoolen, och
  2023 års handlingar kunde mest inte hämtas. Kvalitetsberättelsen för
  2022 saknas därför; 2022 års sökande står i den för 2023.
- Protokollet 2014-04-15 § 34 beslutar om 150 feriejobb för sommaren 2014,
  men något utfall har inte hittats i poolen. Året förs inte in i datat;
  sidan nämner beslutet under osäkerheter och luckor. Protokollet är i
  poolen sparat under 2014-04-15 men daterat 2014-05-14 på varje sida.
- Uppföljningen april 2021 säger att platserna utökades från 200 till 262.
  Det är ett planerat antal, inte anmälda platser, och står bara i en not.
- Protokollet 2024-10-23 § 123 säger att "200 ungdomar har sökt arbete".
  Talet stämmer med de tillsatta, inte de sökande, och förs inte in; sidan
  nämner det under osäkerheter och luckor.
- Handlingarna från 2021 och 2022 finns bara i Internet Archive, och två
  av adresserna där är avklippta i poolen. De länkas därför bara till
  datapoolen.

### Hur många som kunde söka (Kolada)

Ingen av nämndens handlingar anger hur många elever i årskurs 1 som är
folkbokförda i kommunen, och Kolada har inget nyckeltal för gymnasiets
årskurser per hemkommun (bara alla gymnasieelever, N17800). Sidan visar
därför årskullen: *Invånare 15 år, antal* (N01832) den 31 december året
före sommaren, och för Vård & Omsorgs 17-åringar *Invånare 16 år*
(N01833). Kolada anger SCB som källa, och talen är desamma som i
`data/scb/folkmangd_kungsbacka.json`. Hämtas med
`python3 scripts/hamta_kolada.py --del invanare`.

### Övriga sommarjobb (nämnden för Vård & Omsorg)

Ur `data/kungsbacka/vo/` i datapoolen, på samma sätt som feriejobben.
Kommunens andra nämnder redovisar inga antal sommarvikarier eller
sommaranställda unga i sina handlingar (sökt 2023–2026).

- **Årsredovisningen** (februari), avsnittet *Attrahera/rekrytera* under
  kompetensförsörjning: 17-åringar och riktade lovjobb för året.
  Delårsrapporten augusti 2023 har 2023 års 17-åringar (40); årsredovisningen
  skriver "ett fyrtiotal".
- **Utvärderingen av sommaren** (oktober; 2026-10-15 sidan 347):
  förbokade vikarier beställda och tillsatta 2024–2025 och månadsanställda
  vikarier 2024–2026. Samma tabeller står i utvärderingarna 2024-09-19 och
  2025-10-16.
- **Tjänsteskrivelsen om sommarbemanningen** 2023-06-15: behov och
  anställda semestervikarier i slutet av maj 2023.
- **Svaret på revisionens granskning** 2023-04-20: att också 16-åringar
  som fyllde 17 under 2023 anställdes.

Det som inte förs in:

- Kommunstyrelsens och fullmäktiges delårsrapport 2023 skriver "ett
  femtiotal 17-åringar", mot nämndens egna 40.
- Delårsrapporternas lovjobbstal (16 år 2023, 14 år 2024) gäller året
  dittills; årsredovisningens tal för helåret förs in.
- Revisionens "cirka 100 av 500 sommarvikarier" gäller utbildningen 2021
  och är ett ungefärligt tal.
- Timvikarietimmar och årsarbetare per månad (utvärderingen 2026) mäter
  arbetad tid, inte personer.

## Kandidater och uppdrag (kandidatlistor och förtroendevalda)

Mål: för varje val till kommunfullmäktige se vilka som stod var på
partiernas listor och vilka av dem som sedan fick plats i kommunstyrelsen
(KS), kommunstyrelsens arbetsutskott (KSAU) eller blev ordförande eller
vice ordförande i en nämnd. Underlaget lagras som källorna ger det, utan
tolkning; kopplingen mellan listorna och uppdragen görs i ett senare steg.
Ändringar under mandatperioden bortses från: det som eftersträvas är
fördelningen efter valet, helst den som fullmäktige fastställde i december
efter valet (2010, 2014, 2018, 2022).

### Kandidatlistor

| Val | Källa | Status |
|---|---|---|
| 2022, 2026 | `https://data.val.se/assets/valtillfallen/val<år>/valdata/partier/kandidatur_KF_1384.json` (sidan för människor: `https://data.val.se/val<år>/partier/valsedlar/valtyp/KF/omrade/13/kommun/1384`) | Hämtad med `scripts/hamta_valsedlar.py` till `data/kandidater/<år>.json` |
| 2010, 2014, 2018 | Valpresentationen data.val.se har bara 2022, 2024 (EU) och 2026. Samma adress för 2010–2018 ger 404, och de gissade adresserna under `historik.val.se/val/val<år>/` (`/`, `/valsedlar/index.html`, `/kandidater/index.html`) ger också 404 | **Lucka.** Källan är inte funnen. Att pröva: partiernas arkiv, Riksarkivet, kommunens protokoll från när fullmäktige konstituerades |

Listplatsen ("ordning") är den på den tryckta valsedeln före valet.
Källan sorterar platserna som text (1, 10, 11 … 2); hämtningen sorterar om
numeriskt. Uppgiftsraden (ålder, yrke, ort) sparas som en sträng.

### Uppdrag

**Troman är en bekräftande källa, inte grunden.** Det som gäller som
underlag är fullmäktiges beslut (se avsnittet om valbeslut nedan) och
Valmyndighetens kandidatlistor. Troman används för att kontrollera dem
(stämmer dagens KS och nämnder med decemberbeslutet 2022, bortsett från
fyllnadsval?), för namnstavning och som inspiration till vilka poster som
finns. Avvikelser mot Troman är inte fel i sig: registret visar den som
sitter nu.

Källa: kommunens register över förtroendevalda,
`https://kungsbacka.tromanpublik.se/` (uppdateras varje natt), hämtat med
`scripts/hamta_uppdrag.py` till `data/uppdrag/troman_<hämtdatum>.json`.
Filen har organisationer (med mandatperiod och alla uppdragsrader),
personer (med person-id, uppdrag och uppdragshistorik) och en lista över
utelämnade organisationer. Person-id:t (`/person/<uuid>`) är registrets
eget och det som håller ihop en person mellan perioder.

Hämtat: kommunfullmäktige, kommunstyrelsen, utskott, nämnder och posten
"Övrigt" (bl.a. kommunalråd). Utelämnat avsiktligt och listat i filen:
bolag och stiftelser.

**Luckor – dokumenterade, inte åtgärdade**

- **Registret visar bara nuläget.** Perioden 2023-01-01 – 2026-12-31
  (valet 2022) är den som gäller för alla nämnder och KS i hämtningen
  2026-11-08. Kommunfullmäktige ligger redan på den nya perioden
  2026-10-15 – 2030-10-14 (valet 2026), medan KS och nämnderna för
  2027–2030 inte är valda ännu. Ta en ny ögonblicksbild när de lagts in.
- **Historiken saknar KS och nämnder.** På personsidorna innehåller
  "Uppdragshistorik" i praktiken bara perioder som fullmäktigeledamot
  (tillbaka till 2002). Avslutade poster i KS, KSAU och nämnder syns inte.
  Stickprov om 14 ledamöter av KS 2026-11-08 gav ingen avslutad KS- eller
  nämndspost. Därmed saknas uppdragen för mandatperioderna 2011–2014,
  2015–2018 och 2019–2022.
- **Hämtningen visar den som sitter nu, inte den som valdes i december.**
  Avgångna och inträdande ersättare under perioden följer med som registret
  har dem. Den avgränsningen är medveten (se ovan) men betyder att 2023–2026
  inte är exakt fullmäktiges decemberbeslut 2022.
- **Perioderna 2010–2022 måste hämtas ur annan källa**, sannolikt
  kommunfullmäktiges protokoll där KS, KSAU och nämndernas ordförande och
  vice ordförande väljs. Inte hittat än.
- **Partiet anges som förkortning** i registret (M, S, C, …), medan
  Valmyndighetens filer har en egen partikod (Moderaterna = 1). Mappningen
  görs vid kopplingen, inte i de lagrade filerna.

### Valbeslut i fullmäktiges protokoll (den primära källan för uppdragen)

Källa: arkivet <https://moggleif.github.io/kungsbackakommun/kungsbacka.html>
(4 149 dokument 2013-08-13 – 2026-11-12), som återger kommunens
protokoll som text. Hämtat med `scripts/hamta_kf_val.py` till
`data/uppdrag/kf_val_<protokolldatum>.json`: varje valbeslut (paragraf,
diarienummer, rubrik) med en rad per person (roll, namn, parti, ordning
inom rollen). Inga tolkningar; namn och parti kopplas till Troman-id och
kandidatlistorna i ett senare steg.

| Val | Protokoll | Innehåll |
|---|---|---|
| 2014 | 2014-12-09, §§ 172–204 | KS, krisledning och alla nämnder 2015–2018, revisorer, bolag, stiftelser |
| 2022 | 2022-12-06, §§ 193–226 | KS, krisledning och alla nämnder 2023–2026, revisorer, arvodesberedning, bolag m.m. |
| 2026 | 2026-12-08, §§ 218–251 | KS, krisledning och alla nämnder 2027–2030, revisorer, arvodesberedning, bolag m.m. Protokollet justerades 2026-12-16; [kommunens PDF](https://kungsbacka.se/download/18.1bfbe0351a24fb81368822ea/1797433779816/Kommunfullm%C3%A4ktige%20protokoll%202026-12-08.pdf). Ordförande och vice i alla 31 beslut och KS:s 15 ledamöter och 15 ersättare stämda mot PDF:en rad för rad (2026-12-17) |

**Luckor**

- **2018 (mandatperioden 2019–2022) saknas helt.** Arkivet har inga
  fullmäktigemöten från 2018 och bara ett från 2019 (2019-08-13);
  decemberprotokollet 2018-12-11 finns inte. Valmyndighetens protokoll för
  2018 och 2022 gav 404 vid hämtning, och det för 2014 säger "Protokoll
  gallrat". Att göra: kommunens egen sida eller diarium för
  KF-protokollen december 2018.
- **2010 (mandatperioden 2011–2014) saknas.** Arkivet börjar 2013-08-13.
- **Kommunstyrelsens arbetsutskott (KSAU) väljs av kommunstyrelsen**, inte av
  fullmäktige, så det står i kommunstyrelsens första möte efter valet.
  Hämtat med samma skript (`data/uppdrag/ks_val_<datum>.json`):
  KS 2015-01-20 § 3 (KSAU 2015–2018) och KS 2023-01-10 § 4 (KSAU
  2023–2026), båda med ledamöter, ersättare, ordförande och vice
  ordförande. 2023 stämmer med KSAU:s eget första möte 2023-01-17
  (beslutande ledamöter med ordförande och vice) och med Troman.
  KSAU:s första möte 2015-01-27 finns i arkivet men utan text
  (`ej-hamtad`). **KSAU 2019–2022 och 2011–2014 saknas.** KSAU 2027–2030
  väljs av kommunstyrelsen 2027-01-12 och läggs till som `ks/2027-01-12`
  när protokollet finns.
- **Namn med Š** ("Ermin Škorić S") föll före 2026-12-17 bort ur
  tolkningen och hamnade i `ej_tolkade`. 2022 föll därmed en KS-ersättare
  och en 2:e vice ordförande i Vård & Omsorg bort; de finns nu med (2022
  års fil hämtades om).
- **Rader som inte är personer** hamnar i `ej_tolkade` i stället för att
  försvinna (t.ex. stiftelsernas namn i beslutet om donationsstiftelser,
  § 221 2022). Inga av dem rör KS, KSAU eller nämndernas ordförande.
- `originalet` (länk till kommunens PDF) är `null`: arkivets sida anger inte
  alltid en länk till originalet, så protokollet citeras med arkivets
  adress. Kontrollera mot kommunens PDF vid tveksamhet.
- Posterna är de som fullmäktige beslutade i december efter valet. Senare
  fyllnadsval ingår inte (avgränsning enligt uppdraget).

### Personfilen (data/personer/<parti>.json)

Byggd med `scripts/bygg_personer.py` ur kandidatlistorna och valbesluten;
Troman bekräftar. Nyckeln är personen: samma namn i samma parti i flera
källor är en person (`namnvarianter` visar olika stavningar). Moderaterna:
137 personer, 65 med kandidatur (2022, 2026), 119 med uppdrag (2015–2018,
2023–2026), 61 bekräftade i Troman.

**Begränsningar att känna till**

- Två personer med samma namn i samma parti går inte att skilja åt. Sådana
  fall listas under `tvetydiga_namn` (inga hittade i Moderaterna).
- Samma namn i ett *annat* parti i Troman räknas inte som bekräftelse
  (t.ex. Fredrik Hansson M och C), men sparas som `annan_med_samma_namn`.
- 2014 har uppdrag men ingen kandidatlista; 2010 och 2018 har varken eller;
  2026 har kandidatlista men inget valbeslut än. Allt står i `perioder`.
- Uppdrag utanför nämnder och KS (revisorer, bolagsstyrelser, stiftelser)
  ingår i datat med `organisation: null` där rubriken inte är en nämnd; de
  sorteras bort vid visning, inte vid lagring.
- Troman-id finns bara för dem som sitter i registret idag; tidigare
  ledamöter saknar id.

### Vad som provats för 2018 och 2019 – utan resultat

Arkivets statussida
(<https://moggleif.github.io/kungsbackakommun/kungsbacka/status.html>,
byggd 2026-11-08) bekräftar luckan: "År utan dokument: 2018" för
kommunfullmäktige och KSAU; KS har protokollposter för 2018-12-18 och
2019-01-15 men utan text (`ej-hamtad`, original på Wayback Machine).
Arkivets egna källor är kommunens mötessida och Internet Archive.

- Wayback Machine (web.archive.org) går inte att nå från den miljö där
  skripten kördes (anslutningen bryts), så de arkiverade originalen till
  KS 2019-01-15 har inte kunnat läsas.
- `historik.val.se/val/val2018/slutresultat/protokoll/protokoll_1384K.pdf`
  (länsstyrelsens protokoll med kandidater och personröster 2018) ger 404;
  2014-motsvarigheten returnerar bara "Protokoll gallrat". En webbsökning
  visade en äldre kopia med Moderaternas lista 2018, men filen går inte att
  hämta, så inget därifrån är sparat. **Spår att kontrollera mot källan:**
  platserna 1–4 enligt sökträffen var Hans Forsberg, Lisa Andersson,
  Christian Johansson och Maria Gathendahl (ej verifierat).
- Kommunens sida "Politisk historia" har bara mandatfördelning per parti
  (2011–2014: M 24, S 10, FP 7, C 5, MP 4, KB 4, KD 3, SD 3, V 1; 2015–2018:
  M 21, S 10, C 7, L 6, SD 6, MP 4, KB 3, KD 2, V 2; 2019–2022: M 19, S 9,
  SD 9, C 8, L 6, KD 4, MP 2, V 2, KB 2), inga ordförande.
- Centerpartiets PDF om representation 2019–2022 (november 2018) ger 404.

### Närvarolistor som ersättningskälla (2011–2014 och 2019–2022)

Valbesluten saknas för de två perioderna. `scripts/hamta_narvaro.py` hämtar
därför närvarolistan ("Beslutande") ur **första protokollet med text** för
varje organ och mandatperiod (`data/uppdrag/narvaro.json`): kommunstyrelsen,
arbetsutskott och nämnder, alltså även alla nämnder. Blocket sparas
ordagrant tillsammans med en försiktig utläsning (ledamot, tjänstgörande
ersättare, ordförande/vice ordförande när titeln står direkt efter namnet).
Personfilen tar med dem för perioder utan valbeslut, märkta
`kalla: "närvarolista"`.

**Kontroll mot valbesluten.** Samma hämtning gjordes för 2015–2018 och
2023–2026 och jämfördes med besluten: i alla jämförbara fall (KS, KSAU och
12 nämnder) är ordföranden i närvarolistan samma person som i beslutet, och
90–100 % av de utlästa ledamöterna finns i beslutet (avvikelser: en
ledamot som inte fanns i beslutet, troligen ersatt eller felutläst).

**Begränsningar**

- Närvarolistan visar de närvarande vid *ett* möte. Ersättare som
  tjänstgjorde kan stå som tjänstgörande, och en ledamot som var frånvarande
  syns inte. Ledamöter utan titel är därför ledamöter vid det mötet, inte
  nödvändigtvis hela periodens.
- Första protokollet med text ligger ibland långt in i perioden (2019–2022:
  KS 2021-01-19, KSAU 2021-01-05, Gymnasium & Arbetsmarknad 2020-11-04,
  Service 2021-01-21, Miljö & Hälsoskydd 2021-02-18, Valnämnden 2021-02-22).
  Då kan sammansättningen ha ändrats sedan valet. Datumet står i varje post.
- Arkivet saknar sidor för organ som hette annat före 2015 (Fritid &
  Folkhälsa, Funktionsstöd, Äldreomsorg, Kultur & Turism m.fl.), och flera
  nämnder saknar protokoll med text 2011–2014: Förskola & Grundskola,
  Individ & Familjeomsorg, Kultur & Fritid, Teknik, Valnämnden,
  Kommunrevisionen. KSAU 2011–2014 och 2015–2018 och KSAU:s arbetsutskott
  Förskola & Grundskola 2011–2014 saknar protokoll med text.
- Kommunfullmäktiges närvarolista (alla ledamöter) hämtas inte: protokollen
  har inte den layouten för alla perioder.
- Namn med brutna efternamn i listan (t.ex. "Kenth / Wallin (SD)") och
  titlar som hamnat på en egen rad läses inte ut; de finns i `block`.

### Personfiler för alla partier

`python3 scripts/bygg_personer.py` bygger `data/personer/<parti>.json` för
de nio partier som suttit i fullmäktige under de fem valen (M, S, C, L, KD, MP, SD, V, KB), samt `_utan_parti.json`. Partier som aldrig fått mandat saknar personfil.
Liberalerna tar med Folkpartiets förkortning (FP) som äldre namn.

| Parti | Personer | Med kandidatur | Med uppdrag |
|---|---|---|---|
| Moderaterna | 147 | 65 | 129 |
| Socialdemokraterna | 79 | 48 | 60 |
| Centerpartiet | 76 | 54 | 53 |
| Liberalerna | 64 | 37 | 45 |
| Kungsbackaborna | 61 | 50 | 17 |
| Sverigedemokraterna | 54 | 44 | 33 |
| Kristdemokraterna | 41 | 31 | 29 |
| Miljöpartiet | 38 | 31 | 20 |
| Vänsterpartiet | 34 | 25 | 16 |

Medborgerlig Samling, Alternativ för Sverige, Kungsbacka Framtidsparti och Kristna Värdepartiet har aldrig fått mandat och har ingen personfil (kandidatlistorna 2022 och 2026 finns kvar i `data/kandidater/`).

**Att veta**

- **Samma namn i flera partier** (7 namn): Agnetha Ernegård (KB, KFP; KFP-filen är borttagen),
  Charlotte Wennerberg (C, M), Fredrik Hansson (C, M), Lars-Ove Samuelsson
  (L, M), Maria Rasmussen (MP, V), Max Ramström (L, M), Stephan Philipson
  (KB, M). Det kan vara partibyten eller olika personer med samma namn;
  filerna avgör det inte, eftersom en ihopslagning vore en tolkning. Varje
  parti har sin egen post. (Åttonde "namnet" var "Vakant", se nedan.)
- **"Vakant"** är en tom plats i protokollet, ingen person: 5 rader hoppas
  över och listas under `ej_personer` i respektive partifil.
- **18 poster saknar parti i protokollet** (bl.a. stiftelsers och bolags
  funktionärer, och ett par namn utan partiangivelse); de ligger i
  `data/personer/_utan_parti.json` och kan inte föras till ett parti utan
  tolkning.
- Partiernas kortnamn i protokollen: M, S, C, KD, SD, L (FP), MP, KB, V.
  "MM" förekommer en gång i en närvarolista och är inte kopplad till något
  parti.
- **Bekräftat av uppdragsgivaren:** de åtta Kungsbackaborna som står på både
  2022 och 2026 års lista (Christer Perfjell, Lars Jönsson, Leif Gullvert,
  Mats Ståhlberg, Roger Larsson, Susanne Lundin-Larsen, Sven Rahm, Ulf
  Hellgesson) är samma personer. 2022 års uppgiftsrad för Kungsbackaborna
  saknar ålder (bara ort), så åldern kan inte användas som kontroll.

### Sökning efter valsedlar 2010, 2014 och 2018 (2026-11-08)

Sökt efter de nio partier som sitter i fullmäktige idag. Inget hämtbart hittat.

- **Länsstyrelsens valprotokoll på `historik.val.se`** är det dokument som
  har kandidatlistorna i valsedelsordning med personröster (bilaga 4,
  "valsedlar med kandidater") och valda (bilaga 2). Hela katalogen för 2018
  (`/val/val2018/slutresultat/protokoll/protokoll_<kommunkod>K.pdf`) ger nu
  404 för alla kommuner som provats (Kungsbacka 1384 och sex andra), och
  2014-filen är en sida med texten "Protokoll gallrat". Webbsökning visar
  utdrag ur 2018-filen med Moderaternas lista (plats 1–4 enligt utdraget:
  Hans Forsberg, Lisa Andersson, Christian Johansson, Maria Gathendahl),
  men utdragen är sammanfattade av sökverktyget och ingen siffra eller
  ordning därifrån är sparad.
- Partiernas dokument som hittades (Moderaternas länsstatistik,
  Liberalernas remissvar, Centerpartiets valplattform och
  nomineringsblad) innehåller inga kandidatlistor. Sveriges Radios
  valintervjuer 2014 är intervjuer, inte listor.
- **Väg som återstår:** protokollen över slutlig sammanräkning är allmänna
  handlingar och kan begäras från Länsstyrelsen i Hallands län (eller
  Valmyndigheten) för valen 2010, 2014 och 2018, kommun 1384.

### Valsedlar och valda 2010–2018: Valmyndighetens rådata (hittat 2026-11-08)

Sidan <https://www.val.se/valresultat-och-statistik/statistik-och-data/radata-fran-val-2002-2022>
länkar till äldre valpresentationer på `historik.val.se` med riksfiler. Där
finns listplatserna, men **namnen är gallrade av Valmyndigheten** ("Namnet
gallrat") och kandidatnumret är bara ett id inom ett val (det byter mellan
valen), så det går inte att para ihop valen via det.

| Val | Hela listan (plats, ålder, kön, ort, yrke) | De 61 valda (plats, parti, ålder, kön) |
|---|---|---|
| 2010 | ✓ `data/kandidater/2010.json` (11 partier, bara plats/kön/ålder; ingen ort eller yrke) | ✓ `data/valda/2010.json` |
| 2014 | ✓ `data/kandidater/2014.json` (10 partier; två valkretsar med identiska listor slås ihop) | ✓ `data/valda/2014.json` |
| 2018 | ✓ `data/kandidater/2018.json` (9 partier + 2 små) | ✓ `data/valda/2018.json` (med födelseår) |

Hämtat med `scripts/hamta_kandidaturer_historik.py` och
`scripts/hamta_valda_historik.py` (den senare kontrollerar 61 ledamöter och
mandaten per parti mot kommunens egna siffror). Det som saknas är **namnen**
på listorna 2014 och 2018 samt hela listan 2010. Namn finns bara i
protokollen över uppdrag (utan listplats), därav behovet av ett separat
steg som kopplar plats till person. Ålder, ort och yrke finns på båda sidor
för dem som också stod 2022 (då med namn).

2010 års listor kommer från valsedelsfilen
`historik.val.se/val/val2010/valsedlar/K/kommun/13/84/1384K.xml`
(platser med kön och ålder; ingen ort eller yrke). **Korskontroll:** för alla
61 valda 2014 och 2018 stämmer ålder och kön med kandidaten på den platsen
i listan, och för 60 av 61 2010. Avvikelsen 2010 är SD:s tredje mandat
(plats 3): XML-filen (tagen 2010-09-21) har bara två platser på SD:s
valsedel. Det testas uttryckligen och är inte åtgärdat.

### Matchningsförslag: vem stod på vilken plats 2010–2018 (`data/matchning/forslag.json`)

Byggd med `scripts/bygg_matchning.py`. **Förslag, inte fakta**: inget är
inlagt i personfilerna. Metoden (detaljer i skriptets docstring):

1. Kandidaturer länkas mellan valen (2010→2014→2018→2022; 2022→2026 på
   namn) per parti: ålder +4 år, samma ort/yrke-ord, samma kön där det är
   känt; bara ömsesidigt bästa par med tydlig marginal.
2. Spåren som når 2022 eller 2026 får det namnet, bakåt.
3. **Protokollen kontrollerar:** namnet slås upp bland partiets namn i
   protokollen för perioden (valbeslut, närvarolistor, fullmäktiges
   närvarologg). För de 61 valda 2014 är loggen en uttömmande lista över
   namnen: ett spårnamn som inte finns där avvisas, och övriga namn fördelas
   på platserna med ålder som villkor.

**Träffsäkerhet (mätt på 2022→2026, där namn finns i båda valen):** av 145
personer som stod båda gångerna gav metoden "stark" länk för 102, varav 98
(96 %) rätt, och "möjlig" länk för 26, varav 17 (65 %) rätt.

**Fullmäktiges närvarologg som kontroll (första loggen i arkivet för varje
period, `scripts/hamta_kf_logg.py`, `data/uppdrag/kf_logg_<datum>.json`):**

| Val | Logg | Dagar efter valet | Använd som |
|---|---|---|---|
| 2010 | 2013-10-08 | 1 115 | bekräftelse (5 ledamöter saknar parti i loggen) |
| 2014 | 2014-11-11 | 58 | **uttömmande** lista över de 61 valda |
| 2018 | 2019-08-13 | 338 | bekräftelse (ledamöter kan ha ersatts) |
| 2022 | 2022-10-18 | 37 | (namn finns redan) |

Alla fyra loggar har exakt 61 ordinarie ledamöter, och partifördelningen
stämmer med kommunens mandatfördelning för 2014, 2018 och 2022.

*2014 (loggen är första mötet):* av 29 valda som fick namn via spåren fanns
26 (90 %) i loggen; de tre som inte gjorde det (Madelene Höök, L plats 5;
Ulrika Nyhlén, M plats 20; Jon Thorbjörnson, V plats 2) är avvisade och
spåren märkta `avvisad_av_protokoll`. *2018:* av 37 valda med namn via
spåren fanns 35 (95 %) i loggen; de två som inte fanns där kan ha lämnat
innan 2019-08-13 och är märkta `spår, ej i loggen (kan ha lämnat)`, inte
avvisade.

| Val | Platser | Med namnförslag | Varav stark | Valda med namnförslag |
|---|---|---|---|---|
| 2010 | 266 | 24 | 0 | 13 av 61 |
| 2014 | 240 | 59 | 32 | 36 av 61 |
| 2018 | 280 | 112 | 75 | 42 av 61 |

Valda 2014: 26 via spår som loggen bekräftar, 10 där loggens namn och ålder
utesluter övriga platser, 25 med flera möjliga namn. Valda 2018: 35 via
spår som loggen bekräftar, 5 unika par namn–plats, 2 spår som saknas i
loggen, 19 med flera möjliga namn. Valda 2010: 10 bekräftade, 3 unika par.
**Begränsningar:** (a) loggarna 2010 och 2018 är från ett senare möte än det första, så ledamöter kan
ha ersatts och loggen kan inte användas som uttömmande lista där;
(b) 2022 och 2026 års listor saknar kön, så kön används sällan; (c) Socialdemokraterna
(2022 har inget yrke) och Kungsbackaborna (2022 har bara ort) matchar
svagare; (d) den som hoppar över ett val (stod 2014 och 2022 men inte 2018)
länkas inte; (e) partibyten följs inte (matchning sker inom partiet).

**Bestämda platser (`data/kopplingar_platser.json`, handunderhållen):**
uppdragsgivaren har avgjort två platser där Valmyndigheten gallrat namnet:
Moderaterna 2014 plats 5 = **Per Ödman** (valsedelsuppgift
"kommunstyrelseordförande, 67 år, Onsala") och Moderaterna 2018 plats 1 =
**Hans Forsberg** ("54 år, Kommunalråd, Kungsbacka"). De får säkerhetsgraden
`bestämd` och namnet sprids längs spåret: Hans Forsberg blir då 2010 plats 2
(46 år), 2014 plats 1 (50) och 2018 plats 1 (54), med ålder fyra år mellan
valen och med i fullmäktiges logg 2014 och 2019. Observation, inte beslut:
Per Ödmans 2010 kan vara plats 1 (63 år, M), men länken finns inte i
spåren (ålder +4 stämmer, men inga gemensamma yrkesord).

### Bekräftade namn och valda 2022/2026

- **Bekräftelse:** uppdragsgivaren har bekräftat att alla namnförslag i
  `forslag.json` (2026-11-08) stämmer. De är frysta i
  `data/matchning/bekraftade.json` (217 platser: 2010 28, 2014 71, 2018
  118; stark 117, möjlig 98, bestämd 2; de avvisade ingår inte) och byggs
  inte om utan `--bekrafta`. Personfilerna tar med dem som kandidaturer märkta
  `kalla: "matchning, bekräftad av uppdragsgivaren"`.
- **Valda 2022 och 2026** (`data/valda/2022.json`, `2026.json`) hämtas ur
  Valmyndighetens "ledamöter med historik" (ursprungligen valda = rader utan
  invalsdatum) och matchas mot partiets lista för listplats; båda har 61
  ledamöter och rätt partifördelning. Mellannamn ("Stig Anders Ekström") och
  en stavningsskillnad ("Ture"/"Thure" Sandén) matchas mot listans kortare
  namn när träffen är unik.
- Varje kandidatur i personfilerna har `vald` (true/false) och `kalla`.

**Status 2022 och 2026**

| | 2022 | 2026 |
|---|---|---|
| Valsedel, nio partier, namn och plats | ✓ 100 % | ✓ 100 % |
| Antal per parti mot Valmyndighetens filer | ✓ stämmer | ✓ stämmer |
| Valda (61, plats och namn) | ✓ | ✓ |
| KS, nämnder (ordförande, vice) | ✓ KF 2022-12-06 | väntar: KF 2026-12-08 |
| KSAU | ✓ KS 2023-01-10 | väntar: KS första mötet 2027 |
| Fullmäktiges logg | ✓ 2022-10-18 | väntar: protokollet 2026-11-03 |

**2018, valda (61): läge 2026-11-08.** 47 av 61 har bekräftat eller bestämt namn;
14 återstår: M plats 7, 8, 12, 15, 18 (fem namn, ingen ytterligare uppgift),
S plats 2, 6, 7, 8 (Tolinsson 50/50 på plats 2 eller 8; Wäst och Heikkinen
Breitholtz på 6/7), SD plats 5, 6, 9 (Krantz, Fransson, Brynielsson), C plats 4
och L plats 2 (innehavarna hade lämnat före loggen 2019-08-13).
Bestämda av uppdragsgivaren 2026-11-08: S 9 Maj-Britt Rane-Andersson, SD 3 Tommy
Bech, V 1 Maria Rasmussen ("mycket troligt samma" som MP 2026 plats 21; partibyte
V → MP, `data/kopplingar.json` k-rasmussen), V 2 Kristina Rasmussen (följer av V 1).

**M 2018, de fem sista platserna (7, 8, 12, 15, 18):** pool i loggen 2019-08-13: Björck,
Sundvall, Wallenstein, Eck, Reimertz. Plats 12 (59 år, kvinna) = Charlotte Wallenstein
(bestämd: uppdragsgivaren, "Wallenstein är kvinna"; enda kvinnoplatsen). Plats 15 =
Franklin Eck föreslås (2014 plats 9 "herr, Särö" ↔ 2018 plats 15 "Herr, Särö"; i loggen 2014),
ej bestämd. Uppdragsgivaren: Björck och Påsse har *olika* ålder, så de kan inte båda stå på
plats 7 och 8 (båda 48 år, född 1970), som sökutdraget angav; den av dem som är 48 står på
7 eller 8, den andra troligen på plats 18 (64 år). Ann-Helene Reimertz var ersättare 2018 och
rykte upp (ordinarie i loggen 2019-08-13); en ursprunglig innehavare av en av platserna 7, 8,
18 hade då lämnat. Ålder på Ratsit slogs inte upp av skriptet/assistenten (sökverktyget
avböjde uppslag av privatpersoners ålder).
**Uppdatering:** uppdragsgivaren bedömer att sökutdragets placering stämmer till ca 90 %:
plats 7 Ulric Björck, plats 8 Kalle Påsse Sundvall, plats 15 Franklin Eck lades in som
`trolig (uppdragsgivaren: ca 90 %)` (platserna 7/8 kan i princip vara omkastade). Dagens
åldersskillnad mellan Björck och Påsse är förenlig med att båda var 48 år på valdagen.
Plats 18 (64 år, Civilekonom, Kullavik) är kvar utan namn: ursprunglig innehavare okänd
(lämnade före loggen 2019-08-13; Ann-Helene Reimertz rykte upp). Personuppslag på
Ratsit/Hitta/Mrkoll gjordes inte.
**Rättelse (Påsse är 56 år idag, yngst):** plats 7 och 8 är båda födda 1970 och är därför
56 år idag. Är Påsse yngst kan Björck inte vara den andre av dem. Ulric Björck flyttades
till **plats 18** (64 år, Civilekonom, Kullavik; trolig). Kalle Påsse Sundvall står kvar som
`möjlig (plats 7 eller 8)` på plats 8 (sökutdraget). Platsen i 7/8 som blir över hade en
ursprunglig innehavare som lämnade före loggen 2019-08-13. Sökutdraget hade alltså fel för
Björck, vilket sänker förtroendet för det.
**Nedgradering:** uppdragsgivaren vet inte Björcks ålder, så Ulric Björck på M 2018 plats 18 är
`möjlig` (inte trolig). Gäller bara om Påsse är yngre än Björck; annars hör Björck till plats 7/8.
**Åter:** uppdragsgivaren tror att Ulric Björck är Fil. dr, vilket är plats 7 ("Fil. dr, Kungsbacka").
Då är Kalle Påsse Sundvall plats 8 ("Administrativ chef, Onsala") och sökutdraget stämmer.
M 2018 plats 7 och 8 är båda `trolig`. Plats 18 (64 år, Civilekonom, Kullavik) är åter utan
namn: ursprunglig innehavare okänd (lämnade före loggen 2019-08-13).
**Avgjort:** Kalle Påsse Sundvall uppger än idag att han är administrativ chef → M 2018 plats 8
(`bestämd`); Ulric Björck = plats 7 (`bestämd`, följer av Påsse). Källa för att Björck satt i
fullmäktige efter valet 2018: Norra Halland 2019-04-12 ("Vårdordförande får kritik").

### 2014: loggordningen löser alla 61 valda (2026-11-08)

Fullmäktiges logg 2014-11-11 (första mötet) listar ledamöterna parti för parti, och *inom
partiet valkrets för valkrets (västra före östra) i Valmyndighetens mandatordning*. 2014 hade
två valkretsar och mandaten räknas per valkrets, vilket är varför en global mandatordning inte
stämde. Regeln stämmer för alla 38 redan kända namn (0 fel; Moderaterna 12 av 12) och för de 9
som tidigare bestämts med ålder (9 av 9). Med den har alla 61 valda 2014 ett namnförslag
(`grund: "loggordning (valkrets, mandat)"`, 20 platser, säkerhet stark); används bara när den
stämmer för alla kända namn (`loggordning_kontroll` i forslag.json).

Två tidigare avvisanden var fel: V plats 2 var Jon Thorbjörnsson (stavning i loggen med dubbelt s;
jämförelsen tolererar nu stavningsskillnader), och L plats 5 är Madelene *Nordström* i loggen
(Madelene Höök 2019 är sannolikt samma person under nytt efternamn; ej avgjort). M plats 20 är
Bengt Adolfsson, inte Ulrika Nyhlén.

**Moderaterna 2014:** 1 Hans Forsberg, 2 Lisa Andersson, 3 Christian Johansson, 4 Marianne
Kierkemann, 5 Per Ödman, 6 Axel Storckenfeldt, 7 Ulrika Jörgensen, 8 Hravn Forsne, 9 Franklin
Eck, 10 Anders Ekström, 11 Ulla Krantz, 12 Frida Schill Örne, 13 Per Stenberg, 14 Lars Thelén,
15 Christina Äng, 16 Maria Gathendahl, 17 Lena Reimertz Thelén, 18 Peter Söderberg, 19 Thure
Sandén, 20 Bengt Adolfsson, 21 Marianne Pleijel. Franklin Eck på 9 och Per Ödman på 5 stämmer
med oberoende bedömningar (kandidatspår respektive uppdragsgivaren).

**Fryst 2026-11-08 (uppdragsgivarens val, alternativ 1):** de loggordningsbaserade namnen för valda 2014
frystes i `data/matchning/bekraftade.json` (`bygg_matchning.py --bekrafta=2014`, additivt; 243 platser
totalt). De 20 loggordningsposterna har `status: "härledd ur fullmäktiges loggordning (valkrets, mandat),
verifierad; frusen enligt uppdragsgivarens val"` och skiljs därmed från namn uppdragsgivaren själv
bekräftat. Oberoende kontroll: alla 10 åldersjämförelser mot 2018/2022/2026 stämde.

### 2018: loggplats-regeln (listplatsordning i senare logg), frusen 2026-11-08

2018 hade en enda valkrets, och fullmäktiges logg 2019-08-13 ligger inom varje parti i
listplatsordning: den n:te i loggen sitter på partiets n:te valda listplats (50 av 52 kända namn
stämmer; de två avvikelserna är en stavning, Knutas Erik/Eric, och en ersättare, KD plats 4).
Loggen visar dock vem som *satt* på platsen vid mötet. Ett namn vars ålder i andra val strider mot
platsen behandlas därför som `ersättare på platsen` och sparas som `innehavare_logg`, inte som vald:

| Plats | Innehavare i loggen 2019-08-13 | Varför ersättare |
|---|---|---|
| C 4 (55 år, K) | Henrik Arnesson | 52 år 2022 → 48 år 2018 |
| L 2 (58 år, M) | Max Ramström | 37 år 2018 (samma person som M-Ramström) |
| S 6 (42 år, M) | Kent Stenhammar | 74 år 2022 → 70 år 2018 |
| M 18 (64 år, M) | Ann-Helene Reimertz | sökutdrag: ersättare; ej frusen |

Frysta (alternativ 1, härledda): S 2 Johan Tolinsson och SD 9 Thord Brynielsson (stark; ålder i andra
val stämmer), S 7 Sara Heikkinen Breitholtz, S 8 Rickard Wäst, SD 5 Roger Krantz, SD 6 Bengt Fransson
(möjlig; ingen ålder att kontrollera mot). Dessutom frystes V 3 Jon Thorbjörnson (möjlig; spår: 2014
plats 2, 38 år → 2018 plats 3, 42 år; 2022 "riksdagsledamot, Vallda"). M 18 är undantagen
(`UTESLUTNA` i bygg_matchning.py).

### 2010: samma regel med loggen 2013-10-08 (förslag, ej fryst)

Loggen 2013-10-08 är den första fullmäktigeloggen i arkivet för perioden (1 115 dagar efter valet) och
ligger parti för parti (M, C, L, KD, S, V, MP, KB, SD; fem ledamöter saknar parti i systemet och ingår i
blocket där de står: KB 4 och SD 3). Inom partiet: valkrets (västra före östra) och Valmyndighetens
mandatordning, som 2014. Regeln stämmer för alla 15 kända namn. 57 av 61 valda 2010 får ett namnförslag:
22 `stark` (namnet har en ålder i annat val som stämmer), 20 `möjlig` (loggplats utan ålder att kontrollera
mot), 12 via kandidatspår, 3 unika par. 4 platser är `ersättare på platsen` (ålder strider mot platsen):
C 1 (Kerstin Ekman-Hake), M 19 (Anders Ekström), MP 1 (Clas Rosander), S 6 (Ingela Hansson).

**Oberoende kontroll:** 48 av 48 åldersjämförelser mot samma namn bland de valda 2014/2018 stämmer (ålder +4
respektive +8 år), varav 29 för namn som kom från loggplats-regeln. Eftersom loggen är tre år in i perioden
kan en ersättare ha tagit en plats utan att åldern kan jämföras; de 20 `möjliga` är därför de mest osäkra.
Moderaterna 2010 (24 valda): 1 Per Ödman, 2 Hans Forsberg, 3 Marianne Kierkemann, 4 Lisa Andersson, 5 Per
Stenberg, 6 Jan Österdahl, 7 Kjell-Åke Andersson, 8 Franklin Eck, 9 Michael Cassaras, 10 Thure Sandén, 11
Annika Carlsson, 12 Inge Sundberg, 13 Kalle Sundvall, 14 Karin Fahlström Augustsson, 15 Lars Stranne, 16
Margareta Ödman, 17 Lena Reimertz Thelén, 18 Charlotte Wallenstein, 19 (ersättare på platsen), 20 Ingvar
Orrelid, 21 Fredrik Hansson, 22 Christian Johansson, 23 Peter Söderberg, 24 Bengt Adolfsson.

### Oberoende kontroller av namnförslagen (`scripts/kontrollera_matchning.py`, `data/matchning/kontroller.json`)

Varje förslag kontrolleras mot sådant som inte användes för att ta fram det: (A) ålder, samma namn i
annat val ska skilja lika många år som valen; (B) kön, samma namn på en plats i annat val ska ha samma
kön (platsens kön enligt Valmyndigheten, inte en gissning från namnet); (C) en andra fullmäktigelogg
(2014-04-08, delvis läsbar: Moderaterna, C, KD, V jämförbara) för att se om innehavaren på platsen är
densamma över tid; (D) att namnet finns bland partiets namn i protokollen för perioden.

Resultat 2026-11-08: ålder 2010 130/130, 2014 146/147, 2018 173/174; kön 2010 87/87, 2014 84/84, 2018
101/101; loggen 2014-04-08 identisk med 2013-10-08 för M, C, KD och V (32 av 32 platser). De två
åldersavvikelserna gäller Kenth Wallin (SD): hans åldrar i 2022 och 2026 års listor (80, 82) ligger bara
två år isär mellan valen, ett källfel. De fem "saknas i protokoll" 2010 är ledamöterna utan parti i loggen
(KB 4/20/21, SD 1/2). **Ett fel hittades och rättades:** det frusna 2018-förslaget Renée Sylvan på S 48
(man) strider mot att hon är kvinna på S 9 både 2010 och 2014; borttaget (`UTESLUTNA`).

**Fryst 2026-11-08 (uppdragsgivaren: "godkänn alla, en bra gissning"):** de 42 härledda namnen för valda 2010
(22 stark, 20 möjlig; `bygg_matchning.py --bekrafta=2010`) ligger i `bekraftade.json` (301 platser totalt) och
personfilerna, märkta med säkerhetsgrad och `status: härledd ur fullmäktiges logg…`. De 20 "möjliga" saknar
oberoende kontroll (ingen ålder eller kön i annat val) och är en bra gissning, inte bekräftade. Fyra platser är
`ersättare på platsen` och har inget namn som vald (C 1, M 19, MP 1, S 6). SD 2010 plats 3 saknas på den hämtade
listan (XML-filen har två SD-platser), så personens kandidatur har `plats_saknas_pa_hamtad_lista`.

### Vad de valdes till (`data/valdes_till/<val>.json`, `scripts/bygg_valdes_till.py`, 2026-11-08)

Kopplar personerna på valsedlarna (personfilerna: plats och om platsen blev ett mandat) till **KS** (ledamot,
ersättare, ordförande, 1:e/2:e vice), **KSAU** (samma) och **ordförande/vice ordförande i en nämnd**. Övriga poster
(revisorer, bolag, nämndledamöter, nämndernas egna utskott, externa nämnder som Patientnämnd Halland) ingår inte.

| Val | Källa | Läge |
|---|---|---|
| 2026 (2027–2030) | fullmäktiges beslut 2026-12-08 | **KSAU väntar**: 35 personer; KS 15 ledamöter + 15 ersättare, 27 nämndposter (ordförande/vice); alla knutna till plats på valsedeln, 33 valda i fullmäktige. KSAU väljs av KS 2027-01-12 |
| 2022 (2023–2026) | fullmäktiges beslut 2022-12-06 + KS 2023-01-10 | **komplett**: 38 personer; KS 15 ledamöter + 15 ersättare, KSAU 6 + 6, 28 nämndposter (ordförande/vice); alla knutna till plats på valsedeln, 35 valda i fullmäktige |
| 2018 (2019–2022) | närvarolistor, upp till sex första protokoll med text per organ | **partiell**: 28 personer; KS 15 av 15 (12 ledamöter + ordförande + två vice), KSAU 5 av 6, nämnders ordförande/vice där titeln står direkt efter namnet; inga ersättare. Varje uppdrag har `fran_forsta_motet`: de som syns först senare är byten under perioden (10 rader, bl.a. Vård & Omsorg: Björck först, Lisa Andersson senare) |
| 2014 (2015–2018) | fullmäktiges beslut 2014-12-09 + KS 2015-01-20 | **komplett**: 43 personer; 9 saknar plats på valsedeln eftersom de inte var valda och platser utanför de valda saknar namn |
| 2010 (2011–2014) | närvarolistor | **partiell**: 22 personer; KS 15 av 15 (1:e vice saknas pga titel på egen rad), inga KSAU-protokoll med text; flera nämnder saknas i arkivet |

`luckor` i varje fil listar de utan plats på valsedeln och de som står på listan men inte blev valda i fullmäktige
(2022: Heinrich Kaufmann, Marie Wadström, Marianne Pleijel, 2014: Bengt Alderin, Marie Wadström).

### Nämndprotokollen läses djupare (2019–2022 och 2011–2014), 2026-11-08

`hamta_narvaro.py` hämtar nu upp till 12 protokoll med text per organ för perioderna utan fullmäktiges beslut, och läser
titlar som bryts över två rader ("…, 1:e vice" / "ordförande"): vice ordförande och 2:e vice, som tidigare föll bort, kommer nu
med. Ordförandens underskrift ("Ordförande Thure Sandén (M)") lagras per protokoll (`ordforande_underskrift`, 133 av 211) men
används **inte** som uppdragsrad: den visar vem som ledde just det mötet, så vice ordförande dyker upp som ordförande. Det
syntes som brus (t.ex. Hravn Forsne som ordförande i Vård & Omsorg) och OCR-fel ("Tisa Andersson").

Fullmäktiges protokoll gav nästan inget om nämndordförande (en träff, 2014-08-12 Harald Pleijel, Teknik).

**Hål som kvarstår och varför**
- 2019–2022: Gymnasium & Arbetsmarknad (första text 2020-11), Service (2021-01), Miljö & Hälsoskydd (2021-02), Valnämnden
  (2021-02), Individ & Familjeomsorg (2020-04), Förskola & Grundskola och Teknik (2020-01) saknar protokoll med text för de första
  åren. Där är ordförande och vice vid periodens start okända; senare byten syns som `fran_forsta_motet: false`.
- 2011–2014: Förskola & Grundskola, Teknik, Individ & Familjeomsorg, Kultur & Fritid, Valnämnden och KSAU saknas helt i arkivet
  (organen hette annat före 2015 eller är inte hämtade). KS 12 ledamöter + ordförande + två vice = 15 av 15.
- KSAU 2019–2022: 5 av 6 ledamöter, inga ersättare.


### Sidan "Efter valet" (`docs/efter-valet.html`, `data/styre.json`, 2026-11-08)

Sidan visar `data/valdes_till/` och `data/personer/` per listplats; inget nytt datat hämtas.
- **Styrande partier** (`data/styre.json`) används bara för sorteringen. Bara 2023–2026 är styrkt
  med fristående källa (Hyresgästföreningen, URL i filen); övriga perioder är uppgift från
  uppdragsgivaren och märks `styrkt: false` på sidan. 2027–2030 saknas: ingen koalition är känd.
- **2018 och 2010**: valbeslut saknas, uppdragen kommer ur närvarolistor. En tom ruta betyder
  "inte funnet", inte "nej"; ersättare saknas. 2022 och 2014 är kompletta ur besluten.
- **2026**: KS, ordförande och vice ordförande ur fullmäktiges beslut 2026-12-08. KSAU väljs av KS
  2027-01-12; den kolumnen visar "inte beslutat än" tills dess (status `ksauVantar`).
- **Platser utan namn** (ersättare på mandatplats): 2018 C4, L2, S6, M18; 2010 C1, M19, MP1, S6.
- SD 2010 plats 3 saknas på Valmyndighetens lista och läggs till ur mandatfilen (`platsSaknasPaLista`).

### Ersättare, ort och platskartan på "Efter valet" (2026-11-08)

- **Ersättare i fullmäktige**: Valmyndighetens `ledamoter_och_ersattare_utokad.csv` (länkad från
  val.se, "Nuvarande och avgångna ledamöter") finns för 2022 och 2026 och visar de *nuvarande*
  ersättarna med ersättarordning (filens datum sparas som `uppgift_per`); för 2022 alltså efter fyra
  års byten (M:s ersättare börjar på plats 23, inte 20). Ingen ursprungsfil för ersättare finns.
  För 2010, 2014 och 2018 provades `historik.val.se` (`ledav/`-katalogerna, statistiksidorna
  "Valda ledamöter vid valet" och kommunens `valda.html`): bara ledamöter, inga ersättare.
  Hämtas av `scripts/hamta_kf_ersattare.py` till `data/valda/ersattare_<val>.json`.
- **Ersättare i KS och KSAU** 2019–2022 och 2011–2014: närvarolistorna visar bara *tjänstgörande*
  ersättare (högerkolumnen "ersätter …"); de tas med som roll `ersättare` i `data/valdes_till/`
  (6 resp. 2 personer i KS). De ordinarie ersättarlistorna är okända.
- **KS 2019–2022 är en ögonblicksbild från 2021-01-19** (första KS-protokollet med text), två år in i
  perioden och efter att Hans Forsberg lämnat; KSAU 2021-01-05. KS 2011–2014: 2013-08-20. Datumen
  ligger i `protokollDatum` i `docs/data-efter-valet.json` och står på sidan. Det förklarar varför
  M 2018 har KS på platserna 2, 4, 6, 8, 10, 14 (kontrollerat mot matchningen: plats 8 är "bestämd").
- **Ort** tas ur Valmyndighetens uppgiftsrad (kandidatens egen uppgift). Raden är fritext och ordningen
  skiljer mellan partier ("59, Kolla, Kommunalråd", "57 år, trädgårdsmästare, Onsala", "kommunalråd,
  Kullavik, 55 år"), så orten känns igen mot listan `ORTER` i `bygg_efter_valet.py` (de orter som
  förekommer i raderna), inte på platsen i raden. Valmyndighetens eget ortfält 2018 är
  folkbokföringskommunen ("Kungsbacka" för alla) och används inte – ett första försök tog det, fel.
  2010 saknar uppgiftsrad; övriga år saknar orten bara för enstaka kandidater som angav ålder och yrke.
- Namnmatchningen mot listan normaliserar nu accenter ("Nyhlén" i filen, "Nyhlen" på listan).

## Efter regionvalet: regionfullmäktige i Region Halland (2026-12-08)

Sidan `docs/efter-regionvalet.html` motsvarar "Efter valet" för regionfullmäktige. Allt rådata ligger
i `data/regionfullmaktige/` och hämtas av tre skript; `scripts/bygg_efter_regionvalet.py` bygger
`docs/data-efter-regionvalet.json` ur dem utan att hämta något.

### Valsedlarna (`kandidater_<år>.json`, `scripts/hamta_rf_valsedlar.py`)

- Källa: <https://data.val.se/assets/valtillfallen/val2022/valdata/partier/kandidatur_RF_13.json> och
  samma adress för `val2026` (sidan för människor: <https://data.val.se/val2022/partier/valsedlar/valtyp/RF/omrade/13>).
  Formatet är detsamma som för kommunvalet, med fileKey `RF_13`; båda åren kontrollerades.
  `val2010`, `val2014` och `val2018` ger 404 (kontrollerat 2026-12-08).
- **Flera valsedlar per parti.** 2022 hade Moderaterna fyra (listnummer 2673 Falkenberg-Hylte, 2674
  Halmstad-Laholm, 2876 Varberg, 2879 Kungsbacka), utan namn gemensamma. 2026 hade Sverigedemokraterna
  två, båda "Region Halland" (7939 med 65 platser, 10538 med 62): samma namn ett steg förskjutet, och 7939
  har fem platser "inte lämnat förklaring". Rösterna på ett partis valsedlar räknas samman, så ingen
  av dem är partiets lista: sidan visar varje valsedel för sig och låter läsaren välja.
- **Utan samtycke.** En kandidat som inte lämnat samtycke till publicering står som "inte lämnat
  förklaring" med `samtycke: false` (2022: S plats 19 och 66, C 20, KD 4; 2026: L 14 och 17, SD 7939
  plats 1, 22, 36, 59 m.fl.). Namnet visas inte, och platsen kopplas aldrig till en person.
- Valsedlarna saknar kandidatnummer. Kopplingen till ledamöter och ersättare görs därför på namn.

### Ledamöter och ersättare (`ledamoter_<år>.json`, `ersattare_<år>.json`, `scripts/hamta_rf_valda.py`)

- Källor: <https://resultat.val.se/filer/val2022/info/ledamoter_med_historik.csv>,
  <https://resultat.val.se/filer/val2022/info/ledamoter_och_ersattare_utokad.csv> och samma för
  `val2026` (länkade från val.se, "Nuvarande och avgångna ledamöter"). Raderna med valtyp `RF`, länskod
  13 och "Val till" = "Regionfullmäktige i Region Halland". Kolumnerna är desamma båda åren
  (kontrollerat); radslut är CR, och filens första rad bär datumet (`uppgift_per`: 2026-10-30 för 2022,
  2026-12-08 för 2026).
- 71 ursprungligen valda båda åren. 2022: S 21, M 17, SD 12, C 7, KD 6, L 4, V 4 (MP fick inga mandat).
  2026: S 19, M 18, SD 12, KD 7, C 5, V 4, L 3, MP 3.
- **Byten.** Den som tagit över ett mandat har invalsdatum och samma "Mandat (invalsordning)" som den
  som avgick, med avgångsdatum samma dag. 2022: elva byten (bl.a. två i M redan 2022-12-06). 2026: ett
  (L, 2026-11-27).
- **Personval** står i kolumnen Personvald. 2022: C plats 1 och SD plats 1. De valda följer inte alltid
  listordningen: S 2022 fick mandat på plats 1–18 och 20–22 (plats 19 har inte lämnat samtycke och fick
  inget mandat), KD 2022 på plats 1–3 och 5–7.
- **Ersättarna** är indelade i ersättargrupper, och ordningen gäller inom gruppen. Moderaterna 2022
  har fyra grupper, en per valsedel; övriga partier en. Filen visar ersättarna vid `uppgift_per`, inte
  de ursprungligen utsedda.

### Uppdragen 2023–2026 (`uppdrag_2022.json`, `scripts/extrahera_rf_uppdrag.py`, `scripts/valforteckning.py`)

- **Regionfullmäktige 2022-12-14 § 128**, "Val till styrelse, nämnder och uppdrag för
  mandatperioden 2023-2026" (RS220689): fullmäktige utsåg ledamöter och ersättare "i enlighet med
  valberedningens förslag". Valförteckningen (valberedningens förslag 2022-12-09) är bilagd protokollet,
  s. 18–39:
  <https://politik.regionhalland.se/committees/regionfullmaktige/mote-2022-12-14/protocol/fullmaktige-protokoll-14-december-2022pdf?downloadMode=open>
  (sha256 `265a79ee20d950f0666251392cec178b9db1e1a7d2169f99138724c78b7a921c`, samma fil som i datapoolen regionhalland).
- **Regionstyrelsen 2023-01-11 § 4**, "Beslut - Valärende 2023-2026 för Regionstyrelsen" (RS220690):
  styrelsen utsåg arbetsutskottet, hälso- och sjukvårdsutskottet, tillväxtutskottet och beredningen
  för social hållbarhet enligt "Valärenden för regionstyrelsen". Den förteckningen ligger i kallelsen,
  inte i protokollet:
  <https://politik.regionhalland.se/welcome-sv/namnder-styrelser/regionstyrelsen/mote-2023-01-11/agenda/valarenden-for-regionstyrelsenpdf?downloadMode=open>.
  Protokollet nämner inga ändringar på mötet; skulle sådana ha gjorts syns de inte här.
- PDF:erna läses med pdfplumber, vars text kommer i läsordning (datapoolens Markdown lägger
  tabellerna efter sidans text, så ett organs rubrik och rader hamnar isär där). Varje organ i
  `ORGAN` i skriptet kontrolleras mot förteckningens egen rad "Antal ledamöter: X + Y". De två nämnder
  som är gemensamma med länets kommuner anger hela nämnden (11 + 11) men listar bara regionens fem plus
  fem och en vice ordförande som kommunerna nominerar; där kontrolleras 6 + 5. Källans stavfel
  "Ordförade" läses som ordförande.
- Med: regionstyrelsen och arbetsutskottet (ledamot eller ersättare), och ordförande och vice
  ordförande i dem, i utskotten, beredningen, krisledningsnämnden, de sju driftnämnderna och de två
  gemensamma nämnderna. Inte med: bolag, stiftelser, revisorer, valberedningen och samverkansorgan
  utanför regionen. Uppdragen är besluten vid periodens början; byten under perioden syns inte.
- **2027–2030 är inte beslutat.** Regionfullmäktige väljer vid sammanträdet 2026-12-09 (valberedningens
  förslag 2026-12-05 ligger i kallelsen men visas inte). Arbetsutskottet väljs av regionstyrelsen
  därefter. När protokollen finns läggs besluten till i `BESLUT` i `extrahera_rf_uppdrag.py`.

### Kopplingen av namn till platser (`scripts/rf_matchning.py`)

Inom partiet, över alla dess valsedlar. Accenter och tecken tas bort ("Babic´" = "Babic"). Säker:
samma ord, eller det kortare namnets ord i det längre med samma efternamn (fler förnamn i
Valmyndighetens fil: "Anna Margit Bik" = "Margit Bik"). Osäker (märks på sidan, med källans stavning):
samma förnamn och ett tillagt efternamn ("Louise Uvenfeldt Hermelin"), eller ett efternamn eller
förnamn som bara liknar ("Charlotta Jonsson"/"Jonson", "Agnes Hulthén"/"Hultén", "Patrik Thorsson
Nilsson"/"Patrik T. Nilsson"). Samma namn på två valsedlar är samma person bara om uppgiftsraden också
är densamma (SD 2026). Inte kopplade, och listade under partiets tabell:

- 2022: Lars-Göran Nilsson (KD, ersättare; valsedeln har "Bobbo Nilsson"), Hanna Axelsson (M,
  ersättare; valsedeln har "Houda Axelsson"), Karl Fredrik Jensen (S, ersättare; valsedeln har "Fredrik
  Jarlestål Jensen"), Peter Wesley (KD, 1:e vice ordförande i Ambulans, diagnostik och hälsa; stod inte
  på någon valsedel) och Andreas Engebrethsen (S, vice ordförande i den gemensamma nämnden, nominerad av
  kommunerna).
- 2026: Lars-Göran Nilsson (KD, ledamot; valsedeln har "Bobbo Nilsson" på plats 7). Partiet har därför
  sju mandat men sex bockar.

Ingen av dessa är gissad som samma person.

### Ombyggnad när ny data kommer

```
python3 scripts/hamta_rf_valsedlar.py      # valsedlarna
python3 scripts/hamta_rf_valda.py          # ledamöter, byten och ersättare (uppgift_per flyttas fram)
python3 scripts/extrahera_rf_uppdrag.py    # valbesluten i BESLUT (kräver pdfplumber)
python3 scripts/bygg_efter_regionvalet.py
cp docs/data-efter-regionvalet.json tests/fixtures/data/
```

Fler val (2010–2018) kräver valsedlar ur annan källa och läggs till i `VAL` i byggskriptet; sidan
läser valen ur datafilen och behöver inte ändras.
