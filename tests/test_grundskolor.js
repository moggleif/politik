/* Enhetstest av grundskolesidans urval (#134): skolornas linjer och
   kopplingar, rangordningen i "Kort sagt" och de exakta behörigheterna.
   Sidans filer körs i en sandlåda med påhittade skolor där facit går att
   räkna för hand: en skola som saknar ett år och ett dolt värde (färre än
   tio elever).

   Körs:  node --test tests/*.js */

"use strict";

const test = require("node:test");
const assert = require("node:assert");
const fs = require("node:fs");
const path = require("node:path");
const vm = require("node:vm");

const FILER = ["gemensam-farger.js", "gemensam-tal.js", "gemensam-diagram.js",
  "gemensam-axlar.js", "gemensam-sida.js", "grundskolor-grund.js",
  "grundskolor-serier.js", "grundskolor-skolval.js", "grundskolor-trend.js",
  "grundskolor-senaste.js", "grundskolor-kortsagt.js"];

const v = (merit, yrkes, mark = null) => ({ antal: 30,
  meritvarde: { v: merit, mark: null }, behorigYrkes: { v: yrkes, mark } });

/* Alpha har båda åren. Beta saknar 2025 helt. Gamma har meritvärdet
   dolt 2025 och behörigheten ≈100. Delta gick upp i Alpha efter 2024. */
const SKOLOR = [
  { id: "alpha", namn: "Alpha", aktuell: true, forstaAr: 2025, sistaAr: 2025,
    foregangare: [{ id: "delta" }], varden: { 2025: v(240, 90) } },
  { id: "beta", namn: "Beta", aktuell: true, forstaAr: 2024, sistaAr: 2024,
    foregangare: [], varden: { 2024: v(220, 85) } },
  { id: "gamma", namn: "Gamma", aktuell: true, forstaAr: 2024, sistaAr: 2025,
    foregangare: [], varden: { 2024: v(230, 99),
      2025: { antal: 8, meritvarde: { v: null, mark: "dolt" },
        behorigYrkes: { v: 99, mark: "ca100" } } } },
  { id: "delta", namn: "Delta", aktuell: false, forstaAr: 2024, sistaAr: 2024,
    foregangare: [], varden: { 2024: v(210, 80) } },
];

function sida() {
  const sandlada = {
    document: { readyState: "complete", getElementById: () => ({ value: "" }) },
    Chart: { defaults: { font: {}, plugins: { tooltip: {} } } },
    Intl, Date, console,
  };
  sandlada.window = sandlada;
  vm.createContext(sandlada);
  for (const f of FILER) {
    vm.runInContext(fs.readFileSync(path.join(__dirname, "..", "docs", f), "utf8"),
      sandlada, { filename: f });
  }
  const S = sandlada.SKOLSIDA;
  S.lage.data = { ar: [2024, 2025], lasar: {}, skolor: SKOLOR, snitt: [] };
  SKOLOR.forEach((s, i) => { S.lage.skola[s.id] = s; S.lage.stilnr[s.id] = i; });
  return S;
}

const MERIT = { falt: "meritvarde", andel: false };

test("linjerna: ett år utan rad och ett dolt värde blir luckor, aldrig noll", () => {
  const serier = sida().skolserier(SKOLOR, MERIT);
  const per = Object.fromEntries(serier.map((s) => [s.skolId, [...s.data]]));
  assert.deepEqual(per.beta, [220, null]);
  assert.deepEqual(per.gamma, [230, null]);
  assert.deepEqual(serier.map((s) => s.skolId), ["alpha", "gamma", "beta", "delta"]);
});

test("kopplingen: bara när föregångaren visas och båda ändarna har värde", () => {
  const S = sida();
  const k = S.kopplingar(SKOLOR, MERIT);
  assert.equal(k.length, 1);
  assert.deepEqual([...k[0].data], [210, 240]);
  assert.equal(S.kopplingar(SKOLOR.filter((s) => s.id !== "delta"), MERIT).length, 0);
});

test("rangordningen: skolor utan rad eller med dolt värde står inte med", () => {
  const S = sida();
  assert.deepEqual(S.rangordnade(SKOLOR, 2025, "meritvarde").map((s) => s.id), ["alpha"]);
  assert.deepEqual(S.rangordnade(SKOLOR, 2024, "meritvarde").map((s) => s.id),
    ["gamma", "beta", "delta"]);
});

test("behörigheten: ≈100 räknas inte som exakt, upphörda med efterträdare kopplas", () => {
  const S = sida();
  assert.deepEqual(S.exaktaBehoriga(SKOLOR, 2025).map((s) => s.id), ["alpha"]);
  assert.deepEqual(S.kopplade(SKOLOR.filter((s) => !s.aktuell)).map((s) => s.id), ["delta"]);
});
