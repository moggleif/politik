/* Rök-test av den färdiga webbplatsen: laddar varje sida i Chromium och
   faller på JavaScript-fel, misslyckade resursförfrågningar (404:or,
   datafiler som inte kan hämtas), saknad huvudrubrik eller saknat
   huvudinnehåll. Diagramsidorna ska dessutom ha ritat minst ett diagram
   och minst en tabellrad, så att ett trasigt databygge upptäcks.

   Sidor med regimmarkeringar granskas en gång till i en 360 px-vy: när
   Chart.js gallrar bort tickar vid smal skärm är det lätt att räkna fel på
   var markeringen ska stå, och den hamnar då på ett annat år än det den
   säger sig markera.

   Kontrollerna bor i smoke_sida.js (varje sida och regimmarkeringarna)
   och, för det som bara gäller valresultat.html, i smoke_valresultat.js,
   smoke_harkomst.js, smoke_valbyte.js och smoke_treval.js. Här står
   vilka sidor som granskas, och körningen.

   Körs:  node scripts/smoke_webbplats.js
   Kräver playwright (npm ci --ignore-scripts && npx playwright install chromium).
   Sätt CHROMIUM_BIN för att peka på en egen Chromium-binär. */

"use strict";

const { chromium } = require("playwright");
const { startaServer } = require("./testserver");
const { rapportera } = require("./smoke_stod");
const { SMAL_VY, granska, granskaRegimmarkering } = require("./smoke_sida");
const { granskaSmadiagram, granskaFlyttad } = require("./smoke_valresultat");
const { granskaHarkomst } = require("./smoke_harkomst");
const { granskaValbyte } = require("./smoke_valbyte");
const { granskaTreVal } = require("./smoke_treval");

/* Sidor med diagram och tabeller; metod.html och index.html är rena
   textsidor (startsidans fakta fylls i men ritar inga diagram). */
const DIAGRAMSIDOR = [
  "befolkningsprognos.html", "gymnasiealdern.html", "barn-och-unga.html",
  "varberg-befolkningsprognos.html", "varberg-gymnasiealdern.html",
  "varberg-barn-och-unga.html",
  "amnesbetyg.html", "grundskolor.html", "enkater.html",
  "kostnad-per-elev.html", "resurser-till-skolan.html",
  "nian-till-gymnasiet.html",
  "platser.html",
  "meritvarden.html",
  "slutbetyg.html", "kursbetyg.html", "antagning-till-examen.html", "fortidsrostning.html",
  /* Samma sida för ett län och för riket – servern bortser från
     frågesträngen, sidan läser den. */
  "fortidsrostning.html?omrade=hallands-lan", "fortidsrostning.html?omrade=hela-riket",
  "valresultat.html",
  /* Samma sida med markerade distrikt och ett annat parti – reglagen
     läses ur frågesträngen, så en delad länk ska ge samma vy. */
  "valresultat.html?parti=s&distrikt=innerstaden,hede&matt=antal",
  /* Tio markerade distrikt: fler än palettens åtta färger, och ska ändå
     ritas var för sig. */
  "valresultat.html?parti=m&distrikt=anneberg,bjorkris,fjaras-norra,fjaras-sodra," +
    "fors,frillesas-kust,gottskar,hammero,innerstaden,hede",
  "valresultat.html?parti=sd&distrikt=alla",
  /* Tre markerade distrikt: ett litet partidiagram vardera. Granskas
     närmare i granskaSmadiagram nedan. */
  "valresultat.html?parti=sd&distrikt=onsala-kyrka,innerstaden,anneberg",
  /* Ett distrikt som ritades upp först 2022 och därför har indikatorer
     bakåt. Granskas närmare i granskaHarkomst nedan. */
  "valresultat.html?parti=m&distrikt=kolla-norra,kolla-sodra",
  /* Samma sida, de två andra valen. Bytet självt granskas närmare i
     granskaValbyte nedan. */
  "valresultat.html?val=region",
  "valresultat.html?val=riksdag&parti=sd&distrikt=innerstaden,hede",
  /* Ett parti som bara finns i kommunvalet, tillsammans med ett val där
     det inte ställer upp: sidan ska falla tillbaka på förvalet och rita. */
  "valresultat.html?val=riksdag&parti=kbabo",
  /* Samma parti i ett val där det ställde upp förr men inte i det
     senaste: inget tal att öppna "Kort sagt" med. Granskas närmare i
     granskaTreVal nedan. */
  "valresultat.html?val=region&parti=kbabo&matt=antal",
  "fullmaktige.html",
  "feriejobb.html",
];
const TEXTSIDOR = ["index.html", "metod.html"];
/* Sidor vars innehåll är en tabell och inget diagram: matrisen ska ritas,
   men något canvas finns inte att kräva. */
const TABELLSIDOR = ["rodalinjer.html", "efter-valet.html", "efter-regionvalet.html"];

/* Diagram med regimmarkeringar, och de år markeringarna gäller. Åren står
   här och hämtas inte ur sidan – annars skulle testet bekräfta det koden
   råkar göra i stället för det den ska göra. */
const REGIMSIDOR = [
  ["meritvarden.html", "diagram-utveckling", [2022, 2025]],
  ["slutbetyg.html", "diagram-utveckling", [2025]],
  ["amnesbetyg.html", "diagram-amne", [2023]],
  ["amnesbetyg.html", "diagram-alla", [2023]],
];

/* Kontrollerna som bara gäller en sida, med raden de skriver ut. */
const SARSKILDA = [
  [granskaSmadiagram, "valresultat.html (ett diagram per markerat distrikt)"],
  [granskaHarkomst, "valresultat.html (indikator bakåt för ett nytt distrikt)"],
  [granskaValbyte, "valresultat.html (byte av val)"],
  [granskaTreVal, "valresultat.html (partiet i de tre valen)"],
  [granskaFlyttad, "kommunval.html (gammal adress skickar vidare)"],
];

/* Varje sida med det den ska ha ritat. */
function sidorMedKrav() {
  return DIAGRAMSIDOR.map(function (s) { return [s, { diagram: true }]; })
    .concat(TABELLSIDOR.map(function (s) { return [s, { tabell: true }]; }))
    .concat(TEXTSIDOR.map(function (s) { return [s, {}]; }));
}

async function korAlla(browser, bas) {
  let antalFel = 0;
  for (const par of sidorMedKrav()) {
    antalFel += rapportera(par[0], await granska(browser, bas, par[0], par[1]));
  }
  for (const k of SARSKILDA) {
    antalFel += rapportera(k[1], await k[0](browser, bas));
  }
  for (const regim of REGIMSIDOR) {
    antalFel += rapportera(regim[0] + " / " + regim[1] + " (regimmarkering, " + SMAL_VY.width + " px)",
      await granskaRegimmarkering(browser, bas, regim));
  }
  return antalFel;
}

(async function () {
  const server = await startaServer("docs");
  const bas = "http://127.0.0.1:" + server.address().port;
  const exe = process.env.CHROMIUM_BIN;
  const browser = await chromium.launch(exe ? { executablePath: exe } : {});
  const antalFel = await korAlla(browser, bas);
  await browser.close();
  server.close();
  if (antalFel) {
    console.error("\n" + antalFel + " fel.");
    process.exit(1);
  }
  console.log("\nAlla sidor laddade utan fel.");
})();
