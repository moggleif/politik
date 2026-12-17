/* Tillgänglighetskontroll av den färdiga webbplatsen. Tre kontroller per
   sida, alla i riktig webbläsare:

     1. axe-core mot WCAG 2.1 A och AA – de regelbrott ett verktyg kan
        avgöra maskinellt (kontrast, namn på kontroller, landmärken …).
     2. Tangentbordsnavigation: varje interaktiv kontroll ska gå att nå
        med tabb, och den ska synas när den får fokus.
     3. Smal skärm (360 px): sidan själv får inte kunna rullas i sidled –
        breda tabeller ska rulla i sin egen behållare i stället.

   Körs:  node scripts/tillganglighet.js
   Kräver playwright och axe-core. CHROMIUM_BIN pekar ut egen binär. */

"use strict";

const fs = require("fs");
const { chromium } = require("playwright");
const { startaServer } = require("./testserver");
const { stubbaGoatcounter, rapportera } = require("./smoke_stod");

const AXE = require.resolve("axe-core/axe.min.js");

const SIDOR = [
  "index.html", "befolkningsprognos.html", "gymnasiealdern.html",
  "barn-och-unga.html", "varberg-befolkningsprognos.html",
  "varberg-gymnasiealdern.html", "varberg-barn-och-unga.html",
  "amnesbetyg.html", "grundskolor.html", "enkater.html", "kostnad-per-elev.html",
  "resurser-till-skolan.html",
  "nian-till-gymnasiet.html",
  "platser.html", "meritvarden.html", "slutbetyg.html", "kursbetyg.html",
  "antagning-till-examen.html",
  "fortidsrostning.html", "valresultat.html", "fullmaktige.html", "efter-valet.html", "efter-regionvalet.html", "rodalinjer.html", "feriejobb.html", "metod.html",
];

const WCAG = ["wcag2a", "wcag2aa", "wcag21a", "wcag21aa"];

/* 1. axe-core. Sidornas CSP tillåter inga inline-skript, så koden körs
   via evaluate (som går utanför sidans skriptkontext) i stället för att
   injiceras som ett script-element. */
async function granskaAxe(page) {
  await page.evaluate(fs.readFileSync(AXE, "utf-8"));
  const axeSvar = await page.evaluate(function (taggar) {
    return window.axe.run(document, { runOnly: { type: "tag", values: taggar } });
  }, WCAG);
  return axeSvar.violations.map(function (v) {
    return "axe " + v.id + " (" + v.impact + "): " + v.help +
      " [" + v.nodes.length + " element, t.ex. " +
      (v.nodes[0] ? v.nodes[0].target.join(" ") : "?") + "]";
  });
}

/* ---------- 2. Tangentbordsnavigation ----------
   Nås varje synlig kontroll, och syns fokus? */

/* Körs i sidan: de synliga kontrollerna som ännu inte fått fokus.
   Innehållet i en hopfälld <details> ska inte gå att tabba till – bara
   dess <summary> – och räknas därför inte med. */
function synligaKontroller() {
  const val = "a[href], button, select, summary, [tabindex]:not([tabindex='-1'])";
  return Array.from(document.querySelectorAll(val)).filter(function (e) {
    if (e.offsetParent === null || e.dataset.tabbad) return false;
    const d = e.closest("details");
    return !d || d.open || e.tagName === "SUMMARY";
  });
}

/* Körs i sidan: de första kontrollerna, som tagg och text. */
function beskrivKontroller(kontroller) {
  return kontroller.slice(0, 3).map(function (e) {
    return e.tagName + " \"" + (e.textContent || "").trim().slice(0, 30) + "\"";
  });
}

const KONTROLLER = "(" + synligaKontroller + ")()";
const MISSADE = "(" + beskrivKontroller + ")(" + KONTROLLER + ")";

/* Körs i sidan: märk elementet som har fokus; ger true om det är nytt
   och saknar synlig fokusmarkering. Att räkna dem i en mängd av
   beskrivningar duger inte: två kolumnrubriker med samma text är olika
   element men skulle få samma nyckel. */
function marktUtanFokusmarkering() {
  const a = document.activeElement;
  if (!a || a === document.body) return false;
  if (a.dataset.tabbad) return false;          // redan räknad
  a.dataset.tabbad = "1";
  const st = getComputedStyle(a);
  /* Fokus ska markeras med kontur eller skugga – inte enbart färg. */
  const synligt = (st.outlineStyle !== "none" && parseFloat(st.outlineWidth) > 0)
    || st.boxShadow !== "none";
  return !synligt;
}

/* Tabba igenom sidan; ger hur många kontroller som fick fokus utan
   synlig markering. */
async function tabbaIgenom(page, interaktiva) {
  let utanSynligFokus = 0;
  for (let i = 0; i < interaktiva * 2 + 20; i++) {
    await page.keyboard.press("Tab");
    if (await page.evaluate(marktUtanFokusmarkering)) utanSynligFokus++;
  }
  return utanSynligFokus;
}

function bedomTangentbord(t) {
  const fel = [];
  if (t.interaktiva && t.nadda < t.interaktiva) {
    fel.push("tangentbord: nådde " + t.nadda + " av " + t.interaktiva +
      " synliga kontroller med tabb; t.ex. missades " + t.missade.join("; "));
  }
  if (t.utanSynligFokus) {
    fel.push("tangentbord: " + t.utanSynligFokus + " kontroller saknar synlig fokusmarkering");
  }
  return fel;
}

async function granskaTangentbord(page) {
  const interaktiva = await page.evaluate(KONTROLLER + ".length");
  const utanSynligFokus = await tabbaIgenom(page, interaktiva);
  const nadda = await page.evaluate(function () {
    return document.querySelectorAll("[data-tabbad]").length;
  });
  const missade = await page.evaluate(MISSADE);
  return bedomTangentbord({ interaktiva, utanSynligFokus, nadda, missade });
}

/* ---------- 3. Smal skärm ----------
   Sidan får inte rulla i sidled. */

function bedomBredd(bredd) {
  if (bredd.dokument <= bredd.fonster + 1) return [];
  return ["smal skärm: sidan rullar i sidled (" + bredd.dokument +
    " px innehåll i " + bredd.fonster + " px fönster)"];
}

async function granskaSmalSkarm(page) {
  await page.setViewportSize({ width: 360, height: 740 });
  await page.waitForTimeout(300);
  return bedomBredd(await page.evaluate(function () {
    return {
      dokument: document.documentElement.scrollWidth,
      fonster: document.documentElement.clientWidth,
    };
  }));
}

async function granska(browser, bas, sida) {
  const page = await browser.newPage({ viewport: { width: 1280, height: 900 } });
  await stubbaGoatcounter(page);
  await page.goto(bas + "/" + sida, { waitUntil: "networkidle" });
  await page.waitForTimeout(400);
  const fel = (await granskaAxe(page)).concat(await granskaTangentbord(page), await granskaSmalSkarm(page));
  await page.close();
  return fel;
}

(async function () {
  const server = await startaServer("docs");
  const bas = "http://127.0.0.1:" + server.address().port;
  const exe = process.env.CHROMIUM_BIN;
  const browser = await chromium.launch(exe ? { executablePath: exe } : {});
  let antalFel = 0;
  for (const sida of SIDOR) antalFel += rapportera(sida, await granska(browser, bas, sida));
  await browser.close();
  server.close();
  if (antalFel) {
    console.error("\n" + antalFel + " tillgänglighetsproblem.");
    process.exit(1);
  }
  console.log("\nInga tillgänglighetsproblem hittade.");
})();
