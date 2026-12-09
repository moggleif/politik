/* Enhetstest av platssidans urval (#129): programmen och de övriga
   utbildningarna, summorna, förändringarna och skillnaden mellan beslut
   och utfall. Sidans filer körs i en sandlåda med en påhittad datafil där
   facit går att räkna för hand, och med och utan elevstatistiken.

   Körs:  node --test tests/*.js */

"use strict";

const test = require("node:test");
const assert = require("node:assert");
const fs = require("node:fs");
const path = require("node:path");
const vm = require("node:vm");

const FILER = ["gemensam-farger.js", "gemensam-tal.js", "gemensam-diagram.js",
  "gemensam-axlar.js", "platser-grund.js", "platser-byggstenar.js",
  "platser-program.js", "platser-borjade.js", "platser-total.js",
  "platser-skillnad.js", "platser-kortsagt.js"];

function program(namn, typ, { platser, borjade, skillnad = {} }) {
  const varden = {};
  Object.entries(platser).forEach(([ar, p]) => {
    varden[ar] = { platser: p, skillnad: skillnad[ar] ?? null,
      borjade: borjade[ar] ?? null };
  });
  return { namn, typ, varden, borjade, inriktningar: [] };
}

/* Natur ökar från 60 till 64 platser, Bygg minskar från 30 till 24 och
   Lärling är ingen programutbildning. Eleverna finns 2023 och 2024. */
function data(medElever = true) {
  return {
    ar: [2024, 2025],
    program: [
      program("Natur", "hogskoleforberedande", { platser: { 2024: 60, 2025: 64 },
        borjade: { 2023: 58, 2024: 63 }, skillnad: { 2024: 3 } }),
      program("Bygg", "yrkesprogram", { platser: { 2024: 30, 2025: 24 },
        borjade: { 2023: 28, 2024: 25 }, skillnad: { 2024: -5 } }),
      program("Lärling", "okant", { platser: { 2024: 10 }, borjade: {} }),
    ],
    sammanfattning: [
      { ar: 2024, platser: 90, antalProgram: 2,
        jamforelse: { platser: 90, borjade: 88, skillnad: -2, antalProgram: 2 } },
      { ar: 2025, platser: 88, antalProgram: 2, jamforelse: null },
    ],
    borjade: medElever ? { ar: [2023, 2024], kallor: [] } : null,
    kallor: [],
  };
}

function sida(d) {
  const ritade = [];
  const sandlada = {
    document: { readyState: "complete",
      getElementById: (id) => { ritade.push(id); return {}; } },
    Chart: { defaults: { font: {}, plugins: { tooltip: {} } } },
    Intl, Date, console,
  };
  sandlada.window = sandlada;
  vm.createContext(sandlada);
  for (const f of FILER) {
    vm.runInContext(fs.readFileSync(path.join(__dirname, "..", "docs", f), "utf8"),
      sandlada, { filename: f });
  }
  sandlada.PLATSSIDA.lage.data = d;
  return { S: sandlada.PLATSSIDA, ritade };
}

const namn = (lista) => lista.map((p) => p.namn);

test("programmen och de övriga utbildningarna skiljs åt", () => {
  const { S } = sida(data());
  assert.deepEqual(namn(S.programmen()), ["Natur", "Bygg"]);
  assert.deepEqual(namn(S.ovriga()), ["Lärling"]);
});

test("platserna: förändringen första till sista läsåret, störst ökning först", () => {
  const { S } = sida(data());
  assert.deepEqual(S.platsforandringar().map((r) => [r.namn, r.diff]),
    [["Natur", 4], ["Bygg", -6]]);
  assert.deepEqual([...S.platserPerAr([2024, 2025, 2026])], [90, 88, null]);
});

test("eleverna: summan och förändringen, null för ett år utan elever", () => {
  const { S } = sida(data());
  assert.equal(S.borjadeSumma("2024"), 88);
  assert.equal(S.borjadeSumma("2030"), null);
  assert.deepEqual(S.elevforandringar([2023, 2024]).map((r) => [r.namn, r.diff]),
    [["Natur", 5], ["Bygg", -3]]);
});

test("skillnaden: bara år och program med båda talen, störst plus först", () => {
  const { S } = sida(data());
  assert.deepEqual([...S.skillnadsar()], [2024]);
  const rader = S.skillnadsrader("2024");
  assert.deepEqual(rader.map((r) => [r.namn, r.skillnad]), [["Natur", 3], ["Bygg", -5]]);
  const f = S.fordelning(rader);
  assert.deepEqual([f.over, f.under, f.lika, f.storst.namn], [1, 1, 0, "Bygg"]);
});

test("störst rörelse: programmet med störst spann i platser", () => {
  const { S } = sida(data());
  assert.deepEqual({ ...S.rorligast() }, { namn: "Bygg", spann: 6 });
});

test("utan elevstatistik hoppas elevavsnitten över i stället för att ritas tomma", () => {
  const { S, ritade } = sida(data(false));
  assert.equal(S.elevar(), null);
  S.ritaBorjade();
  S.ritaBorjadeTotal();
  assert.deepEqual(ritade, []);
});
