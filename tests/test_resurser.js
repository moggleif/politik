/* Enhetstest av resurssidans urval (#133): referensjämförelsens år, det
   största avståndet mellan budget- och barnandelen, noten om rikets
   saknade år och den delade tabellen med ett år per rad (K.arstabell). Sidans filer körs i en
   sandlåda med påhittade tal där facit går att räkna för hand.

   Körs:  node --test tests/*.js */

"use strict";

const test = require("node:test");
const assert = require("node:assert");
const fs = require("node:fs");
const path = require("node:path");
const vm = require("node:vm");

const FILER = ["gemensam-farger.js", "gemensam-tal.js", "gemensam-diagram.js",
  "gemensam-axlar.js", "gemensam-sida.js", "resurser-grund.js", "resurser-avvikelse.js",
  "resurser-referens.js", "resurser-andel.js", "resurser-demografi.js",
  "resurser-bnp.js"];

function sida(data) {
  const element = {};
  const sandlada = {
    document: { readyState: "complete",
      getElementById: (id) => (element[id] = element[id] || {}) },
    Chart: { defaults: { font: {}, plugins: { tooltip: {} } } },
    Intl, Date, console,
  };
  sandlada.window = sandlada;
  vm.createContext(sandlada);
  for (const f of FILER) {
    vm.runInContext(fs.readFileSync(path.join(__dirname, "..", "docs", f), "utf8"),
      sandlada, { filename: f });
  }
  sandlada.RESURSSIDA.lage.data = data;
  return { S: sandlada.RESURSSIDA, K: sandlada.KIS, element };
}

const serie = (nyckel, varden) => ({ nyckel, omraden: { 1384: { varden } } });

test("referensen: bara bygget prövade år, inget urval utan någon serie", () => {
  const data = { serier: [serie("faktisk", { 2020: 100 }), serie("referens", { 2020: 90 })],
    referensJamforelse: { ar: [2020], utelamnade: [2018] } };
  const R = sida(data).S.referensurval(data);
  assert.deepEqual([...R.ar], [2020]);
  assert.deepEqual([...R.utelamnade], [2018]);
  const utan = { serier: [serie("faktisk", { 2020: 100 })] };
  assert.equal(sida(utan).S.referensurval(utan), null);
});

test("demografin: största avståndet över perioden, år utan ena indexet hoppas över", () => {
  const { S } = sida({ serier: [] });
  const gap = S.storstaGap({ ar: [2015, 2016, 2017, 2018],
    budgetandel: { 2015: 100, 2016: 96, 2017: 99, 2018: 101 },
    barnandel: { 2015: 100, 2016: 100, 2018: 101 } });
  assert.deepEqual({ ...gap }, { gap: -4, ar: 2016 });
});

test("andelen av BNP: saknade år räknas upp i noten, inga saknade ger ingen not", () => {
  const { S } = sida({ serier: [] });
  assert.equal(S.luckornot([2018, 2019, 2020]), "");
  assert.match(S.luckornot([2016, 2018, 2021]),
    /^Kolada saknar rikstal för 2017, 2019 och 2020\. /);
  assert.deepEqual([...S.bnpAr({ 2020: {}, 2018: {} })], [2018, 2020]);
  assert.deepEqual([...S.bnpAr(null)], []);
});

test("tabellen: en rad per år med cellerna i ordning", () => {
  const { K, element } = sida({ serier: [] });
  K.arstabell("t", ["A", "B"], [2020], (a) => [a + 1, "x"]);
  assert.equal(element.t.innerHTML,
    '<thead><tr><th scope="col">År</th><th scope="col">A</th><th scope="col">B</th>' +
    '</tr></thead><tbody><tr><th scope="row">2020</th><td>2021</td><td>x</td></tr></tbody>');
});
