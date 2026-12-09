/* Enhetstest av sidan Efter valet (#136): platsens slag i fullmäktige,
   KS och KSAU, platsens text och namncellen när namnet gallrats.
   Sidans filer körs i en sandlåda; facit är skrivet för hand.

   Körs:  node --test tests/*.js */

"use strict";

const test = require("node:test");
const assert = require("node:assert");
const fs = require("node:fs");
const path = require("node:path");
const vm = require("node:vm");

const FILER = ["efter-valet-vy.js", "efter-valet-celler.js"];

function sida() {
  const esc = (s) => String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;");
  const sandlada = { KIS: { esc } };
  sandlada.window = sandlada;
  vm.createContext(sandlada);
  for (const f of FILER) {
    vm.runInContext(fs.readFileSync(path.join(__dirname, "..", "docs", f), "utf8"),
      sandlada, { filename: f });
  }
  return sandlada.EVSIDA;
}

const S = sida();

function rad(falt) {
  return Object.assign({ plats: 4, namn: "Kandidat", vald: false, kfErsattare: null,
    ks: null, ksau: null, ordforande: [], vice: [] }, falt);
}

test("en vald ledamot är ledamot i fullmäktige", function () {
  assert.strictEqual(S.lage(rad({ vald: true })).fm, "ledamot");
  assert.strictEqual(S.platsText(rad({ vald: true })), "Plats 4, Kandidat: ledamot i fullmäktige");
});

test("en ersättare får sitt nummer i ersättarordningen", function () {
  const r = rad({ kfErsattare: 3 });
  assert.strictEqual(S.lage(r).fm, "ersättare");
  assert.strictEqual(S.platsText(r), "Plats 4, Kandidat: ersättare 3 i fullmäktige");
});

test("en plats utan uppdrag sägs vara utan uppdrag, inte utelämnas", function () {
  const r = rad({});
  assert.strictEqual(S.lage(r).fm, null);
  assert.strictEqual(S.platsText(r), "Plats 4, Kandidat: inget av uppdragen");
});

test("KS, KSAU och ordförandeposter räknas upp i ordning", function () {
  const r = rad({ vald: true, ks: "ledamot", ksau: "ersättare",
    ordforande: [{ organ: "Kulturnämnden" }], vice: [{ organ: "Tekniska nämnden", ordning: "förste" }] });
  const l = S.lage(r);
  assert.deepStrictEqual([l.st, l.au], ["ledamot", "ersättare"]);
  assert.match(S.platsText(r), /^Plats 4, Kandidat: ledamot i fullmäktige, .*KSAU.*, .*KS.*, ordförande Kulturnämnden, förste vice ordförande Tekniska nämnden$/);
});

test("en plats utan namn visar det som är känt, och tomt inte som noll", function () {
  const html = S.namnCell(rad({ namn: null, alder: 0, kon: "K" }));
  assert.match(html, /Namn saknas/);
  assert.match(html, /0 år, kvinna/);
  const okand = S.namnCell(rad({ namn: null, alder: null, kon: null }));
  assert.strictEqual(okand, '<span class="saknas">Namn saknas</span>');
});

test("namnet escapas och en osäker träff märks", function () {
  const html = S.namnCell(rad({ namn: "A<b", namnSakerhet: "möjlig", ort: "Åsa" }));
  assert.match(html, /^A&lt;b <span class="osaker"/);
  assert.match(html, /Åsa/);
});
