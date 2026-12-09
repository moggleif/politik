/* Enhetstest av K.datumSv i docs/gemensam-tal.js (#118): datumet i löpande
   text, med och utan år, med förkortad månad och veckodag, och ett datum
   som saknas. Facit är skrivet för hand.

   Körs:  node --test tests/*.js */

"use strict";

const test = require("node:test");
const assert = require("node:assert");
const fs = require("node:fs");
const path = require("node:path");
const vm = require("node:vm");

function laddaKis() {
  const sandlada = {
    document: { readyState: "complete", querySelector() { return null; },
                querySelectorAll() { return []; }, addEventListener() {} },
    Intl, Date, console,
  };
  sandlada.window = sandlada;
  vm.createContext(sandlada);
  const kalla = fs.readFileSync(path.join(__dirname, "..", "docs", "gemensam-tal.js"), "utf8");
  vm.runInContext(kalla, sandlada, { filename: "gemensam-tal.js" });
  return sandlada.KIS;
}

const K = laddaKis();

const MANADER = ["januari", "februari", "mars", "april", "maj", "juni", "juli",
                 "augusti", "september", "oktober", "november", "december"];
const KORTA = ["jan", "feb", "mars", "april", "maj", "juni", "juli",
               "aug", "sep", "okt", "nov", "dec"];

test("varje månad, med år och utan inledande nolla i dagen", () => {
  MANADER.forEach((namn, i) => {
    const mm = String(i + 1).padStart(2, "0");
    assert.equal(K.datumSv(`2026-${mm}-05`), `5 ${namn} 2026`);
  });
});

test("förkortad månad utan år, som på förtidsröstningssidan", () => {
  KORTA.forEach((namn, i) => {
    const mm = String(i + 1).padStart(2, "0");
    assert.equal(K.datumSv(`2026-${mm}-17`, { kort: true, utanAr: true }), `17 ${namn}`);
  });
  assert.equal(K.datumSv("2026-09-13", { kort: true }), "13 sep 2026");
});

test("veckodagen sätts framför", () => {
  assert.equal(K.datumSv("2026-09-14", { kort: true, utanAr: true, veckodag: "mån" }), "mån 14 sep");
});

test("ett datum som saknas", () => {
  assert.equal(K.datumSv(null), "");
  assert.equal(K.datumSv("", { saknas: "datum saknas" }), "datum saknas");
  assert.equal(K.datumSv(undefined, { saknas: "datum saknas" }), "datum saknas");
});
