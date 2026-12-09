/* Enhetstest av den visning som efter-valet.js och efter-regionvalet.js
   delar (docs/efter-valet-vy.js). Facit är skrivet för hand.

   Körs:  node --test tests/*.js */

"use strict";

const test = require("node:test");
const assert = require("node:assert");
const fs = require("node:fs");
const path = require("node:path");
const vm = require("node:vm");

function laddaEv() {
  const sandlada = { KIS: { esc: function (s) { return String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;"); } } };
  sandlada.window = sandlada;
  vm.createContext(sandlada);
  const kalla = fs.readFileSync(path.join(__dirname, "..", "docs", "efter-valet-vy.js"), "utf8");
  vm.runInContext(kalla, sandlada, { filename: "efter-valet-vy.js" });
  return sandlada.EV;
}

const EV = laddaEv();

const KONF = {
  namn: { fm: "RF", st: "RS", au: "AU" },
  lage: function (r) { return { fm: r.vald ? "ledamot" : null, st: r.styrelse, au: r.au }; },
  platsText: function (r) { return "Plats " + r.plats; }
};

function rad(plats, falt) {
  return Object.assign({ plats: plats, namn: "P" + plats, vald: false, styrelse: null, au: null, ordforande: [], vice: [] }, falt);
}

test("intervall slår ihop följder", function () {
  assert.strictEqual(EV.intervall([1, 2, 3, 5, 7, 8]), "1–3, 5, 7, 8");
  assert.strictEqual(EV.intervall([]), "");
});

test("obeslutade uppdrag är en prick, inte ett nej", function () {
  assert.match(EV.nivaCell(null, { vald: false, harUppdrag: false, status: "ejBeslutat" }), /Inte beslutat än/);
  assert.match(EV.nivaCell(null, { vald: false, harUppdrag: false, status: "komplett" }), /Nej/);
  assert.match(EV.nivaCell("ersättare", { vald: true, harUppdrag: true, status: "komplett" }), /ers\./);
});

test("organRad säger lägsta plats och platserna ovanför utan uppdraget", function () {
  const rader = [rad(1, { styrelse: "ledamot" }), rad(2, { styrelse: "ersättare" }), rad(3, { styrelse: "ledamot" })];
  assert.strictEqual(EV.organRad(rader, "styrelse", "RS"),
    "<li><strong>RS:</strong> platserna 1, 3. Lägsta plats: 3 (P3). " +
    "Platser ovanför den utan RS: 2 (2 är ersättare i RS).</li>");
});

test("platskartan ritar en glyf per plats med benämningarna ur konfigurationen", function () {
  const svg = EV.platskarta([{ etikett: "2022 1/2", delvis: false, rader: [rad(1, { vald: true, styrelse: "ledamot" }), rad(2)] }],
    "Partiet", KONF);
  assert.strictEqual((svg.match(/class="pk-plats"/g) || []).length, 2);
  assert.match(svg, /class="pk-kf"/);
  assert.match(svg, /class="pk-tom"/);
  assert.match(svg, />2022 1\/2</);
  const forklaring = EV.kartforklaring(KONF, "not");
  assert.match(forklaring, /ledamot i RF/);
  assert.match(forklaring, /ersättare i RS/);
  assert.doesNotMatch(forklaring, /KSAU/);
});

test("partiAlternativ listar varje parti en gång, i bokstavsordning", function () {
  const val = [{ partier: [{ kod: "S", namn: "Socialdemokraterna" }, { kod: "M", namn: "Moderaterna" }] },
    { partier: [{ kod: "M", namn: "Moderaterna" }] }];
  assert.deepStrictEqual(JSON.parse(JSON.stringify(EV.partiAlternativ(val))),
    [["alla", "Alla partier"], ["M", "Moderaterna"], ["S", "Socialdemokraterna"]]);
});
