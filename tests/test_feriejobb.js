/* Enhetstest av sidan Feriejobb (#136): år där källorna säger olika
   ("403 eller 422"), medelvärdets decimaler, luckor som inte blir noll,
   sommarjobbens celler, talets plats vid punkten och Kort sagt. Sidans
   filer körs i en sandlåda med påhittade tal där facit går att räkna
   för hand.

   Körs:  node --test tests/*.js */

"use strict";

const test = require("node:test");
const assert = require("node:assert");
const fs = require("node:fs");
const path = require("node:path");
const vm = require("node:vm");

const FILER = ["gemensam-farger.js", "gemensam-tal.js", "gemensam-diagram.js",
  "feriejobb-grund.js", "feriejobb-diagram.js", "feriejobb-tabeller.js",
  "feriejobb-sommarjobb.js", "feriejobb-text.js"];

function sida() {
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
  return sandlada.FERIESIDA;
}

const S = sida();

function ett(v, kalla) {
  return { lag: v, hog: v, olika: false, uppgifter: [{ varde: v, kallor: [kalla] }] };
}

function olika(a, b) {
  return { lag: a, hog: b, olika: true,
    uppgifter: [{ varde: a, kallor: [1] }, { varde: b, kallor: [2] }] };
}

function data() {
  return {
    ar: [2022, 2023, 2024],
    matt: [{ id: "sokande", namn: "Sökande" }, { id: "tillsatta", namn: "Tillsatta jobb" }],
    varden: {
      sokande: { 2022: olika(403, 422), 2023: ett(500, 3), 2024: null },
      tillsatta: { 2022: ett(300, 1), 2023: ett(350, 3), 2024: ett(0, 4) }
    },
    arskullar: { varden: { feriejobb: { 2022: 1000, 2023: 1100, 2024: null } } },
    sommarjobb: { ar: [2023, 2024], varden: { "17-aringar": { 2023: { varde: 25 }, 2024: null } } }
  };
}

S.data = data();

test("ett år där källorna säger olika visar båda talen, inte ett av dem", function () {
  assert.strictEqual(S.talet(S.varde("sokande", 2022)), "403 eller 422");
  assert.match(S.talMedKallor(S.varde("sokande", 2022)), /403 .*\[1\].* eller .*422 .*\[2\]/);
  assert.deepStrictEqual(Array.from(S.arMedOlika("sokande")), [2022]);
});

test("ett år utan uppgift är en lucka, inte en nolla", function () {
  assert.strictEqual(S.talMedKallor(null), "&ndash;");
  assert.strictEqual(S.arskullCell(null), "<td>&ndash;</td>");
  assert.strictEqual(S.arskullCell(0), "<td>0</td>");
  assert.strictEqual(S.senasteAr("sokande"), 2023);
});

test("medelvärdet får så många decimaler som källan gav", function () {
  assert.strictEqual(S.medel(4), "4");
  assert.strictEqual(S.medel(4.25), "4,25");
});

test("uppräkningen binds ihop med och", function () {
  assert.strictEqual(S.upprakning(["a"]), "a");
  assert.strictEqual(S.upprakning(["a", "b", "c"]), "a, b och c");
});

test("sommarjobbets cell: beställda, tillgängliga och lucka", function () {
  assert.strictEqual(S.sommarCell(null), "<td>&ndash;</td>");
  const html = S.sommarCell({ varde: 20, behov: 30, kalla: 5, tillganglighet: 4, anmarkning: "a<b" });
  assert.match(html, /^<td>20 av 30 beställda <a class="fotnot"/);
  assert.match(html, /och omkring 4 som bara anmält sig tillgängliga/);
  assert.match(html, /a&lt;b/);
  assert.doesNotMatch(S.sommarCell({ varde: 0, behov: null, kalla: 5, tillganglighet: null }), /beställda|tillgängliga/);
});

test("talet hamnar ovanför, under eller till höger om punkten", function () {
  const rit = { fillText: function (t, x, y) { this.pos = [x, y]; } };
  S.skrivTal(rit, "5", { x: 100, y: 50 }, "over");
  assert.deepStrictEqual([rit.textBaseline, rit.pos], ["bottom", [100, 42]]);
  S.skrivTal(rit, "5", { x: 100, y: 50 }, "under");
  assert.deepStrictEqual([rit.textBaseline, rit.pos], ["top", [100, 58]]);
  S.skrivTal(rit, "5", { x: 100, y: 50 }, "hoger");
  assert.deepStrictEqual([rit.textAlign, rit.pos], ["left", [109, 50]]);
});

test("Kort sagt: senaste året med sökande, nyare tillsatta, olika tal och årskullen", function () {
  const p = Array.from(S.kortSagtPunkter());
  assert.strictEqual(p[0], "2023 sökte <strong>500</strong> ungdomar ett feriejobb, och <strong>350</strong> fick ett.");
  assert.match(p[1], /^2024 tillsattes <strong>0<\/strong> feriejobb/);
  assert.strictEqual(p[2], "Flest feriejobb: <strong>350</strong> år 2023.");
  assert.strictEqual(p[3], "Handlingarna anger olika tal för sökande 2022. Båda talen visas, se osäkerheterna längre ned.");
  assert.match(p[4], /sommaren 2023 fanns <strong>1\s100<\/strong>/);
  assert.match(p[5], /<strong>25<\/strong> 17-åringar för sommaren 2023/);
});
