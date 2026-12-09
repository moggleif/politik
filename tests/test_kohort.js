/* Enhetstest av kohortframskrivningens räkning (#128): årsskalan,
   luckor, framskrivningens förändring, åren där kommunens prognos ligger
   under och den träffsäkraste årgången. Sidans filer körs i en sandlåda
   med en påhittad kull över tre år, där facit går att räkna för hand.

   Körs:  node --test tests/*.js */

"use strict";

const test = require("node:test");
const assert = require("node:assert");
const fs = require("node:fs");
const path = require("node:path");
const vm = require("node:vm");

const FILER = ["gemensam-farger.js", "gemensam-tal.js", "gemensam-diagram.js",
  "kohort-grund.js", "kohort-framskrivning.js", "kohort-slutsats.js",
  "kohort-alla.js", "kohort-fel.js"];

/* Kullen framskriven från 2024: 200, 190 och 180 åren 2025–2027. Kommunens
   prognos ligger under 2026 (−10) och 2027 (−30), över 2025. */
const KOHORT = {
  basAr: 2024, sistaAr: 2027,
  framskrivning: { 2025: 200, 2026: 190, 2027: 180 },
  motSenaste: [
    { ar: 2025, kommun: 205, kohort: 200, diff: 5 },
    { ar: 2026, kommun: 180, kohort: 190, diff: -10 },
    { ar: 2027, kommun: 150, kohort: 180, diff: -30 },
  ],
};

function sida() {
  const sandlada = {
    document: { readyState: "complete", body: { dataset: {} },
      getElementById: () => null },
    Chart: { defaults: { font: {}, plugins: { tooltip: {} } } },
    Intl, Date, console,
  };
  sandlada.window = sandlada;
  vm.createContext(sandlada);
  for (const f of FILER) {
    vm.runInContext(fs.readFileSync(path.join(__dirname, "..", "docs", f), "utf8"),
      sandlada, { filename: f });
  }
  return sandlada.KOHORTSIDA;
}

test("årsskalan: åtta år bakåt från sista utfallet, till sista framskrivna året", () => {
  const S = sida();
  const ar = S.kohortAr({ utfall: { 2023: 1, 2024: 1 }, kohort: KOHORT });
  assert.equal(ar[0], 2016);
  assert.equal(ar[ar.length - 1], 2027);
  assert.deepEqual([...S.arsintervall(2025, 2027)], [2025, 2026, 2027]);
});

test("ett år utan framskrivning blir en lucka, inte noll", () => {
  const S = sida();
  assert.deepEqual([...S.arsserie(KOHORT.framskrivning, [2024, 2025, 2027])],
    [null, 200, 180]);
});

test("framskrivningens förändring från första jämförda året till sista", () => {
  const S = sida();
  assert.deepEqual({ ...S.framskrivningensForandring(KOHORT, 2025) },
    { ord: "en minskning", pct: 10 });
  assert.deepEqual({ ...S.framskrivningensForandring(KOHORT, 2027) },
    { ord: "en minskning", pct: 0 }, "samma år räknas som minskning med noll");
});

test("åren under framskrivningen och den största skillnaden", () => {
  const S = sida();
  const u = S.underFramskrivningen(KOHORT.motSenaste);
  assert.deepEqual(u.under.map((r) => r.ar), [2026, 2027]);
  assert.equal(u.storst.ar, 2027);
  assert.ok(Math.abs(u.pct - 100 * 30 / 180) < 1e-9);
  assert.equal(S.underFramskrivningen(KOHORT.motSenaste.slice(0, 1)), null);
});

test("årgångarna: träffsäkrast och längst prövad, bara de med ett fel att mäta", () => {
  const S = sida();
  const argangar = [
    { basAr: 2022, sistaAr: 2025, medelAbsPct: 4, maxAvstand: 3 },
    { basAr: 2023, sistaAr: 2026, medelAbsPct: 2, maxAvstand: 2 },
    { basAr: 2024, sistaAr: 2027, medelAbsPct: null, maxAvstand: 0 },
  ];
  const b = S.bastOchLangst(argangar);
  assert.equal(b.bast.basAr, 2023);
  assert.equal(b.langst.basAr, 2022);
  assert.equal(S.bastOchLangst(argangar.slice(2)), null);
  assert.deepEqual([...S.argangsAr(argangar)], [2022, 2023, 2024, 2025, 2026, 2027]);
});
