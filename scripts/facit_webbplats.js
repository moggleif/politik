/* Facit över sidornas renderade utfall.

   Laddar varje sida i Chromium, plockar ut allt sidan *räknat fram* och
   jämför mot ett incheckat facit i tests/facit/. Går något isär utan att
   någon menade det, faller kontrollen och skillnaden skrivs ut med sin
   väg in i strukturen.

   Det här är enda sättet att täcka sidskripten i befintligt skick: de
   exporterar ingenting och skriver rakt i DOM:en, så det finns inget att
   enhetstesta. Vad de *ritar* går däremot att låsa fast, och det är det
   som gör en omskrivning säker – jämför facit före och efter, och varje
   kvarvarande skillnad ska gå att peka på och förklara.

   Per sida plockas:
   - varje diagrams config.data och config.options, funktioner som källtext
   - de tickar och gränser Chart.js faktiskt räknade ut, inte bara indatan
   - varje tabell cell för cell
   - varje reglages alternativ och valda värde
   - varje id-satt elements markup och om det är dolt – därmed
     kort-sagt-lista, meta-rad, lista-kallor, kalla-*, not-* och
     slutsats-*, men också startsidans räknade kort

   Sidlägena står i facit_sidor.js och plockningen, som körs i sidan, i
   facit_plock.js. Servern, den frysta klockan och fixturdatat kommer ur
   testserver.js, som delas med interaktionstesterna.

   Körs:  node scripts/facit_webbplats.js
   Skriv om facit efter en avsedd ändring:
          node scripts/facit_webbplats.js --skriv-om
   Kräver playwright. CHROMIUM_BIN pekar ut en egen Chromium-binär. */

"use strict";

const fs = require("fs");
const path = require("path");
const { chromium } = require("playwright");
const { startaServer, nySida } = require("./testserver");
const { SIDOR } = require("./facit_sidor");
const { PLOCK } = require("./facit_plock");

const FACIT = path.join(__dirname, "..", "tests", "facit");

const SKRIV_OM = process.argv.indexOf("--skriv-om") !== -1;

/* Kanonisk JSON: nycklarna i bokstavsordning hela vägen ned, så att en
   diff visar innehållsskillnader och inte iterationsordning. */
function kanoniskt(v) {
  if (Array.isArray(v)) return v.map(kanoniskt);
  if (v && typeof v === "object") {
    const ut = {};
    Object.keys(v).sort().forEach(function (k) { ut[k] = kanoniskt(v[k]); });
    return ut;
  }
  return v;
}

function facitfil(sida) {
  return path.join(FACIT, sida.replace(/[^a-z0-9]+/gi, "_") + ".json");
}

/* Första skillnaderna med sin väg in i strukturen. En rå textdiff av
   50 000 rader JSON säger inte vad som ändrats; "diagram[2].data
   .datasets[0].data[7]: 41,2 → 41,3" gör det. */
function skillnader(vantat, fick, vag, ut) {
  if (ut.length >= 10) return ut;
  const a = JSON.stringify(vantat);
  const b = JSON.stringify(fick);
  if (a === b) return ut;
  const bada = vantat && fick && typeof vantat === "object" && typeof fick === "object" &&
    Array.isArray(vantat) === Array.isArray(fick);
  if (bada) {
    const nycklar = Object.keys(vantat).concat(Object.keys(fick))
      .filter(function (k, i, alla) { return alla.indexOf(k) === i; }).sort();
    nycklar.forEach(function (k) {
      const stig = Array.isArray(vantat) ? vag + "[" + k + "]" : vag + "." + k;
      if (!(k in vantat)) ut.push(stig + ": saknas i facit, sidan gav " + kort(fick[k]));
      else if (!(k in fick)) ut.push(stig + ": finns i facit, sidan gav ingenting");
      else skillnader(vantat[k], fick[k], stig, ut);
    });
    return ut;
  }
  ut.push(vag + ": facit " + kort(vantat) + " → sidan " + kort(fick));
  return ut;
}

function kort(v) {
  const s = JSON.stringify(v);
  return s === undefined ? "undefined" : s.length > 90 ? s.slice(0, 90) + "…" : s;
}

async function plocka(browser, bas, sida) {
  const page = await nySida(browser);
  const fel = [];
  page.on("pageerror", function (e) { fel.push("pageerror: " + e.message); });
  await page.goto(bas + "/" + sida, { waitUntil: "networkidle" });
  /* "networkidle" kan infalla innan sidan hunnit rita: vänta in en
     tabellrad eller sidans felruta i stället för en fast tid. */
  await page.waitForFunction(function () {
    const s = document.getElementById("status");
    return document.querySelector("table tbody tr") || (s && !s.hidden) ||
      document.readyState === "complete";
  }, null, { timeout: 15000 }).catch(function () { /* bedöms av innehållet */ });
  /* Chart.js räknar ut skalor i en animationsram; utan den saknar de tickar. */
  await page.waitForTimeout(500);
  const ut = await page.evaluate(PLOCK);
  await page.close();
  if (fel.length) throw new Error(sida + ": " + fel.join("; "));
  return kanoniskt(ut);
}

/* Skriv om facit för sidan; ger "=   " om det var oförändrat. */
function skrivOm(sida, text) {
  const fil = facitfil(sida);
  const fanns = fs.existsSync(fil) && fs.readFileSync(fil, "utf-8") === text;
  fs.writeFileSync(fil, text);
  console.log((fanns ? "=   " : "nytt ") + sida);
}

/* Jämför sidan med sitt facit och skriv ut utfallet; ger 1 om den
   avviker eller saknar facit, annars 0. */
function jamfor(sida, fick) {
  const fil = facitfil(sida);
  if (!fs.existsSync(fil)) {
    console.log("SAKNAS " + sida + " – inget facit; kör med --skriv-om");
    return 1;
  }
  const diff = skillnader(JSON.parse(fs.readFileSync(fil, "utf-8")), fick, "", []);
  if (!diff.length) {
    console.log("ok  " + sida);
    return 0;
  }
  console.log("SKILJER " + sida);
  diff.forEach(function (d) { console.log("     " + d); });
  return 1;
}

async function korAlla(browser, bas) {
  let avvikande = 0;
  for (const sida of SIDOR) {
    const fick = await plocka(browser, bas, sida);
    if (SKRIV_OM) skrivOm(sida, JSON.stringify(fick, null, 1) + "\n");
    else avvikande += jamfor(sida, fick);
  }
  return avvikande;
}

function slutrad(avvikande) {
  if (SKRIV_OM) {
    console.log("\nFacit omskrivet för " + SIDOR.length + " sidlägen. Granska diffen.");
    return;
  }
  if (avvikande) {
    console.error("\n" + avvikande + " sidlägen skiljer sig från facit.");
    console.error("Är skillnaden avsedd: node scripts/facit_webbplats.js --skriv-om");
    process.exit(1);
  }
  console.log("\nAlla " + SIDOR.length + " sidlägen stämmer med facit.");
}

(async function () {
  const server = await startaServer();
  const bas = "http://127.0.0.1:" + server.address().port;
  const exe = process.env.CHROMIUM_BIN;
  const browser = await chromium.launch(exe ? { executablePath: exe } : {});
  fs.mkdirSync(FACIT, { recursive: true });
  const avvikande = await korAlla(browser, bas);
  await browser.close();
  server.close();
  slutrad(avvikande);
})();
