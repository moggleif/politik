/* Sandlådan som testerna av docs/gemensam-*.js laddar KIS i. */

"use strict";

const fs = require("node:fs");
const path = require("node:path");
const vm = require("node:vm");

/* gemensam-*.js är skrivna för webbläsaren och lägger till på window.KIS
   när de körs. Här körs de i en sandlåda med precis så mycket DOM som
   filerna rör vid när de läses in: readyState (så att uppstarten inte
   väntar på DOMContentLoaded) och de Chart.js-standarder som
   gemensam-diagram.js sätter. Tabellverktygen rör bara sidan och prövas
   i webbläsaren. Ingen webbläsare behövs. */
const ALLA = ["farger", "tal", "diagram", "axlar", "adress", "sida"];

function chartAttrapp() {
  return { defaults: { font: {}, plugins: { tooltip: {} } } };
}

function laddaKis(extra = {}, rot = undefined, filer = ALLA) {
  const dokument = {
    documentElement: rot,
    readyState: "complete",
    querySelector() { return null; },
    querySelectorAll() { return []; },
    addEventListener() {},
    createElement() { return { value: "", textContent: "" }; },
  };
  const sandlada = { document: dokument, Chart: chartAttrapp(), Intl, Date, console, ...extra };
  sandlada.window = sandlada;
  vm.createContext(sandlada);
  for (const del of filer) {
    const fil = `gemensam-${del}.js`;
    const kalla = fs.readFileSync(path.join(__dirname, "..", "docs", fil), "utf8");
    vm.runInContext(kalla, sandlada, { filename: fil });
  }
  return sandlada.KIS;
}

module.exports = { ALLA, laddaKis };
