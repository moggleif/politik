/* Fientligt data: sidorna ska rita text som text, aldrig som markup.

   Sidskripten bygger tabeller och stycken med innerHTML, och regeln är
   att all text går genom esc() och varje adress genom sakerUrl(). Ingen
   granskare kan bevisa det över ett par hundra sammansatta strängar, så
   kontrollen prövar i stället utfallet: varje sida laddas med datafiler där
   varje text fått en bit markup påhängd och varje https-adress bytts mot
   en javascript:-adress. Läcker någon text igenom oescapad står ett
   element med attributet data-elak i sidan; släpps en adress igenom
   osanerad står en javascript:-länk där.

   Ett id, en kod eller ett datum (text utan mellanslag) lämnas orört,
   eftersom sidorna slår upp sina serier på dem. Kontrollen säger därför
   ingenting om sådana fält, bara om den löptext som sidorna visar.

   Adressraden prövas på samma sätt: varje sida laddas också med
   fientliga värden i de parametrar reglagen läser.

   Körs mot fixturdatat via testserver.js, aldrig mot levande data.

   Körs:  node scripts/fientligt_webbplats.js
   Kräver playwright. CHROMIUM_BIN pekar ut en egen Chromium-binär. */

"use strict";

const fs = require("fs");
const path = require("path");
const { chromium } = require("playwright");
const { startaServer, nySida, DOCS } = require("./testserver");

const MARKUP = "<b data-elak>x</b>";
const ADRESS = "javascript:window.__elak=1";
const PARAMETRAR = ["year", "program", "matt", "omrade", "val", "parti", "distrikt", "mote", "lista"];

function forgifta(varde) {
  if (typeof varde === "string") return forgiftaText(varde);
  if (Array.isArray(varde)) return varde.map(forgifta);
  if (varde && typeof varde === "object") {
    const ut = {};
    Object.keys(varde).forEach(function (k) { ut[k] = forgifta(varde[k]); });
    return ut;
  }
  return varde;
}

function forgiftaText(text) {
  if (/^https:\/\//i.test(text)) return ADRESS;
  return /\s/.test(text) ? text + MARKUP : text;
}

async function fientligaData(page) {
  await page.route(/\/data[^/]*(\/[^/]+)?\.json(\?|$)/, async function (r) {
    const svar = await r.fetch();
    const data = forgifta(await svar.json());
    r.fulfill({ response: svar, body: JSON.stringify(data) });
  });
}

/* Det sidan visat som text, och det som blivit markup. Funktionen körs i
   sidan. */
function avlas() {
  const lankar = Array.from(document.querySelectorAll("[href],[src]"));
  return {
    element: document.querySelectorAll("[data-elak]").length,
    adresser: lankar.filter(function (e) {
      return /^\s*javascript:/i.test(e.getAttribute("href") || e.getAttribute("src"));
    }).length,
    synligText: document.body.textContent.split("<b data-elak>").length - 1,
    kord: window.__elak === 1
  };
}

async function provaSida(browser, adress) {
  const page = await nySida(browser);
  await fientligaData(page);
  await page.goto(adress, { waitUntil: "networkidle" });
  const utfall = await page.evaluate(avlas);
  await page.close();
  return utfall;
}

function fientligAdress(bas, sida) {
  const fraga = PARAMETRAR.map(function (p) {
    return p + "=" + encodeURIComponent("\"><b data-elak>x</b>");
  }).join("&");
  return bas + "/" + sida + "?" + fraga;
}

function fel(utfall) {
  const ut = [];
  if (utfall.element) ut.push(utfall.element + " element ur datat blev markup");
  if (utfall.adresser) ut.push(utfall.adresser + " javascript:-adresser släpptes igenom");
  if (utfall.kord) ut.push("ett skript ur datat kördes");
  return ut;
}

async function provaAlla(browser, bas) {
  const sidor = fs.readdirSync(DOCS).filter(function (f) { return path.extname(f) === ".html"; });
  let antalFel = 0;
  for (const sida of sidor) {
    for (const adress of [bas + "/" + sida, fientligAdress(bas, sida)]) {
      const utfall = await provaSida(browser, adress);
      const hittat = fel(utfall);
      console.log((hittat.length ? "FEL " : "ok  ") + adress.slice(bas.length + 1, bas.length + 60) +
        "  (" + utfall.synligText + " texter ritade som text)");
      hittat.forEach(function (f) { console.log("     " + f); });
      antalFel += hittat.length;
    }
  }
  return antalFel;
}

(async function () {
  const server = await startaServer();
  const exe = process.env.CHROMIUM_BIN;
  const browser = await chromium.launch(exe ? { executablePath: exe } : {});
  const antalFel = await provaAlla(browser, "http://127.0.0.1:" + server.address().port);
  await browser.close();
  server.close();
  console.log(antalFel ? "\n" + antalFel + " fel." : "\nInga texter blev markup.");
  process.exit(antalFel ? 1 : 0);
})();
