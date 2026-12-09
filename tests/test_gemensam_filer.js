/* Varje sida laddar de gemensam-*.js som dess skript behöver (#121).

   De delade byggstenarna ligger i flera filer, och sidorna räknar upp
   dem för hand i sina <script>-rader. Det här testet läser varje sida,
   kör dess gemensam-filer i en sandlåda och prövar att allt sidans egna
   skript hämtar ur window.KIS finns där. Glöms en fil faller testet i
   stället för att sidan går sönder i webbläsaren.

   Körs:  node --test tests/*.js */

"use strict";

const test = require("node:test");
const assert = require("node:assert");
const fs = require("node:fs");
const path = require("node:path");
const vm = require("node:vm");

const DOCS = path.join(__dirname, "..", "docs");
const ORDNING = ["farger", "tal", "diagram", "axlar", "tabell", "adress", "sida"];

function skripten(html) {
  return [...html.matchAll(/<script src="([^"/]+\.js)"/g)].map((m) => m[1]);
}

function laddaKis(filer) {
  const sandlada = {
    document: { readyState: "loading", addEventListener() {} },
    Chart: { defaults: { font: {}, plugins: { tooltip: {} } } },
    Intl, Date, console,
  };
  sandlada.window = sandlada;
  vm.createContext(sandlada);
  filer.forEach((fil) => {
    vm.runInContext(fs.readFileSync(path.join(DOCS, fil), "utf8"), sandlada, { filename: fil });
  });
  return sandlada.KIS || {};
}

/* Namn som ett sidskript självt lägger på K, som kohort.js åt prognos.js. */
const SIDORNAS_EGNA = new Set(fs.readdirSync(DOCS)
  .filter((f) => f.endsWith(".js") && !f.startsWith("gemensam-"))
  .flatMap((f) => [...fs.readFileSync(path.join(DOCS, f), "utf8")
    .matchAll(/\bK\.(\w+)\s*=[^=]/g)].map((m) => m[1])));

/* Namnen sidans skript läser ur K, utom dem sidskripten själva lägger dit. */
function lasta(kalla) {
  const alla = [...kalla.matchAll(/\bK(?:IS)?\.(\w+)/g)].map((m) => m[1]);
  return [...new Set(alla)].filter((namn) => !SIDORNAS_EGNA.has(namn));
}

const SIDOR = fs.readdirSync(DOCS).filter((f) => f.endsWith(".html"));

for (const sida of SIDOR) {
  const filer = skripten(fs.readFileSync(path.join(DOCS, sida), "utf8"));
  const gemensamma = filer.filter((f) => f.startsWith("gemensam-"));
  const egna = filer.filter((f) => !f.startsWith("gemensam-") && f !== "chart.umd.js");
  const kalla = egna.map((f) => fs.readFileSync(path.join(DOCS, f), "utf8")).join("\n");

  test(`${sida}: allt sidskripten läser ur K är inläst`, () => {
    const K = laddaKis(gemensamma);
    const saknas = lasta(kalla).filter((namn) => !(namn in K));
    assert.deepEqual(saknas, []);
  });

  test(`${sida}: gemensam-filerna i ordning, med det de själva bygger på`, () => {
    const delar = gemensamma.map((f) => f.slice("gemensam-".length, -".js".length));
    assert.deepEqual(delar, ORDNING.filter((d) => delar.includes(d)));
    if (delar.length) assert.ok(delar.includes("tal"), "gemensam-tal.js saknas");
    const ritar = filer.includes("chart.umd.js");
    assert.equal(delar.includes("diagram"), ritar, "diagrammen och chart.umd.js hör ihop");
    if (delar.includes("diagram") || delar.includes("axlar")) assert.ok(delar.includes("farger"));
    if (delar.includes("sida")) assert.ok(delar.includes("tabell"), "uppstarten utan tabellverktyg");
  });
}
