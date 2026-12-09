/* Enhetstest av kostnadssidans urval (#133): åren som går att jämföra
   med riket, förändringen år för år, kostnadsslagens år och ordning och
   punkten om riket i "Kort sagt". Sidans filer körs i en sandlåda med
   påhittade tal där facit går att räkna för hand.

   Körs:  node --test tests/*.js */

"use strict";

const test = require("node:test");
const assert = require("node:assert");
const fs = require("node:fs");
const path = require("node:path");
const vm = require("node:vm");

const FILER = ["gemensam-farger.js", "gemensam-tal.js", "gemensam-diagram.js",
  "gemensam-axlar.js", "gemensam-sida.js", "kostnader-grund.js",
  "kostnader-fast.js", "kostnader-riket.js", "kostnader-forandring.js",
  "kostnader-slag.js", "kostnader-matt.js", "kostnader-kortsagt.js"];

function sida(data) {
  const sandlada = {
    document: { readyState: "complete", getElementById: () => ({}) },
    Chart: { defaults: { font: {}, plugins: { tooltip: {} } } },
    Intl, Date, console,
  };
  sandlada.window = sandlada;
  vm.createContext(sandlada);
  for (const f of FILER) {
    vm.runInContext(fs.readFileSync(path.join(__dirname, "..", "docs", f), "utf8"),
      sandlada, { filename: f });
  }
  sandlada.KOSTNADSSIDA.lage.data = data;
  return sandlada.KOSTNADSSIDA;
}

/* Kungsbacka 2018–2021. Riket finns först 2019, så 2018 går inte att
   jämföra; 2018 saknar också föregående år. */
const KB = { sistaAr: 2021, varden: {
  2018: { fast: 100, motRiket: null, forandring: null },
  2019: { fast: 104, motRiket: -2.0, forandring: 4.0 },
  2020: { fast: 102, motRiket: 1.5, forandring: -1.9 },
  2021: { fast: 102, motRiket: -0.5, forandring: 0 },
} };

test("riket: bara år med en jämförelse räknas", () => {
  const S = sida({});
  assert.deepEqual([...S.jamforbaraAr([2018, 2019, 2020, 2021], KB)], [2019, 2020, 2021]);
});

test("förändringen: första året saknar föregående år och står inte med", () => {
  const S = sida({});
  assert.deepEqual([...S.forandringsar(KB)], [2019, 2020, 2021]);
});

test("förändringen: största ökningen skrivs med tecken, ett år lägre räknas", () => {
  const S = sida({});
  const text = S.forandringsslutsats([2019, 2020, 2021], [4.0, -1.9, 0]);
  assert.match(text, /under <strong>1<\/strong> av dem/);
  assert.match(text, /kom 2019 \(<strong>\+4,0&nbsp;%/);
});

test("kostnadsslagen: alla år som något slag har, slagen störst först", () => {
  const S = sida({});
  const slag = [
    { etikett: "Lokaler", omraden: { 1384: { varden: { 2020: { fast: 20 } } } } },
    { etikett: "Undervisning", omraden: { 1384: { varden: { 2021: { fast: 60 } } } } },
    { etikett: "Måltider", omraden: { 1384: { varden: { 2021: { fast: 10 } } } } },
  ];
  assert.deepEqual([...S.slagensAr(slag)], [2020, 2021]);
  assert.deepEqual(S.slagSistaAret(slag, 2021).map((x) => x.etikett),
    ["Undervisning", "Måltider"]);
});

test("kort sagt: punkten om riket hoppas över utan riket eller jämförelse", () => {
  const S = sida({});
  assert.equal(S.punktMotRiket(KB, null), null);
  const utan = { sistaAr: 2018, varden: KB.varden };
  assert.equal(S.punktMotRiket(utan, {}), null);
  assert.match(S.punktMotRiket(KB, {}), /^Kungsbacka ligger <strong>0,5&nbsp;%<\/strong> under riket 2021\./);
});
