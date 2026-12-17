/* Sidlägena som facit_webbplats.js låser fast. */

"use strict";

/* Sidorna med de lägen som ska låsas fast. Frågesträngen är en del av
   läget: samma sida med ett annat val, parti eller mått är en annan bild
   och förtjänar ett eget facit.

   Listan står här och inte i smoke_webbplats.js, trots att sidorna är
   desamma: rök-testet behöver veta vilka sidor som *ritar diagram* för att
   kunna kräva det, medan facit bara behöver veta vilka lägen som finns.
   Att slå ihop dem vore en lista med två syften. */
const SIDOR = [
  /* Textsidorna ritar inga diagram och laddar inte ens Chart.js, men
     startsidans kort fylls med räknade sammanfattningar. */
  "index.html",
  "metod.html",

  "befolkningsprognos.html",
  "gymnasiealdern.html",
  "barn-och-unga.html",
  "varberg-befolkningsprognos.html",
  "varberg-gymnasiealdern.html",
  "varberg-barn-och-unga.html",
  /* Äldsta prognosåret på varje prognossida, och för Varberg året före
     luckan 2021–2022 då ingen prognos finns. */
  "befolkningsprognos.html?year=2015",
  "gymnasiealdern.html?year=2015",
  "varberg-befolkningsprognos.html?year=2017",
  "varberg-gymnasiealdern.html?year=2020",
  "amnesbetyg.html",
  /* Ett ämne med luckor i serien, där Skolverket prickat flera år. */
  "amnesbetyg.html?amne=modersmal",
  "grundskolor.html",
  "grundskolor.html?matt=meritvarde&visa=alla",
  /* Varje urval av skolor, med ett annat behörighetsmått. */
  "grundskolor.html?visa=kommunala",
  "grundskolor.html?matt=behorighet-naturvetenskap-teknik&visa=fristaende",
  /* Elevenkäterna: förvalet, en skola med årskurs 9 (annan serie än åk 8),
     en grupp där skolorna saknar värden men kommunen har (åk 2 finns bara
     i GR:s enkät) och vårdnadshavare, som är märkta som mindre tillförlitliga. */
  "enkater.html",
  "enkater.html?skola=kollaskolan&sgrupp=elever-ak9&grupp=elever-ak9&huvudman=kommunal",
  "enkater.html?skola=asaskolan&sgrupp=elever-ak2&jgrupp=elever-gy2&omrade=studiero",
  "enkater.html?skola=gottskar&sgrupp=vh-grundskola&grupp=vh-grundskola&skolform=grundskola",
  /* Jämförelsens kryssrutor ur adressen, med en skola som inte finns i
     urvalet och därför ska falla bort. */
  "enkater.html?jamfor=kollaskolan,kapareskolan,finnsinte",
  "kostnad-per-elev.html",
  /* Ett annat mått ur adressen: det läget visade förvalets siffror med
     det delade måttet i väljaren tills ordningen rättades. */
  "kostnad-per-elev.html?matt=hemkommun",
  "resurser-till-skolan.html",
  "nian-till-gymnasiet.html",
  /* Ett program med färre år och andra skolor än förvalet. */
  "nian-till-gymnasiet.html?program=international-baccalaureate",
  "platser.html",
  /* Det äldre läsåret i skillnadsdiagrammet: där är de flesta staplarna
     negativa, så både tecknet, färgvalet och summan prövas. */
  "platser.html?year=2024",
  /* Ett enskilt program i utvecklingsdiagrammet i stället för alla. */
  "platser.html?program=estetiska-programmet",
  "meritvarden.html",
  "slutbetyg.html",
  "antagning-till-examen.html",
  /* Ett program som är delat på två skolor, och äldsta året, efter
     luckan där ett år saknas i rangordningen. */
  "meritvarden.html?program=naturvetenskapsprogrammet-aranas",
  "meritvarden.html?year=2017",
  /* Vart och ett av de tre reglagen: en programgrupp, ett andelsmått i
     stället för betygspoäng och äldsta året. */
  "slutbetyg.html?grupp=yrkesprogram",
  "slutbetyg.html?matt=andelgrundlbehorighet",
  "slutbetyg.html?year=2014",
  /* Kursbetygen: förvalet, en annan kurs (Naturvetenskap 1 saknas på två
     program och har inget ämne i nian) och ett äldre läsår i tabellen. */
  "kursbetyg.html",
  "kursbetyg.html?kurs=na1&year=2020",
  /* Ett program med få elever, där kullarna är små och glesa. */
  "antagning-till-examen.html?program=industritekniska-programmet",

  /* Förtidsröstningen: kommunen, ett län och riket. Bara de tre områdenas
     datafiler är frysta, medan områdeslistan är hel – väljarens 312
     alternativ är en del av utfallet. */
  "fortidsrostning.html",
  "fortidsrostning.html?omrade=hallands-lan",
  "fortidsrostning.html?omrade=hela-riket",

  "valresultat.html",
  "valresultat.html?parti=s&distrikt=innerstaden,hede&matt=antal",
  /* Tio markerade distrikt: fler än palettens åtta färger. */
  "valresultat.html?parti=m&distrikt=anneberg,bjorkris,fjaras-norra,fjaras-sodra," +
    "fors,frillesas-kust,gottskar,hammero,innerstaden,hede",
  "valresultat.html?parti=sd&distrikt=alla",
  "valresultat.html?parti=sd&distrikt=onsala-kyrka,innerstaden,anneberg",
  /* Distrikt som ritades upp först 2022 och har indikatorer bakåt. */
  "valresultat.html?parti=m&distrikt=kolla-norra,kolla-sodra",
  "valresultat.html?val=region",
  "valresultat.html?val=riksdag&parti=sd&distrikt=innerstaden,hede",
  /* Ett parti som bara finns i kommunvalet, i ett val där det inte
     ställer upp: sidan ska falla tillbaka på förvalet. */
  "valresultat.html?val=riksdag&parti=kbabo",
  /* Samma parti i ett val där det ställde upp förr men inte senast. */
  "valresultat.html?val=region&parti=kbabo&matt=antal",

  "fullmaktige.html",
  /* Ett äldre möte ur adressen, med inlägg före första ärendet. */
  "fullmaktige.html?mote=2025-02-04",
  /* Efter valet: standardvyn (2022, alla partier), ett parti ur ett val där namn och
     uppdrag är delvis framtagna, och ett val där uppdragen inte är beslutade. */
  "efter-valet.html",
  "efter-valet.html?val=2018&parti=m",
  "efter-valet.html?val=2026&parti=kd",
  "efter-valet.html?val=alla&parti=m",
  /* Efter regionvalet: standardvyn, ett parti med fyra valsedlar och en av dem
     ur adressen, två valsedlar med samma personer, och obeslutade uppdrag med
     en ledamot som inte går att koppla till en plats. */
  "efter-regionvalet.html",
  "efter-regionvalet.html?val=2022&parti=m",
  "efter-regionvalet.html?val=2022&parti=m&lista=2879",
  "efter-regionvalet.html?val=2026&parti=sd",
  "efter-regionvalet.html?val=2026&parti=kd",
  "rodalinjer.html",
  "feriejobb.html",
];

module.exports = { SIDOR };
