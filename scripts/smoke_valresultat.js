/* Rök-testets kontroller som bara gäller valresultat.html: de små
   diagrammen per markerat distrikt, indikatorn bakåt för ett nytt
   distrikt och den gamla adressen kommunval.html. Varje kontroll går
   till sidan, läser ut läget och jämför i en ren funktion. */

"use strict";

const { nySida, oppna } = require("./smoke_stod");

/* ---------- Ett litet diagram per markerat distrikt ---------- */

const SLUGAR = ["onsala-kyrka", "innerstaden", "anneberg"];

function lasSmadiagram(page, slugar) {
  return page.evaluate(function (slugarna) {
    return {
      antal: document.querySelectorAll("#smadiagram-rutnat canvas").length,
      teckenposter: document.querySelectorAll("#teckenforklaring-enskilt .teckenpost").length,
      skalor: slugarna.map(function (s) {
        const c = Chart.getChart(document.getElementById("diagram-enskilt-" + s));
        return c ? [c.scales.y.min, c.scales.y.max] : null;
      }),
    };
  }, slugar);
}

/* Lika många diagram som markeringar och en gemensam y-axel, så att
   bilderna går att jämföra med ögat. */
function bedomSmadiagram(lage, slugar) {
  const fel = [];
  if (lage.antal !== slugar.length) {
    fel.push("förväntade " + slugar.length + " små diagram, fann " + lage.antal);
  }
  if (!lage.teckenposter) fel.push("teckenförklaringen över rutnätet är tom");
  const forsta = lage.skalor[0];
  lage.skalor.forEach(function (skala, i) {
    if (!skala) { fel.push(slugar[i] + ": diagrammet ritades aldrig"); return; }
    if (forsta && (skala[0] !== forsta[0] || skala[1] !== forsta[1])) {
      fel.push(slugar[i] + ": y-axeln " + skala.join("–") + " skiljer sig från "
        + slugar[0] + "s " + forsta.join("–") + "; diagrammen ska dela skala");
    }
  });
  return fel;
}

/* Alla 46 distrikt är fler än taket: diagrammen ska då rivas, inte
   ligga kvar med gammal data, och sidan säga varför. */
function bedomOverTaket(efter) {
  const fel = [];
  if (efter.antal !== 0) {
    fel.push("alla distrikt markerade: " + efter.antal
      + " små diagram ligger kvar, förväntade noll");
  }
  if (!efter.not) fel.push("alla distrikt markerade: ingen not om taket");
  return fel;
}

async function granskaSmadiagram(browser, bas) {
  const fel = [];
  const page = await nySida(browser, fel);
  await oppna(page, bas + "/valresultat.html?parti=sd&distrikt=" + SLUGAR.join(","), function () {
    return document.querySelectorAll("#smadiagram-rutnat canvas").length > 0;
  });
  const lage = await lasSmadiagram(page, SLUGAR);
  await page.click("#valj-alla");
  await page.waitForTimeout(400);
  const efter = await page.evaluate(function () {
    return {
      antal: document.querySelectorAll("#smadiagram-rutnat canvas").length,
      not: (document.getElementById("not-enskilt").textContent || "").trim().length,
    };
  });
  await page.close();
  return fel.concat(bedomSmadiagram(lage, SLUGAR), bedomOverTaket(efter));
}

/* ---------- Den gamla adressen ----------
   kommunval.html ligger kvar som en sida som skickar besökaren vidare
   till valresultat.html – GitHub Pages kan inte svara med en
   omdirigering. Frågesträngen ska följa med, så att en delad länk landar
   i samma vy, och sidan ska duga också utan JavaScript. */

const FRAGA = "?parti=sd&distrikt=innerstaden";

function bedomVidaresand(adress, lage) {
  const fel = [];
  const url = new URL(adress);
  if (!url.pathname.endsWith("/valresultat.html")) fel.push("skickades inte vidare: " + adress);
  if (url.search !== FRAGA) fel.push("frågesträngen följde inte med: " + (url.search || "(tom)"));
  if (!lage.rader) fel.push("den nya sidan ritade ingen tabell");
  if (lage.parti !== "SD") fel.push("partiet ur länken gick förlorat: " + lage.parti);
  if (lage.val !== "kommun") {
    fel.push("en länk till den gamla sidan ska landa i kommunvalet, inte "
      + lage.val);
  }
  return fel;
}

/* Utan JavaScript sker ingen vidaresändning, och då är länken på sidan
   det enda som finns. Den måste peka rätt. */
function bedomUtanJs(utan) {
  const fel = [];
  if (utan.h1 !== 1) fel.push("utan JavaScript: förväntade en h1, fann " + utan.h1);
  if (!utan.main) fel.push("utan JavaScript: huvudinnehåll saknas");
  if (utan.href !== "valresultat.html") fel.push("utan JavaScript: länken pekar på " + utan.href);
  return fel;
}

async function lasVidaresand(browser, bas, fel) {
  const page = await nySida(browser, fel);
  await oppna(page, bas + "/kommunval.html" + FRAGA, function () {
    return document.querySelector("#tabell-distrikt tbody tr");
  });
  const lage = await page.evaluate(function () {
    return {
      rader: document.querySelectorAll("#tabell-distrikt tbody tr").length,
      parti: (document.getElementById("valj-parti") || {}).value,
      val: (document.getElementById("valj-val") || {}).value,
    };
  });
  const adress = page.url();
  await page.close();
  return bedomVidaresand(adress, lage);
}

async function lasUtanJs(browser, bas) {
  const utanJs = await browser.newContext({ javaScriptEnabled: false });
  const sida = await utanJs.newPage();
  await sida.goto(bas + "/kommunval.html" + FRAGA, { waitUntil: "load" });
  const utan = await sida.evaluate(function () {
    const a = document.getElementById("vidare");
    return {
      h1: document.querySelectorAll("h1").length,
      main: !!document.getElementById("huvudinnehall"),
      href: a ? a.getAttribute("href") : null,
    };
  });
  await utanJs.close();
  return bedomUtanJs(utan);
}

async function granskaFlyttad(browser, bas) {
  const fel = [];
  const medJs = await lasVidaresand(browser, bas, fel);
  return fel.concat(medJs, await lasUtanJs(browser, bas));
}

module.exports = {
  granskaSmadiagram, bedomSmadiagram, bedomOverTaket,
  granskaFlyttad, bedomVidaresand, bedomUtanJs,
};
