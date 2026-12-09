/* Enhetstest av meritvärdessidans pekruta och utveckling (#126). Sidans
   filer körs i en sandlåda med en påhittad datafil där facit går att
   räkna för hand; dokumentet är en attrapp som minns vad som skrivits.

   Körs:  node --test tests/*.js */

"use strict";

const test = require("node:test");
const assert = require("node:assert");
const fs = require("node:fs");
const path = require("node:path");
const vm = require("node:vm");

const FILER = ["gemensam-farger.js", "gemensam-tal.js", "gemensam-diagram.js",
  "gemensam-axlar.js", "merit-grund.js", "merit-utvecklingstext.js",
  "merit-utveckling.js", "merit-rangordning.js"];

/* Natur har värden båda åren och har bytt namn, Bygg bara det första. */
const DATA = {
  ar: [2024, 2025],
  program: [
    { namn: "Natur", etikett: "Natur", tidigareNamn: [], skolor: ["Aranäs"],
      varden: { 2024: { medel: 250, antal: 2, skola: "Aranäs", namn: "Naturvetenskap" },
        2025: { medel: 260, antal: 2, skola: "Aranäs" } },
      inriktningar: [{ namn: "Natur och samhälle", tidigareNamn: ["Samhälle"],
        varden: { 2024: { medel: 240, antal: 1, skola: "Aranäs", daNamn: ["Samhälle"] },
          2025: { medel: 255, antal: 1, skola: "Aranäs" } } }] },
    { namn: "Bygg", etikett: "Bygg", tidigareNamn: [], skolor: ["Elof"],
      varden: { 2024: { medel: 180, antal: 1, skola: "Elof" } }, inriktningar: [] },
  ],
};

function sida() {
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
  sandlada.MERITSIDA.lage.data = DATA;
  return { S: sandlada.MERITSIDA, element };
}

function stapel(v, u = {}) {
  return { v: { medel: 210.5, namn: null, poang: null, kod: null, utanPlatser: null, ...v },
    u: { inriktning: "", inriktningNu: "", skola: "Aranäsgymnasiet",
      typ: "yrkesprogram", ...u } };
}

test("pekrutan: alla behöriga antagna", () => {
  const { S } = sida();
  assert.deepEqual([...S.pekrutaRader(stapel({ kod: "1" }))],
    ["Medelmeritvärde: 210,5", "Alla behöriga sökande antogs", "Aranäsgymnasiet",
      "Yrkesprogram"]);
});

test("pekrutan: inga platser kvar, med sist antagnas poäng", () => {
  const { S } = sida();
  assert.deepEqual([...S.pekrutaRader(stapel({ poang: 185, utanPlatser: true }))],
    ["Medelmeritvärde: 210,5", "Sist antagna elev: 185,0", "Inga lediga platser kvar",
      "Aranäsgymnasiet", "Yrkesprogram"]);
});

test("pekrutan: lediga platser kvar", () => {
  const { S } = sida();
  const rader = S.pekrutaRader(stapel({ utanPlatser: false }));
  assert.equal(rader[1], "Lediga platser fanns kvar");
});

test("pekrutan: en utbildning som bytt namn får både det gamla och det nya", () => {
  const { S } = sida();
  const rader = S.pekrutaRader(stapel({ namn: "Samhälle" },
    { inriktning: "Samhälle", inriktningNu: "Natur och samhälle",
      typ: "hogskoleforberedande" }));
  assert.deepEqual([...rader], ["Medelmeritvärde: 210,5", "Hette då Samhälle",
    "Heter i dag Natur och samhälle", "Aranäsgymnasiet", "Högskoleförberedande program"]);
});

test("utvecklingen: ett år utan värde blir en lucka och årets namn följer med", () => {
  const { S } = sida();
  const [natur, bygg] = S.serierUtveckling("");
  assert.deepEqual([...bygg.varden], [180, null]);
  assert.deepEqual([...natur.aretsnamn], ["Naturvetenskap", null]);
  const [inriktning] = S.serierUtveckling("Natur");
  assert.deepEqual([...inriktning.aretsnamn], ["Samhälle", null]);
  assert.deepEqual([...S.serierUtveckling("Finns inte")], []);
});

test("slutsatsen jämför bara serier med värde både första och sista året", () => {
  const { S, element } = sida();
  S.ritaSlutsatsUtveckling(S.serierUtveckling(""), "");
  const html = element["slutsats-utveckling"].innerHTML;
  assert.match(html, /hade Natur högst ovägt inriktningssnitt \(260,0\)\.<\/p>/);
  assert.match(html, /Det enda programmet som har värden både 2024 och 2025 har <strong>högre<\/strong>/);
  assert.doesNotMatch(html, /Störst/);
});
