# Kungsbacka i siffror

**Hemsidan:** <https://moggleif.github.io/politik/>

Fristående, helt statiska sammanställningar av offentliga siffror om
Kungsbacka &ndash; från kommunen, SCB, Skolverket, Kolada och
Göteborgsregionen &ndash; med alla källor länkade.

Sidorna visar vad siffrorna är, var de kommer ifrån och hur de är
framräknade. De drar inga slutsatser, väger inte samman till omdömen och
säger ingenting om framtiden. Två beräkningar kommer inte färdiga ur en
källa: kohortframskrivningen på 16&ndash;19-sidan och omräkningen till
fasta priser på kostnadssidan. Båda är utmärkta som sådana, och båda
beskrivs där de används.

**Befolkningsprognoser** &ndash; hur träffsäkra kommunens prognoser har varit,
inklusive långtidsprognoserna. Prognossiffrorna kommer ur kommunens egna
prognosrapporter och jämförs med den faktiska folkmängden enligt SCB:s
officiella befolkningsstatistik.

- [Hela befolkningen](https://moggleif.github.io/politik/befolkningsprognos.html)
- [16–19 år, gymnasieåldern](https://moggleif.github.io/politik/gymnasiealdern.html)
  &ndash; innehåller också en **kohortframskrivning**: de barn som redan bor i
  kommunen blir ett år äldre varje år, så antalet 16&ndash;19-åringar om
  k år är summan av dagens 16&nbsp;&minus;&nbsp;k … 19&nbsp;&minus;&nbsp;k-åringar.
  Ingen modell och inga födelsetal, men inte antagandefri: att bära varje
  kohort rakt fram förutsätter noll nettoflyttning och ingen dödlighet.
  Just därför fungerar den som jämförelsepunkt mot kommunens prognos
  &ndash; det syns tydligt vad den utelämnar. Den ritas orange, och görs i en
  årgång per årsskifte &ndash; precis som kommunen gör en ny prognos varje
  år &ndash; så att de två modellerna går att ställa mot varandra vid samma
  horisont. Årgångarna har ett eget diagram; att lägga två linjeknippen med
  var sin färgramp i samma bild går inte att läsa.

**Befolkningsprognoser i Varberg** &ndash; exakt samma tre sidor för
grannkommunen Varberg, byggda med samma skript och samma beräkningar:
kommunens prognoser 2017&ndash;2026 mot SCB:s utfall. Två skillnader
följer av Varbergs eget material: gymnasieåldern är **16&ndash;18 år**
(Varbergs prognoser delar in ungdomarna i 16&ndash;18 och 19&ndash;24 år,
så 16&ndash;19 går inte att läsa ut ur dem), och årgångarna
2017&ndash;2021 kommer ur kommunbudgetarnas prognostabeller, som bara
redovisar ett urval år. 2022 års rapport är raderad och finns inte
arkiverad. Vad som finns och vad som saknas står i `data/KALLOR.md`.

- [Hela befolkningen](https://moggleif.github.io/politik/varberg-befolkningsprognos.html)
- [16–18 år, gymnasieåldern](https://moggleif.github.io/politik/varberg-gymnasiealdern.html)
  &ndash; med kohortframskrivningen av 16&ndash;18-åringarna
- [0–15 år, förskole- och grundskoleåldern](https://moggleif.github.io/politik/varberg-barn-och-unga.html)
  &ndash; enbart faktiskt utfall enligt SCB

**Betygen på gymnasiet** &ndash; vad eleverna hade med sig in, och vad de gick
ut med, program för program. Enheten är programmet och inte skolan på båda
sidorna: kommunen flyttar program mellan Aranäsgymnasiet och Elof Lindälvs
gymnasium, och en serie per skola skulle brytas av en organisationsförändring
i stället för av att utbildningen ändrats.

- [Platser på programmen](https://moggleif.github.io/politik/platser.html)
  &ndash; hur många platser nämnden för Gymnasium & Arbetsmarknad beslutar
  att varje program ska erbjuda, läsåren 2024/25&ndash;2027/28. Det är ett
  beslut kommunen fattar, inte ett utfall: talen säger ingenting om hur
  många som sökte eller kom in. Platserna summeras över skolorna de år ett
  program funnits på båda &ndash; platser är additiva, till skillnad från
  meritvärden. Sidan visar också **hur många som faktiskt började**: antalet
  elever i årskurs 1 på samma program, kommunens båda gymnasieskolor,
  läsåren 2011/12&ndash;2025/26, ur Skolverkets elevstatistik. De två måtten
  har var sitt diagram och var sin tidsaxel &ndash; utbudshandlingarna går
  bara tillbaka till 2024, elevstatistiken till 2011. För de läsår som har
  båda talen visar sidan också **skillnaden** mellan dem, program för
  program: elever i årskurs 1 minus platser, med summan räknad över de
  program som har båda talen. Skillnaden är inte outnyttjade platser
  &ndash; platserna beslutas hösten innan, eleverna räknas den 15 oktober
  läsåret därpå, och emellan ligger ansökan, antagning, omval och avhopp
- [Meritvärden vid antagningen](https://moggleif.github.io/politik/meritvarden.html)
  &ndash; meritvärdena hos dem som antogs, ur Göteborgsregionens (GR)
  statistik över slutantagningen, 2017–2026
- [Slutbetyg från gymnasiet](https://moggleif.github.io/politik/slutbetyg.html)
  &ndash; betygspoäng, examensgrad och högskolebehörighet hos avgångseleverna
  på Aranäsgymnasiet och Elof Lindälvs gymnasium, ur Skolverkets statistik,
  2014–2025
- [Kursbetyg per program](https://moggleif.github.io/politik/kursbetyg.html)
  &ndash; andelen avgångselever med minst E i var och en av de
  gymnasiegemensamma kurserna och gymnasiearbetet, program för program, i
  kommunens egna gymnasieskolor och i riket, läsåren 2013/14&ndash;2025/26,
  ur Skolverkets statistik. Antalet elever står vid varje tal och i
  pekrutan, och en tabell visar hur många procentenheter en elev väger på
  varje program. Kursen ställs också bredvid samma årskulls betyg i
  motsvarande ämne i nian. Riket räknas ur kommunernas tal, vägda med
  antalet elever. Nämndens huvudmannarapporter 2024 och 2026 har samma tal
  för programgrupperna; ett test i
  [`tests/test_kursbetyg_filer.py`](tests/test_kursbetyg_filer.py) håller
  det.
- [Från antagning till examen](https://moggleif.github.io/politik/antagning-till-examen.html)
  &ndash; antagningen år X ställd mot avgångseleverna år X&nbsp;+&nbsp;3 för
  samma program. Grupperna jämförs som helheter &ndash; inga individer
  följs, och elever kan ha bytt program, gjort uppehåll eller tillkommit
  på vägen. Måtten har olika skalor och visas därför i skilda paneler
  &ndash; aldrig i samma diagram.

**Från nian till gymnasiet** &ndash; samma årtal genom tre mätpunkter:
slutbetyget i årskurs 9 år X, genomströmningen för dem som *började*
gymnasiet hösten samma år, och avgångsbetygen tre år senare. Här räknas
hela kommunen, också de fristående gymnasieskolorna.

- [Från nian till gymnasiet](https://moggleif.github.io/politik/nian-till-gymnasiet.html)
  &ndash; meritvärde och behörighet i nian, examen inom 3/4/5 år,
  avgångsbetyg och pendling mellan hem- och skolkommun,
  läsåren 2008/09&ndash;2025/26

Sidan innehåller också svaret på varför de tre mätpunkterna inte kan
behandlas som samma elever: ungefär tre av tio av kommunens
gymnasieelever läser i en annan kommun, och ungefär var femte elev i
kommunens gymnasieskolor kommer utifrån. I grundskolan är motsvarande
rörlighet drygt en procent.

**Feriejobb för ettorna** &ndash; kommunens feriejobb för elever i
årskurs 1 på gymnasiet, så som nämnden för Gymnasium & Arbetsmarknad
redovisat dem i sina handlingar.

- [Feriejobb för ettorna](https://moggleif.github.io/politik/feriejobb.html)
  &ndash; sökande, tillsatta jobb och anmälda platser år för år sedan 2020,
  i ett diagram och en tabell med det handlingarna säger runt omkring
  talen, hur många feriearbetare de förvaltningar som redovisar det tog
  emot, feriearbetarnas svar i kommunens enkät 2020&ndash;2025 och en
  lista över osäkerheter och luckor. Varje tal är
  inläst för hand ur en delårsrapport, årsredovisning, kvalitetsberättelse
  eller ett protokoll, med meningen där det står sparad ordagrant i
  `data/feriejobb/uppgifter.json`.
  [`scripts/bygg_feriejobb.py`](scripts/bygg_feriejobb.py) stannar om ett
  tal inte står i sin mening. Där två handlingar anger olika tal för samma
  år visas båda, och diagrammet ritar spannet mellan dem i stället för en
  punkt; linjen går genom spannets mitt utan att mitten blir ett tal. Källorna länkas till datapoolen
  [kungsbackakommun](https://github.com/moggleif/kungsbackakommun) och till
  kommunens egen PDF där den finns kvar. Samma sida visar de andra
  sommarjobb för unga som nämnden för Vård & Omsorg redovisar &ndash;
  17-åringar, riktade lovjobb och sommarvikarier 2023&ndash;2026, med
  ålder där handlingarna anger den &ndash; ur samma fil och på samma sätt.
  Hur många som kunde söka visas som årskullen ur Kolada: invånare som är
  15 år den 31 december före sommaren (N01832), och för Vård & Omsorgs
  17-åringar 16 år (N01833), hämtade av `hamta_kolada.py --del invanare`.

**Betygen i grundskolan** &ndash; vad niondeklassarna i Kungsbacka fick,
ämne för ämne. Den gymnasiestatistik på skol- och programnivå som används
här redovisar resultaten som samlad betygspoäng; grundskolestatistiken
finns per ämne.

- [Slutbetyg per ämne i årskurs 9](https://moggleif.github.io/politik/amnesbetyg.html)
  &ndash; betygspoäng och andel godkända per ämne, hela kommunen,
  läsåren 2012/13&ndash;2024/25, ur Skolverkets statistik
- [Elevenkäter i Kungsbackas skolor](https://moggleif.github.io/politik/enkater.html)
  &ndash; Skolinspektionens Skolenkät (elever, lärare och vårdnadshavare,
  skola för skola, hösten 2015&ndash;2025) och Göteborgsregionens
  regiongemensamma elevenkät (Kungsbacka som helhet mot GR, 2022&ndash;2026),
  i två färger och punktformer i samma diagram. Linjerna bryts där skalan
  eller frågorna ändrats, där ett värde är dolt eller där mer än två år
  saknas; inget interpoleras. Vårdnadshavarsvar är märkta som mindre
  tillförlitliga. Översikt med filter, en skola över tid, jämförelse av
  flera skolor och nedladdning av den rensade filen
  (`docs/enkater.csv`).
- [Skola för skola i nian](https://moggleif.github.io/politik/grundskolor.html)
  &ndash; meritvärde och andel behöriga till gymnasiet (yrkesprogram och de
  tre högskoleförberedande programgrupperna) för varje grundskola med
  årskurs 9 i Kungsbacka, läsåren 2016/17&ndash;2025/26, ur Skolverkets
  statistik per skolenhet. Året är det år eleverna gick ut nian. Skolor
  med flera enheter (Varlaskolan Nord/Syd/Sydväst) räknas samman,
  elevviktat; värden som bygger på färre än tio elever är luckor, aldrig
  nollor. Skolorna som gått upp i varandra &ndash; Åsa Gårdsskola och
  Åsaskolan (högstadiet flyttades) samt Hedeskolan och Älvsåkersskolan
  till Skårbyskolan &ndash; ritas som egna linjer, med en **streckad
  linje** till efterträdaren. Kopplingarna är belagda i kommunens
  pressmeddelanden, som länkas på sidan. Tre tjocka linjer visar
  Skolverkets eget snitt för Kungsbacka som helhet &ndash; alla, kommunala
  och fristående skolor &ndash; och bygget kontrollerar att skolorna går ihop
  med snittet. Skolverkets `~100` (1&ndash;4 elever saknade
  behörigheten) skrivs &asymp;100&nbsp;% men ritas som 99&nbsp;%. Vilka
  skolenheter som hör till vilken skola står i `scripts/program.py`

**Vad grundskolan kostar** &ndash; hur mycket pengar som går åt per elev,
år för år, i pengar som går att jämföra mellan åren. Beloppen räknas om
till senaste årets prisnivå med SCB:s fastställda KPI-årsmedeltal, och
ställs mot riket.

- [Kostnad per elev i grundskolan](https://moggleif.github.io/politik/kostnad-per-elev.html)
  &ndash; Kungsbacka och riket, i löpande och fasta priser, med den
  indexerade utvecklingen från ett gemensamt basår, förändringen år för
  år och uppdelningen på kostnadsslag, ur Kolada (RKA), 1998&ndash;2025

Två mått redovisas, för att de svarar på olika frågor: kostnaden för de
elever som *bor* i kommunen (inklusive ersättningen till fristående
skolor och andra kommuner) och kostnaden för kommunens *egna* skolor.
Kostnadsslagen &ndash; undervisning, lokaler, måltider, lärverktyg,
elevhälsa, övrigt &ndash; hör till det senare och summerar till det.
Kostnadsstatistiken omfattar bara kommunala skolor; de fristående
skolornas kostnader hålls inne med hänvisning till ekonomisk
statistisksekretess. Riket är Koladas publicerade rikstal, inte ett
medelvärde räknat här. Skolverkets egen kostnadsstatistik hämtas som
kontrollkälla, och ett test stämmer av att de två källorna säger samma
sak om Kungsbacka.

**Resurserna till skolan** &ndash; vad kommunen *valde*, till skillnad från
vad skolan kostade. Kostnaden per elev rör sig när elevantalet ändras, när
avtalen höjer lönerna och när priserna stiger, och inget av det är ett
beslut. Här ställs utgifterna i stället mot referenskostnaden &ndash; vad en
kommun med Kungsbackas demografi och struktur förväntas lägga &ndash; och mot
kommunens övriga verksamhet.

- [Resurser jämfört med referenskostnaden](https://moggleif.github.io/politik/resurser-till-skolan.html)
  &ndash; avvikelsen i procent och i kronor, nettokostnad mot
  referenskostnad, grundskolans andel av kommunens driftkostnad, den
  andelen ställd mot skolålderns andel av befolkningen, och grundskolans
  andel av BNP i riket, ur Kolada och SCB, 1998&ndash;2025

**Ingenting på den sidan prisomräknas**, och det är hela poängen: varje mått
är en jämförelse inom samma år, så inflationen finns i båda leden och tar ut
sig själv. Sidan visar också grundskolans andel av BNP i riket, eftersom
referenskostnaden är en *relativ* måttstock &ndash; den räknas fram ur vad
kommunerna faktiskt lägger, så en minskad avvikelse kan betyda antingen att
kommunen höjt sig eller att riket sänkt sig mot kommunen. Bara en nämnare
utanför kommunsektorn skiljer de två åt. Två förbehåll står utskrivna på sidan &ndash; avvikelsen mäter inte
bara politisk vilja (den fångar också effektivitet och redovisningspraxis),
och kostnadsutjämningen byggdes om 2014 och 2020, vilket flyttar avvikelsen
utan att kommunen gjort något. De åren markeras i diagrammen men räknas
aldrig bort.

**Barn och unga** &ndash; hur många 0&ndash;15-åringar kommunen faktiskt har
haft. Till skillnad från prognossidorna innehåller den inga prognoser alls.

- [0–15 år, förskole- och grundskoleåldern](https://moggleif.github.io/politik/barn-och-unga.html)
  &ndash; enbart faktiskt utfall enligt SCB, 2000&ndash;2025

**Valet 2026** &ndash; hur många som förtidsröstat i Kungsbacka, dag för
dag, jämfört med riksdagsvalet 2022 vid samma antal dagar kvar till
valdagen &ndash; och samma sak för varje annan kommun, varje län och
hela riket. Siffrorna kommer från Valmyndighetens öppna data och hämtades
automatiskt två gånger om dagen under förtidsröstningen; nu är de slutliga
och jobbet körs bara för hand. Sidan visar hur
många som röstat &ndash; inte vad de röstat på.

- [Förtidsröstningen dag för dag](https://moggleif.github.io/politik/fortidsrostning.html)
  &ndash; ackumulerat och per dag, andel av de röstberättigade, en
  prognos för slutsumman (riket och Kungsbacka) och en topplista över
  röstningslokalerna, 26 augusti&ndash;13 september 2026.
  Välj område i sidans väljare eller i adressen:
  [`?omrade=hallands-lan`](https://moggleif.github.io/politik/fortidsrostning.html?omrade=hallands-lan),
  [`?omrade=hela-riket`](https://moggleif.github.io/politik/fortidsrostning.html?omrade=hela-riket)

**Kommunfullmäktiges inspelade möten** &ndash; alla sammanträden som
går att se i efterhand, med länk till varje inspelning. Mötena
2022&ndash;2024 ligger på kommunens YouTube-kanal, mötena från 2024 och
framåt på Screen9, som kommunen länkar till från sin sida om
webbsändningarna.

- [Inspelade möten](https://moggleif.github.io/politik/fullmaktige.html)
  &ndash; längden på varje inspelning, antalet visningar på YouTube (Screen9
  visar inga visningstal), dagordningen för ett valt möte med den tidpunkt
  i inspelningen där varje ärende börjar (`?mote=2026-08-11`), och antalet
  inlägg per parti. Ärenden och inlägg räknas ur kapitelmarkeringarna i
  Screen9-sändningarna, som finns från 2025. Där källorna inte stämmer
  överens &ndash; en länk hos kommunen som leder till fel möte, en video
  som enligt YouTube sändes en annan dag än titeln säger &ndash; skrivs det
  ut på sidan i stället för att rättas. Visningarna är en ögonblicksbild
  från hämtningen. Hur det räknas beskrivs i
  [`scripts/bygg_fullmaktige.py`](scripts/bygg_fullmaktige.py).

**Valresultat per valdistrikt** &ndash; vad väljarna röstade på, till
skillnad från sidan ovan. Kommunfullmäktige, regionfullmäktige och
riksdagen i Kungsbacka i de fem senaste valen, parti för parti och
valdistrikt för valdistrikt, ur Valmyndighetens öppna data.

- [Valresultat per valdistrikt](https://moggleif.github.io/politik/valresultat.html)
  &ndash; valen 2010, 2014, 2018, 2022 och 2026. Välj högst upp vilket av
  de tre valen sidan visar: samma valdistrikt röstar i alla tre samma dag,
  så markeringen står kvar när valet byts och bara rösterna byts ut.
  Kryssa i vilka valdistrikt som helst, fritt kombinerade, och se dem som
  en grupp mot kommunen i övrigt; byt parti, se förändringen mellan två
  val distrikt för distrikt, och ställ alla partier bredvid varandra i
  samma område. Ett eget diagram ställer de **tre valen mot varandra** för
  det valda partiet i samma område. Det gäller de partier som ställer upp
  i alla tre valen &ndash; i Kungsbacka de åtta riksdagspartierna; ett
  lokalt parti har inget att jämföras med, och *övriga partier* rymmer
  olika partier i de tre valen. Röstdelningen syns direkt:
  Sverigedemokraterna fick 19,3&nbsp;% i riksdagsvalet 2026 mot
  16,3&nbsp;% i kommunvalet, Kristdemokraterna 9,8&nbsp;% i regionvalet
  mot 5,7&nbsp;% i kommunvalet. Det diagrammet visar alltid andelar:
  valen har inte samma väljarkår &ndash; i kommun- och regionvalet röstar
  också folkbokförda utan svenskt medborgarskap &ndash; så antalet röster
  säger lika mycket om hur många som fick rösta i vilket val.
  Längst ned får dessutom vart och ett av de markerade distrikten ett
  eget diagram med hela partifältet, alla med samma y-axel så att
  bilderna går att jämföra med ögat. Fem distrikt fanns inte 2010, och
  för de valen ritas i stället siffrorna för det distrikt marken låg i
  &ndash; streckat och med ihålig punkt, som en indikator för området.
  Vyn följer med i adressen:
  [`?val=riksdag&parti=m&distrikt=innerstaden,hede`](https://moggleif.github.io/politik/valresultat.html?val=riksdag&parti=m&distrikt=innerstaden,hede).

  Hela sidan handlar om Kungsbacka: också riksdagsvalet är de röster som
  lades här, inte rikets.

  Partier redovisas för sig om de någon gång nått **över 3&nbsp;%** av de
  giltiga rösterna i kommunen &ndash; tröskeln gäller de tre valen
  *tillsammans*, så ett parti som klarar den i ett val redovisas för sig i
  alla tre. I Kungsbacka är det nio: de åtta riksdagspartierna och
  Kungsbackaborna. Övriga ligger samlade under *övriga partier*, samma
  restpost som Valmyndighetens egna filer använder, så att partiernas
  röster fortfarande summerar till antalet giltiga. Deras siffror ligger
  kvar oavkortat i `data/kommunval/`, `data/regionval/` och
  `data/riksdagsval/`.

  Att tröskeln delas gör två saker. Partilistan blir densamma i de tre
  valen, så ett byte av val inte också byter parti. Och diagrammet över de
  tre valen kan avgöra vilka partier som hör hemma där på rätt grund:
  *ställde partiet upp i alla tre valen?* &ndash; inte *var det stort nog
  i vart och ett?* Kungsbackaborna ställde upp i regionvalet
  2010&ndash;2022 men nådde aldrig tre procent där, och utan den delade
  tröskeln hade sidan sagt att partiet saknades i regionvalet, vilket är
  fel.

  Ett parti utan röster i hela kommunen ett valår får **inget värde** och
  inte noll. Valmyndigheten redovisar bara partier som fick röster, så
  noll röster i kommunen betyder att partiet inte stod på valsedeln
  &ndash; och en kurva som föll till noll hade sett ut som ett
  sammanbrott i stället för ett parti som inte var med.

  Valdistrikten ritas om mellan valen: Kungsbacka hade 41 distrikt 2010
  och 46 i dag. Det gäller lika i de tre valen, så bedömningen ligger för
  sig i `data/valdistrikt/` &ndash; och att den verkligen säger samma sak
  i alla tre kontrolleras vid hämtningen. Valmyndighetens egen bedömning
  av vilka distrikt som går att jämföra &ndash; inte distriktets namn &ndash; avgör vad sidan
  påstår är jämförbart, och en övergång de underkänner ritas med
  streckad linje i stället för att döljas. Den bedömningen är strängare
  än namnen antyder: elva distrikt underkänns mellan 2018 och 2022, sju
  av dem med oförändrat namn.

  Fem av dagens distrikt fanns inte 2010. Marken gjorde det, och låg då i
  ett annat valdistrikt, så för de valen ritar sidan det distriktets
  siffror som en **indikator** för området &ndash; streckad linje, ihålig
  punkt, och aldrig i tabellen eller i förändringstalen. Ursprunget
  kommer från Valmyndigheten där de anger det; för 2018&ndash;2022 står
  deras ursprungskolumner tomma på just de raderna, och då räknas det ut
  ur deras egna valdistriktskartor (`hamta_harkomst.py`). Ytandel är inte
  väljarandel, vilket gör *andelen* pålitlig &ndash; den ärvs från det
  gamla distriktet &ndash; men *antalet* röster grovt.

**Röda linjer i regeringsfrågan** &ndash; vilka riksdagspartier som kan
sitta i samma regering, och vilka som kan **samarbeta**, alltså rösta ja
till och stödja en regering som innehåller det andra partiet (som SD
under 2022&ndash;2026). Vad partierna sagt,
inte vad de gör.

- [Röda linjer i regeringsfrågan](https://moggleif.github.io/politik/rodalinjer.html)
  &ndash; två matriser, en per fråga, med de åtta riksdagspartierna i både
  rader och kolumner. Raden är partiet som svarar, kolumnen partiet frågan
  gäller; matrisen behöver inte vara symmetrisk. Svaret är **ja**, **nej**
  eller **?**. Ett ja eller nej finns bara där en källa säger det för just
  den frågan och just det partiet, och källan länkas i rutan. Allt annat
  är ?, som alltså betyder oklart eller inget besked funnet &ndash; inte
  nej. Inget härleds: att ett parti vill regera med ett annat räknas inte
  som ett ja på samarbetsfrågan. Beskeden skrivs för hand i
  `data/rodalinjer/besked.json` och byggs till matrisen av
  [`scripts/bygg_rodalinjer.py`](scripts/bygg_rodalinjer.py), som stannar
  vid ett besked utan källa eller ett som motsäger ett annat (kontrollerna i
  [`scripts/rodalinjer_kontroll.py`](scripts/rodalinjer_kontroll.py)). Läget är
  den 2 oktober 2026, mitt i regeringsbildningen efter valet.

Hur allting hämtas, räknas och kan reproduceras beskrivs på
[metodsidan](https://moggleif.github.io/politik/metod.html).

## Så är repot uppbyggt

```
data/
  prognoser/prognos_<år>.json   Extraherade prognossiffror ur varje rapport,
                                med källänk och sidhänvisning
  prognoser/varberg/prognos_<år>.json  Detsamma för Varbergs rapporter
  antagning/antagning_<år>.json Meritvärden per utbildning ur GR:s rapport
                                efter varje års slutantagning
  gymnasieelever/gymnasieelever_<år>.json  Antal elever per program och
                                årskurs i kommunens gymnasieskolor, ur
                                Skolverkets rapport 58. Året är läsårets
                                första år
  utbud/utbud_<år>.json         Platser per program och skola ur nämndens
                                utbudsbeslut, ett läsår per fil. Året är
                                antagningsåret, alltså läsårets första år
  slutbetyg/slutbetyg_<år>.json Avgångselevernas slutbetyg per skolenhet och
                                program, ur Skolverkets statistik
  kursbetyg/kursbetyg_<år>.json Andel med minst E per gymnasiegemensam kurs
                                och program: Kungsbackas rader och rikets
                                tal summerade ur kommunerna, ur Skolverkets
                                rapport 89
  amnesbetyg/amnesbetyg_<år>.json Niondeklassarnas slutbetyg per ämne, hela
                                kommunen, ur Skolverkets statistik
  enkater/                      Elevenkäter. raw/ (inte incheckad) har
                                Skolinspektionens Excelfiler och GR:s PDF:er
                                orörda; KALLFILER.csv säger var varje fil
                                hämtats och dess kontrollsumma;
                                skolenheter_kungsbacka_skolverket.json är
                                Skolverkets register; mapping_fragomraden.csv
                                kopplar frågeområden mellan källor och år;
                                clean/enkater.csv är den rensade tidy-filen;
                                INVENTERING.md är inventeringen av källorna
  grundskolor/grundskolor_<år>.json  Årskurs 9 per skolenhet i Kungsbacka:
                                meritvärde och behörighet, med prickningen
                                bevarad, ur Skolverkets statistik
  arskurs9/arskurs9_<år>.json   Meritvärde och behörighet i årskurs 9,
                                kommunnivå, ur Skolverkets statistik
  genomstromning/genomstromning_<år>.json  Andel med gymnasieexamen inom
                                3, 4 och 5 år, efter startläsår
  avgangskommun/avgangskommun_<år>.json    Avgångseleverna på kommunnivå,
                                alltså inklusive de fristående skolorna
  pendling/pendling_<år>.json   Pendling mellan hem- och skolkommun,
                                gymnasiet och grundskolan
  kolada/kostnader_grundskola.json  Grundskolans kostnader per elev för
                                Kungsbacka och riket, ur Koladas API
  kolada/resurser_grundskola.json   Avvikelse från referenskostnaden,
                                referenskostnad och budgetandel
  kolada/invanare_15_16.json    Invånare 15 och 16 år den 31 december,
                                årskullarna på feriejobbssidan
  kostnader/kostnader_<år>.json Skolverkets egna kostnadstal för
                                Kungsbacka, kontrollkälla till Kolada
  scb/kpi.json                  Fastställda KPI-årsmedeltal, för
                                omräkningen till fasta priser
  scb/bnp.json                  BNP i löpande priser och rikets folkmängd,
                                nämnare till den nationella nivån
  scb/folkmangd_kungsbacka.json Faktisk folkmängd, hämtad från SCB:s öppna API
  scb/folkmangd_varberg.json    Detsamma för Varberg (gymnasieåldern 16–18 år)
  fortidsroster/mottagna_<år>.csv  Valmyndighetens filer med mottagna
                                förtidsröster per lokal och dag i hela
                                landet, orörda (2010, 2014, 2018, 2022, 2026)
  fortidsroster/hamtad.json     När varje fil senast ändrades
  fortidsroster/rostberattigade.json  Röstberättigade per kommun, län och
                                rike på kvalifikationsdagen, 2026 och 2022
  fortidsroster/angerroster.json  Ångerröster i riket 2018 och 2022, ur
                                Valmyndighetens erfarenhetsrapport
  fortidsroster/prognos.json    Den prognos som ställdes en gång, den 3
                                september 2026 vid tio dagar kvar, för
                                riket och Kungsbacka. Skrivs en gång och
                                ändras inte (se gor_prognos.py)
  feriejobb/uppgifter.json      Feriejobben år för år: varje tal med sin
                                mening ur nämndens handlingar, noter,
                                enkäten, förvaltningarnas feriearbetare och
                                Vård & Omsorgs övriga sommarjobb
  rodalinjer/besked.json        Partiernas besked om regering och samarbete,
                                ett per rad, med länkade källor
  kandidater/<år>.json          Partiernas kandidatlistor till kommunfullmäktige
                                i Kungsbacka (2022, 2026): listplats, namn och
                                uppgiftsrad, ur Valmyndighetens valpresentation
  personer/<parti>.json         En post per person i partiet: kandidaturer
                                (listplats) och uppdrag per mandatperiod, med
                                Troman som bekräftelse. Byggs av bygg_personer.py
  uppdrag/kf_val_<datum>.json   Valbesluten i fullmäktiges decemberprotokoll,
                                en rad per person och roll
  valdes_till/<val>.json        Vad personerna på valsedeln valdes till (KS, KSAU,
                                nämndernas ordförande och vice), per val
  styre.json                    Vilka partier som styrde per mandatperiod (bara för
                                sorteringen på efter-valet.html); källa per period
  regionfullmaktige/            Regionfullmäktige i Region Halland, 2022 och 2026:
                                kandidater_<år> (alla valsedlar), ledamoter_<år> (med
                                byten), ersattare_<år> (per ersättargrupp) ur
                                Valmyndigheten, och uppdrag_<val> ur regionens valbeslut
  valda/ersattare_<val>.json    Ersättarna i fullmäktige med listplats, 2022 och 2026
                                (Valmyndighetens nuvarande; inga ersättarfiler för äldre val)
  matchning/forslag.json        Namnförslag med säkerhetsgrad för platser där
                                Valmyndigheten gallrat namnet
  uppdrag/narvaro.json          Närvarolistor ur första protokollet med text
                                per organ och period (ersättningskälla)
  uppdrag/troman_<datum>.json   Förtroendevaldas uppdrag i KS, utskott och
                                nämnder, ur kommunens register Troman: en
                                ögonblicksbild per hämtning
  kommunval/<år>.json           Kommunvalets resultat per valdistrikt i
  regionval/<år>.json           Kungsbacka, parti för parti (2010, 2014,
  riksdagsval/<år>.json         2018, 2022, 2026) – ett val per mapp. Bara
                                Kungsbackas rader ur Valmyndighetens
                                riksfiler, som tillsammans är över 100 MB
  valdistrikt/jamforbarhet.json Valmyndighetens bedömning av vilka
                                valdistrikt som går att jämföra mellan två
                                val, per övergång, och vilket distrikt
                                varje distrikt kommer ur. Gäller
                                distrikten och därmed alla tre valen
  valdistrikt/harkomst.json     Var 2022 års nya valdistrikt kom ifrån,
                                uträknat ur Valmyndighetens valdistrikts-
                                kartor – för de rader där deras egen
                                mappning är tom (se hamta_harkomst.py)
  KALLOR.md                     Dokumentation av var varje rapport hittades
scripts/
  hamta_scb.py                  Hämtar faktiskt utfall från SCB (PxWeb-API):
                                total folkmängd, åldersgrupper och
                                folkmängden per enskild ålder 0–19 år
                                (--kommun kungsbacka|varberg)
  extrahera_prognos.py          Läser folkmängdstabellen ur en fristående
                                prognosrapport
  extrahera_budget.py           Läser prognostabellen ur en kommunbudget
  extrahera_antagning.py        Läser meritvärdena för Kungsbackas
                                gymnasieskolor ur GR:s antagningsrapport
                                (tolkningen i antagning_rader.py och
                                antagning_sammanfoga.py)
  extrahera_utbud.py            Läser platserna per program ur nämndens
                                utbudsbeslut; klarar handlingens tre former
                                (tolkningen i utbud_celler.py,
                                utbud_tabell.py, utbud_bilaga.py och
                                utbud_lista.py)
  pdftabell.py                  Rutnätsläsningen ur PDF-tabeller, delad
                                mellan de två extraheringsskripten
  hamta_kolada.py               Hämtar grundskolans nyckeltal ur Koladas
                                API, i två delar (--del kostnader|resurser);
                                nyckeltalen i kolada_nyckeltal.py
  hamta_kostnader.py            Hämtar Skolverkets kostnadsstatistik för
                                Kungsbacka (rapport 32), som kontrollkälla
  hamta_kpi.py                  Hämtar SCB:s fastställda KPI-årsmedeltal
  hamta_bnp.py                  Hämtar BNP och rikets folkmängd från SCB
  hamta_slutbetyg.py            Hämtar avgångselevernas slutbetyg ur
                                Skolverkets exporttjänst, ett läsår per fil
  hamta_kursbetyg.py            Hämtar kursbetygen per program för Kungsbacka
                                och alla kommuner ur samma exporttjänst
                                (rikets summa i kursbetyg_riket.py)
  hamta_amnesbetyg.py           Hämtar niondeklassarnas betyg per ämne ur
                                samma exporttjänst, ett läsår per fil
  hamta_grundskolor.py          Hämtar årskurs 9 per skolenhet (rapport 139
                                och 5) och kommunsnitten (138 och 53) ur samma
                                exporttjänst (stegen i grundskolor_rubriker.py,
                                grundskolor_enheter.py och
                                grundskolor_kommunen.py)
  hamta_enkater.py              Hämtar Skolenkäten (Excel), GR:s elevenkät
                                (PDF) och skolenhetsregistret; skriver aldrig
                                över en råfil
  extrahera_enkater.py          Läser råfilerna till data/enkater/clean/
                                enkater.csv; stannar om ett frågeområde
                                saknas i mappningen (läsarna i
                                enkat_skolenkaten.py med enkat_layout.py
                                och enkat_gr.py, det delade i
                                enkat_gemensam.py)
  bygg_enkater.py              Bygger docs/data-enkater.json och
                                docs/enkater.csv: skolor, serier och brott
                                (stegen i enkater_insamling.py,
                                enkater_serier.py, enkater_kontroll.py och
                                enkater_utdata.py, grupperna i
                                enkater_grupper.py)
  hamta_gymnasieelever.py       Hämtar antalet gymnasieelever per program
                                och årskurs (rapport 58) ur samma
                                exporttjänst, ett läsår per fil. Kolumnen
                                "Antal elever skolår 1" är den som svarar
                                mot platserna. Kontrollerar för varje rad
                                att skolår 1+2+3 går ihop med totalen
  hamta_kullkedjan.py           Hämtar de fyra rapporter som sidan om nian
                                och gymnasiet bygger på (109, 91, 89, 61/60)
                                (kolumnerna i kullkedjan_kolumner.py, raderna
                                i kullkedjan_rader.py)
  hamta_fortidsroster.py        Hämtar Valmyndighetens mottagna förtidsröster
                                för hela landet och sparar filen orörd
  hamta_rostberattigade.py      Hämtar antalet röstberättigade per kommun,
                                län och rike ur Valmyndighetens Excel-filer
  bygg_data.py                 Bygger docs/data.json och docs/data-16-19.json,
                                inklusive kohortframskrivningen för 16–19 år
                                – och för Varberg docs/data-varberg.json och
                                docs/data-varberg-16-18.json (måtten i
                                prognosmatt.py, framskrivningen i
                                kohortframskrivning.py)
  bygg_meritvarden.py          Bygger docs/data-meritvarden.json, med en
                                serie per program i stället för per skola
                                (stegen i meritvarden_ar.py och
                                meritvarden_program.py)
  bygg_platser.py              Bygger docs/data-platser.json: platser per
                                program och läsår, summerade över skolorna,
                                och antalet elever i årskurs 1 på samma
                                program ur data/gymnasieelever/ (stegen i
                                platser_namn.py, platser_elevtal.py,
                                platser_serier.py och platser_utdata.py)
  bygg_slutbetyg.py            Bygger docs/data-slutbetyg.json, på samma sätt
                                (stegen i slutbetyg_skolor.py,
                                slutbetyg_rader.py, slutbetyg_serie.py,
                                slutbetyg_utbildningar.py och
                                slutbetyg_utdata.py)
  bygg_kull.py                 Bygger docs/data-kull.json: antagningen år X
                                parad med avgångseleverna år X+3, per program
                                (stegen i kull_par.py och kull_kohorter.py)
  bygg_kursbetyg.py            Bygger docs/data-kursbetyg.json, en serie per
                                program för kommunens skolor och riket, med
                                nians ämnesbetyg för samma årskull (serierna
                                i kursbetyg_serier.py)
  bygg_amnesbetyg.py           Bygger docs/data-amnesbetyg.json, en serie per
                                ämne i årskurs 9 (serierna i
                                amnesbetyg_serier.py)
  bygg_grundskolor.py          Bygger docs/data-grundskolor.json: skolenheterna
                                förda ihop till skolor (program.GRUNDSKOLOR),
                                en serie per skola (stegen i
                                grundskolor_skolor.py, grundskolor_matt.py och
                                grundskolor_snitt.py)
  bygg_befolkning.py           Bygger docs/data-befolkning.json och
                                docs/data-varberg-befolkning.json: folkmängden
                                efter ålder, enbart faktiskt utfall
  bygg_kostnader.py            Bygger docs/data-kostnader.json: kostnaden
                                per elev i löpande och fasta priser, med
                                förändringen år för år och mot riket
                                (omräkningen i kostnader_omrade.py)
  bygg_resurser.py             Bygger docs/data-resurser.json: avvikelsen
                                från referenskostnaden, budgetandelen och
                                skolålderns andel av befolkningen. Gör
                                ingen prisomräkning – varje mått jämför
                                inom samma år (stegen i resurser_serier.py och
                                resurser_jamforelser.py)
  bygg_nian_gymnasiet.py       Bygger docs/data-nian-gymnasiet.json: nian
                                år X mot gymnasiet år X…X+3, plus pendlingen
                                (stegen i nian_serier.py, nian_program.py och
                                nian_pendling.py, raderna i nian_rader.py)
  bygg_fortidsroster.py        Bygger docs/data-fortidsroster/<kod>.json, en
                                fil per kommun, län och rike: förtidsröstningen
                                på dagar kvar till valdagen, 2026 mot 2022,
                                samt index.json med områdeslistan. Lägger in
                                den ställda prognosen oförändrad hos de två
                                områden den gäller (stegen i
                                fortidsroster_omraden.py och
                                fortidsroster_val.py)
  hamta_valresultat.py          Hämtar kommun-, region- och riksdagsvalets
                                resultat per valdistrikt i Kungsbacka ur
                                femton filer i fem format (skv, xlsx i två
                                layouter och zippad JSON) till data/
                                kommunval/, regionval/ och riksdagsval/.
                                Kontrollerar varje år mot källans egna
                                summor och avbryter hellre än att spara
                                siffror som inte går ihop (källorna i
                                valhamtning_kallor.py, en läsare per format
                                i valhamtning_bred/_lang/_2026.py,
                                granskningen i valhamtning_form.py och
                                jämförbarheten i
                                valhamtning_jamforbarhet.py; valen och åren
                                i valen.py)
  hamta_harkomst.py             Räknar ut var 2022 års nya valdistrikt kom
                                ifrån, ur Valmyndighetens valdistriktskartor
                                för 2018 och 2022 (båda i SWEREF99 TM): det
                                nya distriktet rastreras i punkter, och
                                andelen punkter är andelen yta. Kontrollerar
                                metoden mot Valmyndighetens egen bedömning –
                                jämförbara distrikt ska hamna på sig själva –
                                och avbryter annars (stegen i
                                harkomst_shapefil.py, harkomst_geometri.py och
                                harkomst_rakning.py)
  hamta_valsedlar.py            Hämtar kandidatlistorna (2022, 2026) till
                                data/kandidater/; 2010–2018 finns inte i källan
  bygg_personer.py             Bygger data/personer/<parti>.json ur
                                kandidatlistor och valbeslut; namn jämförs inom
                                partiet, tvetydiga namn och luckor redovisas
                                (en funktion per källa i personer_kallor.py,
                                grunden i personer_grund.py, besluten över
                                partierna i personer_kopplingar.py)
  bygg_matchning.py             Föreslår namn på platserna 2010-2018 (namnen är
                                gallrade) via länkar mellan valen, kontrollerade
                                mot protokollen, till data/matchning/forslag.json
                                (stegen i matchning_grund.py, matchning_las.py,
                                matchning_lankar.py, matchning_valda.py och
                                matchning_logg.py)
  hamta_kf_logg.py              Hämtar fullmäktiges närvarologg (61 ledamöter),
                                första loggen i arkivet för varje mandatperiod
  bygg_valdes_till.py           Kopplar valsedelsplats → KS/KSAU/nämnders ordförande
                                och vice ordförande, till data/valdes_till/<val>.json
                                (beslut och närvarolistor i valdes_till_kallor.py)
  hamta_kf_ersattare.py         Hämtar ersättarna i fullmäktige 2022 och 2026 med
                                listplats, till data/valda/ersattare_<val>.json
  hamta_rf_valsedlar.py         Hämtar valsedlarna till regionfullmäktige (RF_13)
  hamta_rf_valda.py             Hämtar regionfullmäktiges ledamöter och ersättare
  extrahera_rf_uppdrag.py       Läser RS, AU och presidier ur regionens valbeslut (PDF);
                                tolkningen av texten i valforteckning.py
  bygg_efter_regionvalet.py    Bygger docs/data-efter-regionvalet.json; kopplar namn
                                till platser med rf_matchning.py och rf_uppdrag.py
  bygg_efter_valet.py          Bygger docs/data-efter-valet.json: partiernas listor i
                                nummerordning med vad varje plats blev
  hamta_narvaro.py              Hämtar närvarolistan ur första protokollet med
                                text per organ och period till
                                data/uppdrag/narvaro.json (ersättningskälla för
                                perioder utan valbeslut)
  hamta_kf_val.py               Läser valbesluten (KS, nämnder, ordförande,
                                vice ordförande) ur fullmäktiges decemberprotokoll
                                2014 och 2022 till data/uppdrag/kf_val_*.json
  hamta_uppdrag.py              Hämtar uppdrag och personer ur Troman till
                                data/uppdrag/ och kontrollerar radantalet mot
                                sidans eget (HTML-tolken i uppdrag_sida.py)
  bygg_valresultat.py          Bygger docs/data-kommunval.json och de två
                                andra valens filer: rösterna per distrikt,
                                parti och val, med jämförbarheten mellan
                                valen och en indikator bakåt för de val ett
                                distrikt inte fanns
                                (stegen i valresultat_troskel.py,
                                valresultat_distrikt.py,
                                valresultat_harkomst.py och
                                valresultat_utdata.py)
  filer.py                      Läsning och skrivning av JSON-filerna,
                                gemensam för byggskripten
  hamtning.py                   Den gemensamma hämtningen: en User-Agent,
                                en tidsgräns, en största svarslängd och
                                omförsök med växande paus vid 429, 5xx och
                                bruten koppling
  skolverket.py                 Gemensamt för skripten som läser Skolverkets
                                exporttjänst: adresserna, prickningen,
                                kolumner på rubrik och åren att hämta
  val.py                        Gemensamt för de skript som läser
                                Valmyndighetens filer: valdistriktskoden och
                                partinormaliseringen
  xlsx_lasare.py                Läser ett blad ur en xlsx-fil med enbart
                                standardbiblioteket
  testserver.js                 Serverar docs/ till alla sidkontroller:
                                med fryst fixturdata till facit och
                                interaktion, med de riktiga datafilerna
                                till rök-testet och tillgängligheten, och
                                Giffås meny ur tests/fixtures/giffa/
  smoke_webbplats.js            Rök-testet: vilka sidor som granskas och
                                körningen. Kontrollerna bor i smoke_sida.js
                                (varje sida, regimmarkeringarna), och för
                                valresultat.html i smoke_valresultat.js,
                                smoke_harkomst.js, smoke_valbyte.js och
                                smoke_treval.js; smoke_stod.js har det de
                                delar. Varje kontroll läser ut sidans läge
                                och bedömer det i en ren funktion
                                (tests/test_smoke.js)
  bygg_sidmall.py               Skriver in samma meny och samma sidfot på
                                alla sidor i docs/. Menyn finns bara här;
                                --kontrollera faller om någon sida hamnat
                                i otakt (körs i CI)
  bygg_sokindex.py              Skriver docs/sok.json, sidorna som knappen
                                Sök i sajtraden söker i; --kontrollera
                                faller om filen hamnat i otakt (körs i CI)
  bygg_llms.py                  Skriver docs/llms.txt, ingången för en
                                AI-chatt: varje sida med sina datafiler;
                                --kontrollera som ovan (körs i CI)
  gor_prognos.py                Engångsskript: ställde prognosen för valet
                                2026 och frös den till
                                data/fortidsroster/prognos.json. Körs inte
                                av hämtjobbet och vägrar skriva över filen
tests/
  test_*.py                     Kontrollräknar beräkningarna, en fil per
                                område, och stämmer av att docs/data*.json
                                går att reproducera ur data/
                                (test_genererade_filer.py). Körs med
                                python3 -m unittest discover tests; en fil
                                för sig med -p, t.ex. -p test_kull.py
  stod.py                       Det testfilerna delar: scripts/ på
                                sökvägen, ladda() och påhittade rader som
                                flera filer bygger av
  pdfsida.py                    En PDF-sida som text för testerna av
                                extrahera_*.py och pdftabell.py; sparar
                                också en sida ur en rapport till
                                fixtures/pdf/
  matchningsstod.py             Påhittade kandidater och en tillfällig
                                data/-katalog för testerna av
                                bygg_matchning.py
  test_gemensam.js              Enhetstestar de rena funktionerna i
                                docs/gemensam-*.js – talformat, escapning,
                                adressnycklar, årsskalor och seriestilar
                                (node --test tests/*.js)
  test_gemensam_beteende.js     Enhetstestar regimmarkeringens plats,
                                tonade linjer, väljaren mot adressraden
                                och uppstarten med attrapper
  test_gemensam_filer.js        Prövar att varje sida laddar de
                                gemensam-*.js som dess skript läser ur K,
                                i rätt ordning
  test_gemensam_datum.js        Enhetstestar K.datumSv: varje månad, med
                                och utan år, förkortad, med veckodag och
                                utan datum
  test_slutbetyg.js             Enhetstestar slutbetygssidans urval: filter,
                                luckor, ordning och programgrupperna
  test_valresultat_kortsagt.js  Enhetstestar varje punkt i valresultatsidans
                                "Kort sagt" mot en påhittad datafil
  test_valresultat.js           Enhetstestar valresultatsidans uppslagning och
                                adressrad (docs/valresultat-uppslag.js och
                                docs/valresultat-adress.js) mot en påhittad
                                datafil
  test_fortidsrostning.js       Enhetstestar förtidsröstningens läge och
                                texter (docs/fortidsrostning-lage.js) i
                                varje läge: före, under och efter perioden
  fixtures/data/                Fryst kopia av docs/data*.json plus tre
                                områden ur docs/data-fortidsroster/.
                                Facit-kontrollen serveras härifrån, aldrig
                                ur docs/
  fixtures/pdf/                 Sidor ur rapporterna i docs/rapporter/
                                som text, ord och linjer – vad
                                extraheringen läser, utan PDF:en
  facit/*.json                  Facit över varje sidläges renderade utfall,
                                ett per sida och frågesträng
docs/                           Själva hemsidan (serveras av GitHub Pages)
  index.html                    Startsida: en översikt med ett kort per ämne,
                                som fylls med beräknade sammanfattningar av
                                index.js. Navigeringen ligger i sidhuvudet,
                                som på alla andra sidor
  befolkningsprognos.html       Befolkningsprognoser, hela befolkningen
  gymnasiealdern.html           Befolkningsprognoser, åldersgruppen 16–19 år
  barn-och-unga.html            Barn och unga 0–15 år, enbart faktiskt utfall
  varberg-befolkningsprognos.html, varberg-gymnasiealdern.html,
  varberg-barn-och-unga.html    Samma tre sidor för Varberg (16–18 år)
  amnesbetyg.html               Slutbetyg per ämne i årskurs 9
  grundskolor.html              Årskurs 9 skola för skola: meritvärde och
                                behörighet
  enkater.html                  Elevenkäter: översikt, en skola över tid och
                                jämförelse av skolor
  kostnad-per-elev.html         Kostnaden per elev i grundskolan, fasta priser
  resurser-till-skolan.html     Resurserna mot referenskostnaden
  nian-till-gymnasiet.html      Från nian till gymnasiet, tre mätpunkter
  feriejobb.html                Feriejobb för gymnasieettorna år för år
  platser.html                  Platser per gymnasieprogram och läsår, och
                                antalet som började på dem
  meritvarden.html              Meritvärden vid antagningen till gymnasiet
  slutbetyg.html                Slutbetyg från gymnasiet, program för program
  kursbetyg.html                Kursbetygen per program och kurs, mot riket
                                (?kurs=, ?year=)
  antagning-till-examen.html    Antagningen mot examen tre år senare
  fortidsrostning.html          Förtidsröstningen inför valet 2026, mot 2022,
                                för valfri kommun, län eller riket (?omrade=)
  valresultat.html              Kommun-, region- och riksdagsvalets resultat
                                per valdistrikt i Kungsbacka 2010–2026
                                (?val=, ?parti=, ?distrikt=)
  fullmaktige.html              Kommunfullmäktiges inspelade möten, med länk
                                till varje inspelning (?mote=)
  efter-valet.html              Varje partis lista 2010–2026 i nummerordning: vilka
                                platser som blev fullmäktigeledamot, KS, KSAU och
                                ordförande/vice i nämnd, med ersättare där de finns och kandidatens ort
                                under namnet (2014–2026) (?val=, ?parti=; val=alla visar ett parti över alla val).
                                Med ett parti valt: platskarta och lista över var på listan
                                uppdragen hamnade, val för val. Källor och
                                luckor (2018/2010 delvis, KSAU 2027–2030 ej valt än) längst ner
  efter-regionvalet.html        Samma sak för regionfullmäktige i Region Halland, 2022
                                och 2026: valsedlarna i nummerordning, ledamöter (med
                                personval och byten), ersättare per ersättargrupp, RS,
                                AU och ordförande/vice i utskott och nämnder
                                (?val=, ?parti=, ?lista= för partier med flera valsedlar)
  efter-regionvalet-tabell.js   Tabellen för ett parti på efter-regionvalet.html
  efter-valet-vy.js             Visningen som efter-valet.js och efter-regionvalet.js
                                delar: cellernas tecken, platskartan, listan i text
  efter-valet-celler.js         Efter valets egna delar på window.EVSIDA: platsens
  efter-valet-text.js           slag och text, tabellens celler och rader; status,
                                teckenförklaring och sidans källtext
  kommunval.html                Sidans gamla adress; skickar vidare till
                                valresultat.html med frågesträngen i behåll
  metod.html                    Metodsidan: källor, transformationer, viktning
  style.css                     Delas av alla sidor
  gemensam-farger.js            Delade byggstenar, en fil per ansvar, som
  gemensam-tal.js               alla lägger till på window.KIS och laddas
  gemensam-diagram.js           i den här ordningen: färger och tema; tal,
  gemensam-axlar.js             datum, esc och sakerUrl; Chart.js-standarder,
  gemensam-tabell.js            diagramregister, regimmarkering och tonade
  gemensam-adress.js            linjer; stomme, axlar och staplar;
  gemensam-sida.js              sorterbara tabeller med CSV-nedladdning;
                                reglage och delbara URL:er (?year=, …);
                                uppstarten, "Kort sagt"-rutan, källistan
                                och metadataraden. En sida laddar bara de
                                filer den behöver
  prognos.js                    Startar prognossidorna; varje sida anger
                                datafil och ordval via data-attribut på <body>.
                                Sektionerna ligger i prognos-grund, -malar,
                                -avstand, -skevhet, -spagetti, -utfall,
                                -kallor och -kortsagt.js, som läses in i den
                                ordningen och delar läget genom
                                window.PROGNOSSIDA
  kohort.js                     Kohortframskrivningens sektioner; läses bara
                                av 16–19-sidan. Sektionerna ligger i
                                kohort-grund, -framskrivning, -slutsats,
                                -alla och -fel.js, som läses in i den
                                ordningen och delar hjälparna genom
                                window.KOHORTSIDA; kohort.js registrerar dem
  merit.js                      Startar meritvärdessidan; avsnitten ligger i
                                merit-grund, -utvecklingstext, -utveckling,
                                -rangordning, -forandring, -konkurrens, -typ
                                och -kortsagt.js, som läses in i den ordningen
                                och delar läget genom window.MERITSIDA
  slutbetyg.js                  Startar slutbetygssidan; avsnitten ligger i
                                slutbetyg-grund, -utvecklingstext,
                                -utveckling, -rangordning, -forandring,
                                -examen, -typ och -kortsagt.js, som läses in
                                i den ordningen och delar läget genom
                                window.SLUTBETYGSIDA
  kursbetyg.js                  Startar kursbetygssidan; avsnitten ligger i
                                kursbetyg-grund, -trend, -matris, -program,
                                -nian och -kortsagt.js, som läses in i den
                                ordningen och delar läget genom
                                window.KURSSIDA
  platser.js                    Startar platssidan; avsnitten ligger i
                                platser-grund, -byggstenar, -program,
                                -borjade, -total, -skillnad och -kortsagt.js,
                                som läses in i den ordningen och delar läget
                                genom window.PLATSSIDA
  enkater.js                    Startar elevenkätssidan; delarna ligger i
                                enkater-grund, -oversikt, -diagram, -skola,
                                -jamfor och -kortsagt.js, som läses in i den
                                ordningen och delar läget genom
                                window.ENKATSIDA
  kull.js                       Driver antagning-till-examen-sidan
  amnen.js                      Startar ämnesbetygssidan; avsnitten ligger
                                i amnen-grund, -rang, -amne, -alla,
                                -overtid, -kon och -kortsagt.js, som läses in
                                i den ordningen och delar läget genom
                                window.AMNESSIDA
  grundskolor.js                Startar skolsidan; måttet och urvalet ligger
                                i adressen (?matt=, ?visa=). Delarna ligger i
                                grundskolor-grund, -serier, -skolval, -trend,
                                -senaste och -kortsagt.js, som läses in i den
                                ordningen och delar läget genom
                                window.SKOLSIDA
  kostnader.js                  Startar kostnadssidan; måttet ligger i
                                adressen (?matt=). Avsnitten ligger i
                                kostnader-grund, -fast, -riket, -forandring,
                                -slag, -matt och -kortsagt.js, som läses in
                                i den ordningen och delar läget genom
                                window.KOSTNADSSIDA
  resurser.js                   Startar resurssidan; avsnitten ligger i
                                resurser-grund, -avvikelse, -referens,
                                -andel, -demografi, -bnp och -kortsagt.js,
                                som läses in i den ordningen och delar läget
                                genom window.RESURSSIDA
  nian.js                       Startar sidan om nian och gymnasiet;
                                avsnitten ligger i nian-grund, -nian,
                                -gymnasiet, -kedjan, -pendling, -program och
                                -kortsagt.js, som läses in i den ordningen och
                                delar läget genom window.NIANSIDA
  befolkning.js                 Driver sidan om barn och unga 0–15 år
  fortidsrostning.js            Startar förtidsröstningssidan: väljaren och
                                visningen av ett område. Ritningen ligger i
                                fortidsrostning-grund, -prognos (den ställda
                                prognosen, som den läser färdig ur
                                datafilen), -kurvor och -kallor.js, som delar
                                hjälparna genom window.FORTIDSSIDA
  fortidsrostning-lage.js       Förtidsröstningens läge mot dagens datum och
                                nyckeltalen. Rör inte sidan
  fortidsrostning-texter.js     "Kort sagt", noten om ångerröster och
                                varningen för gammalt data. Rör inte sidan
  valresultat.js                Startar sidan om valresultat per valdistrikt;
                                vilket av de tre valen som visas ligger i
                                adressen (?val=) och byter datafil utan att
                                sidan laddas om
  valresultat-uppslag.js        Valresultatsidans uppslagning i datafilerna:
                                områden, härkomst, andelar. Rör inte sidan
  valresultat-adress.js         Valresultatsidans urval i adressraden
                                (?distrikt=, ?partier=), åt båda hållen
  valresultat-grund.js          Valresultatsidan, en fil per avsnitt som
  valresultat-omrade.js         läses in i den här ordningen och delar
  valresultat-diagram.js        läget och hjälparna genom window.VALSIDA:
  valresultat-andel.js          konstanter och läge; området; det
  valresultat-forandring.js     diagrammen delar; andelen, de tre valen och
  valresultat-distrikt.js       partierna; förändringen och tabellen;
  valresultat-kortsagt.js       distrikten; "Kort sagt"; reglagen; källor
  valresultat-reglage.js        och metadata; bytet av val. Starten står i
  valresultat-kallor.js         valresultat.js
  valresultat-valbyte.js
  flyttad.js                    Skickar den gamla adressen kommunval.html
                                vidare; GitHub Pages kan inte svara med en
                                omdirigering
  index.js                      Hämtar startsidans filer och skriver
                                korten; korten räknas fram i index-grund,
                                -befolkning, -skola, -pengar och -val.js
  data.json, data-16-19.json    Data till prognossidorna (genereras)
  data-meritvarden.json         Data till meritvärdessidan (genereras)
  data-slutbetyg.json           Data till slutbetygssidan (genereras)
  data-kull.json                Data till antagning-till-examen (genereras)
  data-kursbetyg.json           Data till kursbetygssidan (genereras)
  data-amnesbetyg.json          Data till ämnesbetygssidan (genereras)
  data-grundskolor.json         Data till skolsidan (genereras)
  data-nian-gymnasiet.json      Data till sidan om nian och gymnasiet (genereras)
  data-befolkning.json          Data till sidan om barn och unga (genereras)
  data-kostnader.json           Data till kostnadssidan (genereras)
  data-resurser.json            Data till resurssidan (genereras)
  data-fortidsroster/<kod>.json Data till förtidsröstningssidan, en fil per
                                område, plus index.json (genereras)
  data-kommunval.json           Data till sidan om valresultat per
  data-regionval.json           valdistrikt, en fil per val (genereras)
  data-efter-regionvalet.json   Data till sidan Efter regionvalet (genereras)
  data-riksdagsval.json
  rapporter/*.pdf               Lokala kopior av käll­rapporterna
  rapporter/slutbetyg-*.csv     Skolverkets exportfiler, en per läsår
  chart.umd.js                  Chart.js v4.5.1 (vendrad UMD-build från
                                npm-paketet chart.js, ingen CDN)
eslint.config.js                Granskningsreglerna för JavaScript. Sidorna
                                granskas som ES5, kontrollskripten som Node
ruff.toml                       Granskningsreglerna för Python: felklasserna
                                F och E9, inte hela regelkatalogen
```

## Uppdatera datat

Befolkningsprognoserna:

```bash
python3 scripts/hamta_scb.py    # hämtar senaste utfallet från SCB (Kungsbacka)
python3 scripts/hamta_scb.py --kommun varberg   # detsamma för Varberg
python3 scripts/bygg_data.py   # bygger om docs/data*.json för båda kommunerna
```

`hamta_scb.py` hämtar också folkmängden per enskild ålder 0&ndash;19 år, som
kohortframskrivningen bygger på, och varnar om de enskilda åldrarna inte
summerar till åldersgrupperna &ndash; då har de två frågorna hämtat olika
saker. `bygg_data.py` prövar dessutom framskrivningen bakåt mot facit och
ställer den mot kommunens egen modell vid samma horisont, årgång för
årgång.

Nya prognosrapporter läggs till genom att spara PDF:en i `docs/rapporter/`,
skapa en `data/prognoser/prognos_<år>.json` (Varberg:
`data/prognoser/varberg/prognos_<år>.json`) med siffrorna och källänken, och
köra `bygg_data.py` igen. En rapportfil som bara har vissa år får bara de
åren; sidan ritar den då streckad med en punkt per redovisat år.

Meritvärdena (kräver `pip install -r requirements.txt` &ndash; pdfplumber
för antagnings-PDF:erna; pypdf används av `extrahera_prognos.py` och
`extrahera_budget.py`):

```bash
# spara årets rapport som docs/rapporter/antagning-slutantagning-<år>.pdf
python3 scripts/extrahera_antagning.py docs/rapporter/antagning-slutantagning-2026.pdf \
  > data/antagning/antagning_2026.json     # fyll i kallaUrl och arkivUrl för hand
python3 scripts/bygg_meritvarden.py       # bygger om docs/data-meritvarden.json
```

GR publicerar en ny rapport efter varje slutantagning i juni. Skriptet varnar
om samma utbildning läses olika i rapportens två sorteringar, och
`bygg_meritvarden.py` varnar om ett programnamn inte känns igen &ndash; båda
är tecken på att layouten ändrats och att inläsningen behöver ses över.

Efter regionvalet (regionfullmäktige i Region Halland; uppdragen kräver
pdfplumber). När regionfullmäktiges och regionstyrelsens valbeslut för
2027–2030 finns läggs de till i `BESLUT` i `extrahera_rf_uppdrag.py`; källor
och luckor står i [data/KALLOR.md](data/KALLOR.md):

```bash
python3 scripts/hamta_rf_valsedlar.py       # valsedlarna ur Valmyndighetens valpresentation
python3 scripts/hamta_rf_valda.py           # ledamöter, byten och ersättare
python3 scripts/extrahera_rf_uppdrag.py     # RS, AU och presidier ur valbesluten
python3 scripts/bygg_efter_regionvalet.py  # bygger om docs/data-efter-regionvalet.json
cp docs/data-efter-regionvalet.json tests/fixtures/data/
```

Slutbetygen:

```bash
python3 scripts/hamta_slutbetyg.py    # hämtar alla läsår från Skolverket
python3 scripts/bygg_slutbetyg.py    # bygger om docs/data-slutbetyg.json
```

Kursbetygen i gymnasiet (läser också docs/data-amnesbetyg.json, så bygg
den först när båda ändras):

```bash
python3 scripts/hamta_kursbetyg.py   # hämtar alla läsår från Skolverket
python3 scripts/bygg_kursbetyg.py   # bygger om docs/data-kursbetyg.json
cp docs/data-kursbetyg.json tests/fixtures/data/
```

Samma rapport 89 som kedjan från nian till gymnasiet läser, men med
kurskolumnerna och för alla kommuner, eftersom riket saknas som egen rad.

Betygen per ämne i årskurs 9:

```bash
python3 scripts/hamta_amnesbetyg.py   # hämtar alla läsår från Skolverket
python3 scripts/bygg_amnesbetyg.py   # bygger om docs/data-amnesbetyg.json
```

Elevenkäter (Skolenkäten och den regiongemensamma enkäten):

```bash
python3 scripts/hamta_enkater.py       # hämtar nya råfiler, skriver aldrig över
python3 scripts/extrahera_enkater.py   # data/enkater/clean/enkater.csv
python3 scripts/bygg_enkater.py       # docs/data-enkater.json, docs/enkater.csv
cp docs/data-enkater.json tests/fixtures/data/   # facit serveras ur fixturerna
```

**Lägga till ett nytt års data.** Skolenkäten publiceras i april–juni
(en sida per år hos Skolinspektionen) och GR:s rapporter i maj.

1. Lägg till året i `SI_AR` (Skolenkäten) eller `GR_SIDOR` (GR, med
   sidans adress) i `scripts/hamta_enkater.py` och kör skriptet.
   Skolenkäten: Skolinspektionens sidor har ofta nya filnamn, men
   skriptet läser länkarna ur sidan. Det stannar om en sida saknar filer.
2. För GR: lägg in årets skala i `SKALOR` i `enkat_gr.py`
   (rapporten säger den under "Om undersökningen").
3. Kör `extrahera_enkater.py`. Finns ett frågeområde som inte är mappat
   lägger skriptet till det i `data/enkater/mapping_fragomraden.csv` med
   `?` och stannar. Fyll i den harmoniserade kolumnen (lämna den tom om
   området saknar rimlig motsvarighet, hellre än att gissa) och ev. `serie`,
   och kör igen. Har skolor tillkommit eller bytt kod stannar skriptet med
   "saknas i program.ENKATSKOLOR": lägg till koden där. Rader med
   Kungsbacka som lägeskommun men okänd kod hamnar i
   `data/enkater/clean/omatchade.csv` – kontrollera den.
4. Kör `bygg_enkater.py`. Bygget stannar om kommunens antal svar eller
   viktat index inte går ihop med skolornas.
5. Kopiera `docs/data-enkater.json` till `tests/fixtures/data/`, kör
   `node scripts/facit_webbplats.js --skriv-om` och granska diffen.

Kolumnerna i `enkater.csv`: `källa` (Skolenkäten/GR-enkäten), `år`,
`omgång` (HT 2015, VT 2017, 2021 …), `nivå` (skola, kommun, riket, region),
`skolenhetskod`, `skola_id`, `skolnamn_vid_tillfället`, `huvudman`,
`respondentgrupp`, `årskurs`, `frågeområde_original`,
`frågeområde_harmoniserat` (tom = inte harmoniserat), `serie`,
`index_0_10`, `index_original`, `skala_original`, `antal_svar`,
`svarsfrekvens`, `frågesats` (märke över frågorna – ändras det bryts
trendlinjen), `kommentar` och `källfil`. GR-värden på 0–100 är delade med
10 i `index_0_10` och flaggade i `kommentar`.

Årskurs 9 skola för skola:

```bash
python3 scripts/hamta_grundskolor.py  # hämtar läsårena 2016/17– från Skolverket
python3 scripts/bygg_grundskolor.py  # bygger om docs/data-grundskolor.json
```

Hämtningen stannar om kolumnrubrikerna ändrats eller om de två rapporterna
inte stämmer överens; bygget stannar om en skolenhet saknas i
`program.GRUNDSKOLOR`. Ny enhet: lägg till koden där.

Samma exporttjänst som slutbetygen, men rapport 92 i stället för 88, och på
kommunnivå i stället för per skolenhet. Skriptet stannar av sig själv på ett
läsår som ännu inte publicerats.

Kedjan från nian till gymnasiet:

```bash
python3 scripts/hamta_kullkedjan.py        # alla fyra rapporterna, alla år
python3 scripts/hamta_kullkedjan.py --del arskurs9   # eller en i taget
python3 scripts/bygg_nian_gymnasiet.py    # bygger om docs/data-nian-gymnasiet.json
```

Samma exporttjänst som slutbetygen, men fyra andra rapporter: 109
(slutbetyg årskurs 9, kommunnivå), 91 (genomströmning inom 3, 4 och 5
år), 89 (avgångselever, kommunnivå) och 60/61 (pendling mellan hem- och
skolkommun). Skriptet stannar av sig själv på ett år som ännu inte
publicerats och avbryter om en rapports kolumner har ändrats. Rapport 109
redovisar flera elevurval bredvid varandra, och vilka har ändrats genom
åren &ndash; kolumnerna letas därför upp via grupprubriken och aldrig via
position.

Barn och unga 0&ndash;15 år (enbart utfall, inga prognoser):

```bash
python3 scripts/hamta_scb.py          # hämtar 0–15 och 16–19 samtidigt
python3 scripts/bygg_befolkning.py   # bygger om docs/data-befolkning.json
                                      # och docs/data-varberg-befolkning.json
```

Kostnaden per elev i grundskolan:

```bash
python3 scripts/hamta_kolada.py       # båda delarna, Kungsbacka och riket
python3 scripts/hamta_kpi.py          # SCB:s fastställda KPI-årsmedeltal
python3 scripts/hamta_bnp.py          # BNP och rikets folkmängd
python3 scripts/hamta_kostnader.py    # Skolverkets tal, kontrollkälla
python3 scripts/bygg_kostnader.py    # bygger om docs/data-kostnader.json
python3 scripts/bygg_resurser.py     # bygger om docs/data-resurser.json
```

Kolada publicerar ett kostnadsår i slutet av augusti året efter, och
Skolverket något senare; båda hämtskripten stannar av sig själva på ett
år som inte finns ännu. KPI-hämtningen behövs bara när ett nytt
årsmedeltal fastställts (mitten av januari) &ndash; utan det får det
senaste kostnadsåret inget fast pris, och prisnivån stannar på året
innan. Att Kolada och Skolverket säger samma sak om Kungsbacka
kontrolleras av testsviten, liksom att kostnadsslagen summerar till
kostnaden per elev.

Förtidsröstningen (inget extra beroende; Excel-filerna läses med
standardbiblioteket):

```bash
python3 scripts/hamta_fortidsroster.py            # 2026, Valmyndighetens fil
python3 scripts/hamta_fortidsroster.py --ar 2022  # de historiska, en gång
python3 scripts/hamta_fortidsroster.py --ar 2018  # (även 2014 och 2010)
python3 scripts/hamta_rostberattigade.py          # röstberättigade, en gång
python3 scripts/bygg_fortidsroster.py            # bygger om docs/data-fortidsroster/
```

Valresultatet per valdistrikt (inget extra beroende):

```bash
python3 scripts/hamta_valresultat.py                 # alla tre valen, fem år
python3 scripts/hamta_valresultat.py --val riksdag  # bara ett val
python3 scripts/hamta_valresultat.py --ar 2026      # bara ett år
python3 scripts/hamta_harkomst.py                   # var 2022 års nya distrikt kom ifrån
python3 scripts/bygg_valresultat.py                # bygger om docs/data-*val.json
```

De fyra äldre valen är färdigräknade och ändras inte; de behöver hämtas en
enda gång. **2026 är undantaget.** Valmyndigheten räknar i två steg.
Den preliminära räkningen innehåller bara rapportpartier, saknar de små
lokala partierna, och de sent inkomna förtidsrösterna och brevrösterna
kommer med först efter valdagen; den slutliga är den fastställda.
Hämtskriptet läser
`https://resultat.val.se/resultatfiler/val2026/index.md5` och tar den
slutliga räkningen så fort den finns där *och* omfattar Kungsbackas alla
valdistrikt &ndash; riksdagsvalets slutliga fil täcker hela riket och
publiceras så fort det första distriktet i landet är räknat, och en fil
utan Kungsbacka säger mindre än den preliminära. Bytet sker inte av sig
självt &ndash; kör om de två kommandona ovan när räkningen är fastställd.
Sidan skriver ut vilken räkning den visar, så det syns om det inte gjorts.

Prognosen ingår inte i den kedjan. Den ställdes en gång med
`python3 scripts/gor_prognos.py`, och skriptet vägrar sedan skriva över
filen &ndash; det krävs `--skriv-om`, och då är prognosen inte längre
densamma som den som publicerades.

Under förtidsröstningen 2026 gör GitHub Actions det här automatiskt två
gånger om dagen, strax efter att Valmyndigheten uppdaterat sin fil kl. 06
och 14 (`.github/workflows/fortidsroster.yml`, går även att starta för
hand). Hämtskriptet sparar Valmyndighetens fil orörd och skriver bara om den
när innehållet ändrats, så tidsstämpeln i `hamtad.json` anger när datat
senast ändrades och jobbet committar inte tomma uppdateringar. Jobbet
pushar till `main` med secreten `FORTIDSROSTER_TOKEN` (en fine-grained
personlig token från repots ägare, bara detta repo, *Contents: read and
write*), och ägaren står i bypass-listan för regeluppsättningen "Main
rules" &ndash; annars stoppas pushen av kravet på pull request. Utan
secreten hämtar och bygger jobbet ändå, men stannar vid pushen med en
varning. Bygget
ger en fil per kommun, län och rike (312 områden, med en SUMMA-rad för
riket i Valmyndighetens fil bortsorterad); sidan hämtar bara det område
som visas, med Kungsbacka som standard (`data-omrade` på `<body>`) och
`?omrade=<namn>` i adressen för alla andra. De historiska filerna har
andra format än 2026 års (Latin-1; 2022 med enbart vagnretur som
radbrytning och tidsstämplade kolumnrubriker, 2010&ndash;2018 med gemena
rubriker); tolkningen klarar alla och avbryter om kolumnerna ändrats.
2018, 2014 och 2010 ritas bara som tunna linjer i huvudgrafen. Siffrorna över förtidsröster är preliminära och kan
justeras fram till den 16 september 2026. Sidan jämför åren på *dagar
kvar till valdagen*, inte på kalenderdatum, så att samma veckodag hamnar
på samma plats.

Sidan visar också **en prognos** för hur många förtidsröster valet
slutar på, för hela riket och för Kungsbacka. Den ställdes en enda gång,
den 3 september 2026 vid tio dagar kvar, av `scripts/gor_prognos.py`, och
ligger frusen i `data/fortidsroster/prognos.json`. Den räknas aldrig om:
skriptet vägrar skriva över filen, hämtjobbet kör det inte, och sidan
ritar bara ut de tal som står där. Det är avsiktligt &ndash; en prognos som
räknas om vid varje sidvisning följer med datat och kan aldrig ha fel,
medan den här går att jämföra med utfallet. Sidan visar också hur långt
ifrån den ligger.

Modellen: den andel av slutsumman som var inne vid samma antal dagar kvar
i tidigare val, tillämpad på årets tal, med ett omfång mellan två
ytterlägen &ndash; att försprånget mot förra valet bara är tidigareläggning,
och att det håller i sig hela vägen. Modellens fel vid tidigare val är
uträknat för samma område och står i rutan. Prognosen ritas i orange och
prickat, aldrig i sidans blå, som betyder uppmätt. Metoden beskrivs på
[metodsidan](https://moggleif.github.io/politik/metod.html).

Kommunfullmäktiges inspelade möten:

```bash
python3 scripts/hamta_fullmaktige.py   # kommunens sida, Screen9 och YouTube (fullmaktige_youtube.py)
python3 scripts/bygg_fullmaktige.py   # bygger om docs/data-fullmaktige.json
```

Hämtningen väntar några sekunder mellan varje YouTube-video och försöker
igen när YouTube svarar att det kommer för många anrop. Visningarna ändras
varje gång, så varje körning ger en ny datafil.

Kullarna (kör efter att meritvärdena och slutbetygen byggts om &ndash;
skriptet läser de färdiga docs-filerna så att namnbyten och skolflyttar
bara hanteras på ett ställe):

```bash
python3 scripts/bygg_kull.py         # bygger om docs/data-kull.json
python3 -m unittest discover tests    # kontrollräknar beräkningarna
```

Alla medelvärden summeras exakt med `math.fsum`, så att bygget ger
samma siffror oavsett Python-version &ndash; vanlig flyttalsaddition
gjorde utdatan versionsberoende på andra decimalen, eftersom Python 3.12
införde kompenserad summering i `sum()`.

Testerna stämmer bland annat av att samtliga datafiler i `docs/` är
exakt vad byggskripten ger av innehållet i `data/` &ndash; inga siffror
i utdatan får vara ändrade för hand &ndash; och vaktar dessutom
presentationen: startsidan får inte visa det horisontblandade
samlingsmåttet som ett generellt prognosfel, och kulljämförelsen får
inte beskrivas som individuppföljning. Vid varje push och pull request
körs testerna i GitHub Actions (`.github/workflows/test.yml`),
tillsammans med sju kontroller av den färdiga webbplatsen: interna
länkar och lokala källfiler (`scripts/kontrollera_lankar.py`),
HTML-validering (html-validate), ett rök-test som laddar varje sida i
webbläsare och faller på JavaScript-fel, saknade resurser eller sidor
som inte ritar sina diagram (`scripts/smoke_webbplats.js`), ett facit
över vad sidorna faktiskt ritar (`scripts/facit_webbplats.js`), ett
interaktionstest som använder varje reglage
(`scripts/interaktion_webbplats.js`), och en
tillgänglighetskontroll (`scripts/tillganglighet.js`) som kör axe-core
mot WCAG 2.1 A och AA, tabbar igenom varje sida för att se att alla
kontroller nås och har synlig fokusmarkering, och kontrollerar att
sidan inte rullar i sidled på en 360 pixlar bred skärm, och en kontroll
med fientligt data (`scripts/fientligt_webbplats.js`), som beskrivs under
[Säkerhet](#säkerhet).

Hämtningen är helt automatisk &ndash; både CSV-filerna i `docs/rapporter/`
och JSON-filerna i `data/slutbetyg/` skrivs om. Skolverket publicerar det
gångna läsåret i november; dessförinnan svarar exporttjänsten med en tom
tabell och hämtningen stannar där. `hamta_slutbetyg.py` avbryter om
kolumnerna i exportfilen har ändrats, och `bygg_slutbetyg.py` varnar om ett
skol- eller programnamn inte känns igen &ndash; ett namnbyte som inte fångas
upp blir annars två serier i stället för en.

### Facit över det sidorna ritar

Sidskripten exporterar ingenting och skriver rakt i DOM:en, så det finns
inga funktioner att enhetstesta. Det som går att låsa fast är i stället
vad sidorna *ritar*. `scripts/facit_webbplats.js` laddar varje sidläge i
Chromium och jämför utfallet mot ett incheckat facit i `tests/facit/`:

- varje diagrams `config.data` och `config.options`, funktioner som källtext
- de tickar och gränser Chart.js faktiskt räknade ut, inte bara indatan
- varje tabell cell för cell
- varje reglages alternativ och valda värde
- varje id-satt elements markup och om det är dolt &ndash; alltså
  `kort-sagt-lista`, `meta-rad`, `lista-kallor`, `kalla-*`, `not-*` och
  `slutsats-*`, men också startsidans räknade kort och de sektioner som
  visas eller göms efter vad datat säger

Just den sista punkten är en regel och inte en handskriven lista med flit.
En uppräkning av id:n missade startsidan helt &ndash; dess kort fylls i
under `fakta-*` och `undertext-*` &ndash; och facit såg täckt ut medan det
var tomt. Element som innehåller en tabell, ett diagram eller andra
id-satta element bidrar bara med om de är dolda: deras innehåll fångas
redan på annat håll.

28 sidlägen täcks, frågesträngen inräknad: `?val=`, `?parti=`,
`?distrikt=`, `?matt=` och `?omrade=` ger olika bilder och har därför
var sitt facit.

```bash
node scripts/facit_webbplats.js              # jämför mot facit
node scripts/facit_webbplats.js --skriv-om   # skriv om facit efter en avsedd ändring
```

**Datat är fruset.** Kontrollen serveras ur `tests/fixtures/data/`, inte ur
`docs/`. Förtidsröstjobbet skrev om `docs/data-fortidsroster/` två gånger
om dygnet och pushade till `main`; kördes facit mot de riktiga filerna vore
kontrollen röd inom ett dygn och avstängd inom en vecka. Sidorna märker
ingenting &ndash; de begär samma adresser som vanligt, och servern svarar
med fixturen. Av samma skäl fryses klockan i webbläsaren: `fortidsrostning.js`
och `index.js` räknar ut vilken dag som pågår vid laddning, och deras facit
skulle annars driva varje dygn. Tidpunkten står i skriptet och hör ihop med
fixturdatat &ndash; byts fixturerna ut ska den flyttas med.

**Att skriva om facit är en avsedd handling, inte en utväg.** Faller
kontrollen är första frågan om ändringen var menad. Var den det &ndash; en ny
siffra i fixturen, en omskriven slutsatstext, ett nytt diagram &ndash; kör
`--skriv-om` och låt diffen följa med i samma pull request, så att
granskningen ser vad som flyttade sig. Var den inte det, är det en bugg.
Skillnaderna skrivs ut med sin väg in i strukturen, så att det syns var:

```
SKILJER meritvarden.html
     .tabeller[4].rader[1][1].text: facit "247,5 (11)" → sidan "247,48 (11)"
```

### Reglagen, som de används

Facit och rök-testet granskar sidorna som de *laddas*. Ingen av dem rörde
ett reglage, och det var därför partiväljarbuggen kunde ligga ute med grön
CI: valresultatsidans partiväljare växte från 10 alternativ till 49 när
valet byttes fram och tillbaka. `scripts/interaktion_webbplats.js` använder
sidorna i stället:

- varje reglage ställs om och tillbaka; efter rundturen ska vyn vara
  densamma som vid start
- **ingen `<select>` får någonsin ha samma alternativ två gånger**, avläst
  på hela sidan efter varje steg &ndash; inte bara i den väljare som rördes,
  eftersom felet satt i en delad funktion
- adressraden ska spegla läget, och en delad länk ge samma vy som att
  klicka sig dit
- bakåt och framåt ska ge tillbaka läget fullt ut, med ett tryck

```bash
node scripts/interaktion_webbplats.js
```

Kontrollen körs mot samma frysta fixturdata som facit, via
`scripts/testserver.js`. Rök-testet startar samma server men medvetet
*utan* fixturerna: det ska ladda de riktiga datafilerna, eftersom en av
dess uppgifter är att upptäcka ett trasigt databygge.

Två fel hittades när kontrollen skrevs, båda av samma sort som den bugg
som föranledde den &ndash; ett reglage vars läge inte gick att lita på:

- `K.kopplaValjare` föll tillbaka på *första* alternativet i stället för
  sidans förval när adressen inte nämner reglaget. Ämnessidan förvalde
  Matematik men hade Bild först i listan, så bakåtknappen landade på Bild
  medan en färsk laddning av samma adress gav Matematik.
- Kostnadssidan ritades innan måttväljaren kopplats till adressraden, så
  `?matt=hemkommun` visade förvalets siffror med det delade måttet i
  väljaren. Slutbetygssidan hade redan gått på samma mina och lappat
  lokalt, utan att någon annan fick veta det.

### Granskarna

Testerna säger om koden räknar rätt. Granskarna säger om den håller ihop:
oanvända variabler, skuggade namn, oavsiktliga globaler och grenar som
aldrig nås &ndash; sådant som `node --check` inte ser, eftersom den bara
frågar om filen parsar. Båda kör i CI och fäller bygget vid överträdelse.

```bash
npm ci --ignore-scripts               # samma låsta versioner som CI
npx eslint                            # docs/, scripts/ och tests/

pip install -r requirements-kontroll.txt
ruff check                            # scripts/ och tests/
```

Inställningarna står i `eslint.config.js` och `ruff.toml`, kommenterade
där ett val inte är självklart. Två val är värda att känna till: sidornas
JavaScript granskas som **ES5** (`var`, IIFE:er, inga moduler), så en
`const` som smyger sig in blir ett fel och inte en stilfråga; och ruff
väljer bara felklasserna `F` och `E9`, inte hela regelkatalogen &ndash;
poängen är att fånga fel, inte att formatera om koden.

### Säkerhet

Sidorna bygger tabeller och stycken med `innerHTML`, och regeln är att
all text ur datat går genom `esc()` och varje adress genom `sakerUrl()`
i `docs/gemensam-tal.js`. Kontrollen med fientligt data prövar utfallet i
stället för koden: varje sida laddas med fixturdata där varje text med
mellanslag fått en bit markup påhängd och varje https-adress bytts mot en
`javascript:`-adress, och en gång till med fientliga värden i
adressradens parametrar. Blir något av det markup, en länk eller ett
skript som körs, faller kontrollen. Id:n, koder och datum (text utan
mellanslag) lämnas orörda, eftersom sidorna slår upp sina serier på dem.

```bash
node scripts/fientligt_webbplats.js
```

ESLint förbjuder dessutom de andra vägarna in i DOM:en som tolkar markup
(`insertAdjacentHTML`, `outerHTML`, `document.write`), `eval` och dess
släktingar, och `javascript:`-adresser i sidskripten.
`tests/test_sakerhet.py` håller varje sidas Content Security Policy inom
det CLAUDE.md tillåter.

Hämtskripten läser alla svar genom `scripts/hamtning.py`, med en
tidsgräns och en största svarslängd (`STORSTA_SVAR`): ett för stort svar
stannar hämtningen i stället för att fylla minnet.

Beroendena är låsta: Python-paketen med exakta versioner i
`requirements.txt` (extraheringen) och `requirements-kontroll.txt` (ruff,
pip-audit), Node-verktygen i `package-lock.json`, och arbetsflödenas
actions på en commit. Dependabot föreslår nya versioner av alla tre, och
CI-jobbet *Kända sårbarheter i beroendena* kör `pip-audit` och
`npm audit`. Chart.js står i `package.json` bara för att bevakas: CI
kontrollerar att `docs/chart.umd.js` är byte för byte paketets
`dist/chart.umd.js`, så en ny version byts genom att filen kopieras dit.

## Publicering (GitHub Pages)

Sidan serveras från `docs/`-mappen. Aktivera under
**Settings → Pages → Build and deployment**: *Deploy from a branch*,
branch `main`, mapp `/docs`.

## Källor

- Kungsbacka kommuns befolkningsprognosrapporter (länkade på hemsidan,
  lokala kopior i `docs/rapporter/`)
- Varbergs kommuns befolkningsprognoser: Swecos rapporter 2023&ndash;2026
  och prognostabellerna i kommunbudgetarna 2018&ndash;2022 (lokala kopior
  `docs/rapporter/varberg-*.pdf`)
- SCB, Befolkningsstatistik (BE0101), tabellen *Folkmängden efter region,
  civilstånd, ålder och kön* — hämtas via [SCB:s öppna API](https://www.scb.se/vara-tjanster/oppna-data/api-for-statistikdatabasen/)
- Göteborgsregionen (GR), Gymnasieantagningen: *Antagningspoäng och
  medelvärde* efter varje års slutantagning
  ([antagningsstatistiken](https://goteborgsregionen.se/kunskapsbank/antagningsstatistikgymnasieantagning.5.51f49f9317c1158e1c21ba83.html))
- Skolverket, Utbildningsstatistik: *Gymnasieskola &ndash; Avgångselever,
  nationella program*, hämtad ur Skolverkets exporttjänst
  ([statistiken](https://www.skolverket.se/skolutveckling/statistik/sok-statistik-om-forskola-skola-och-vuxenutbildning))
- Skolverket, Utbildningsstatistik: *Grundskola &ndash; Slutbetyg per ämne
  årskurs 9*, ur samma exporttjänst (rapport 92, kommunnivå)
- Skolverket, Utbildningsstatistik: *Gymnasieskola &ndash; Antal elever, per
  program* (rapport 58), kommunnivå &ndash; antalet elever per program och
  årskurs, varav kolumnen för skolår 1 är den som platssidan använder
- Skolverket, Utbildningsstatistik: *Grundskola &ndash; Slutbetyg årskurs 9*
  (rapport 109), *Gymnasieskola &ndash; Genomströmning inom 3, 4 och 5 år,
  GY11* (91), *Gymnasieskola &ndash; Avgångselever, nationella program*
  på kommunnivå (89) samt *Pendling mellan hem- och skolkommun* för
  gymnasiet (61) och grundskolan (60), ur samma exporttjänst
- Valmyndigheten, *Mottagna förtidsröster* per röstningslokal och dag
  ([rådata val 2026](https://www.val.se/valresultat-och-statistik/statistik-och-data/radata-val-2026),
  [rådata val 2002–2022](https://www.val.se/valresultat-och-statistik/statistik-och-data/radata-fran-val-2002-2022))
  samt *Antal röstberättigade per valdistrikt och valtyp* på
  kvalifikationsdagen
- Kungsbacka kommun, [*Webbsändningar från kommunfullmäktige*](https://kungsbacka.se/kommun-och-politik/politik-och-demokrati/politiska-moten-och-sammantraden/kommunfullmaktiges-sammantraden/webbsandningar-fran-kommunfullmaktige),
  sändningarna på Screen9 som sidan länkar till, och kommunens
  YouTube-spellista [*Kungsbacka kommunfullmäktige*](https://www.youtube.com/playlist?list=PLR8w9H5fc00oBGucMV-UzR7SuCO4kzfGU)

## Gemensamma byggstenar på sidorna

Alla sidor delar samma ram, och analyssidorna dessutom samma
komponenter (docs/gemensam-*.js):

- **Samma sidhuvud och samma sidfot på varje sida.** Högst upp ligger
  sajtraden till projektets andra sajter,
  [Giffå](https://moggleif.github.io/giffa/) och
  [Kungsbacka kommun](https://moggleif.github.io/kungsbackakommun/), med
  knappen *Sök*, som söker på alla sajterna – här i sidornas rubriker,
  ingresser och mellanrubriker (`docs/sok.json`) – och
  under den webbplatsens namn och ämnena som utfällbara menyer:
  Befolkning, Skolan (grundskolan, gymnasiet och elevenkäterna i var sin
  kolumn), Valen och fullmäktige, Jämför (Varberg, och fler kommuner och
  regioner när de kommer) och Metod. Längst ner en sidfot med länkar till
  startsidan, metodsidan,
  [källkoden på GitHub](https://github.com/moggleif/politik) och
  felanmälan, sidans egna källor och en rad om att sidorna är
  fristående. Båda byggs av `scripts/bygg_sidmall.py`, som skriver in
  dem i varje docs/*.html &ndash; menyn finns alltså bara på ett ställe,
  och CI faller om en sida hamnat i otakt. Menyns form, sajtraden och
  knappen *Meny* på smal skärm kommer från Giffås gemensamma meny
  (`/giffa/sajter.css` och `/giffa/sajter.js`, Giffås
  [beslut 0013](https://github.com/moggleif/giffa/blob/main/beslut/0013-gemensam-meny-fran-giffa.md)),
  som ligger på samma adress. Menyerna är `<details>` och fungerar utan
  JavaScript; utan Giffås skript saknas bara sajtraden och knappen.
- **Mörkt tema.** Knappen med månen i sajtraden byter till mörkt tema,
  och valet gäller också på projektets andra sajter; utan val följer
  sidorna läsarens inställning. Giffås `/giffa/tema.js` sätter det valda
  temat innan sidan ritas
  ([beslut 0015](https://github.com/moggleif/giffa/blob/main/beslut/0015-morkt-tema-i-sajtraden.md)).
  Sidans färger står med ett ljust och ett mörkt värde i `docs/style.css`,
  diagrammens i `FARG`, `PALETT` och ramperna i `docs/gemensam-farger.js`, och
  en sida med diagram laddas om när temat byts, så att diagrammen ritas med de nya
  färgerna. I en webbläsare som spärrat lagringen kan valet därför inte
  följa med omladdningen, och sidan behåller läsarens inställning.
- **"Kort sagt"** överst: de viktigaste observationerna, beräknade ur
  sidans datafil vid varje sidvisning &ndash; ingenting är hårdkodat.
- **Delbara URL:er**: valen i reglagen speglas i adressraden
  (t.ex. `slutbetyg.html?grupp=yrkesprogram&matt=andelexamen&year=2024`),
  så att en länk ger samma vy; bakåt/framåt i webbläsaren fungerar.
- **Tabeller**: sorterbara på kolumn, nedladdningsbara som CSV och
  kopierbara. Saknade värden skiljer på sekretess (&rdquo;..&rdquo;,
  färre än tio elever) och &rdquo;fanns inte&rdquo; (&ndash;).
- **Källistan** byggs av `K.kallpost`: titel, detaljrad och länkar, där
  varje adress går genom `sakerUrl` och en adress som inte håller måttet
  gör att länken inte ritas alls.
- **Databegränsningar** visas i en liten ruta intill det diagram där
  begränsningen märks (2018 års saknade antagningsrapport, Skolverkets
  dubbelprickning, prognosrapporten 2021 med annan åldersindelning).
- **Metadataraden** under ingressen: källa, period, senaste data och
  när datat hämtades.
- I diagram med många linjer tonas övriga linjer ned när användaren
  pekar på en linje eller på ett namn i teckenförklaringen. Serierna
  skiljs åt med färg *och* punktform/streckning, så att ingen
  information bärs av färgen ensam.
- **Samma axlar i tidsserierna.** Sidorna som ritar ett mått år för år
  (kostnaderna, resurserna, befolkningen) hämtar axlar, rutor och
  linjer ur `K.arsOptions` och `K.linjeSerie` i stället för att ha var
  sin kopia. Talen på axlarna formateras av Chart.js svenska locale, som
  sätts en gång för alla diagram &ndash; så att ett antal skrivs
  &rdquo;15&nbsp;000&rdquo; och inte &rdquo;15,000&rdquo;, och ett
  decimaltal &rdquo;12,4&rdquo; och inte &rdquo;12.4&rdquo;.
- **Noll är noll.** En förändring skrivs med sitt tecken
  (&rdquo;+1,5&rdquo;, &rdquo;&minus;0,3&rdquo;), men det som avrundas
  till noll skrivs utan: &rdquo;0,0&rdquo;, aldrig &rdquo;+0,0&rdquo; eller
  &rdquo;&minus;0,0&rdquo;. Det gäller varje tal på sidorna, också på
  axlarna och i tabellerna, och ordet bredvid: står det 0,0 säger texten
  inte &rdquo;för högt&rdquo; eller &rdquo;upp&rdquo;.
- **Samma diagram på syskonsidorna.** Meritvärdes- och slutbetygssidan
  ritar de bilder de har gemensamt &ndash; rangordningen, förändringen och
  programgrupperna &ndash; med samma byggstenar i docs/gemensam-axlar.js, så att
  de två sidorna inte kan glida isär i hur samma bild ser ut.
- **Besöksstatistik**: sidvisningarna räknas med
  [GoatCounter](https://www.goatcounter.com/) &ndash; öppen källkod,
  inga kakor, inga sparade IP-adresser &ndash; via count.js-taggen sist
  på varje sida. Inget visas på sidorna. Sidornas Content Security
  Policy släpper därför igenom `gc.zgo.at` (skriptet) och
  `moderat.goatcounter.com` (räkningen); allt annat externt är
  fortfarande blockerat. Testerna besvarar skriptet lokalt.

## Licens

MIT — se [LICENSE](LICENSE). Diagrammens färgsättning följer en
kontrast- och färgblindhetsvaliderad standardpalett.
