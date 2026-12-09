/* Enhetstest av prognossidornas räkning (#127): vilka prognoser som har
   ett utfall att jämföras med, prognosvärden på årsskalan, utfallets
   förändring, felens riktning och den träffsäkraste årgången. Sidans
   filer körs i en sandlåda med två påhittade prognoser och tre års
   utfall, där facit går att räkna för hand.

   Körs:  node --test tests/*.js */

"use strict";

const test = require("node:test");
const assert = require("node:assert");
const fs = require("node:fs");
const path = require("node:path");
const vm = require("node:vm");

const FILER = ["gemensam-farger.js", "gemensam-tal.js", "gemensam-diagram.js",
  "prognos-grund.js", "prognos-malar.js", "prognos-avstand.js", "prognos-skevhet.js",
  "prognos-spagetti.js", "prognos-utfall.js", "prognos-kortsagt.js"];

/* Utfall 2020–2022. Prognosen från 2019 redovisar 2020 och 2022 men inte
   2021 (en lucka); prognosen från 2021 redovisar 2021–2023. */
const DATA = {
  utfall: { 2020: 100, 2021: 110, 2022: 105 },
  prognoser: [
    { prognosAr: 2019, prognos: { 2020: 102, 2022: 115 },
      avvikelser: { 2020: { diff: 2 }, 2022: { diff: 10 } } },
    { prognosAr: 2021, prognos: { 2021: 108, 2022: 104, 2023: 103 },
      avvikelser: { 2021: { diff: -2 }, 2022: { diff: -1 } } },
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
  return sandlada.PROGNOSSIDA;
}

test("ett år: bara prognoser med utfall det året, äldst först", () => {
  const S = sida();
  assert.deepEqual(S.malarPunkter(DATA, 2022).map((p) => p.prognosAr), [2019, 2021]);
  assert.deepEqual(S.malarPunkter(DATA, 2021).map((p) => p.prognosAr), [2021]);
  assert.deepEqual(S.malarPunkter(DATA, 2023).map((p) => p.prognosAr), []);
  assert.deepEqual([...S.jamforbaraAr(DATA)], [2022, 2021, 2020]);
});

test("prognosvärden: ett år utan värde blir en lucka, inte noll", () => {
  const S = sida();
  assert.deepEqual([...S.prognosvarden(DATA.prognoser[0], [2020, 2021, 2022])],
    [102, null, 115]);
});

test("inzoomningen: bara år med utfall, och första årets förändring saknas", () => {
  const S = sida();
  const ar = S.utfallsfonster(DATA);
  assert.deepEqual([...ar], [2020, 2021, 2022]);
  assert.deepEqual([...S.utfallsforandring(DATA, ar)], [null, 10, -5]);
});

test("felens riktning: tydlig först när tre av fyra ligger åt samma håll", () => {
  const S = sida();
  assert.deepEqual({ ...S.obalans({ antal: 4, antalOver: 3 }) },
    { dominans: 3, hall: "för högt", tydlig: true });
  assert.deepEqual({ ...S.obalans({ antal: 4, antalOver: 2 }) },
    { dominans: 2, hall: "för högt", tydlig: false });
  assert.deepEqual({ ...S.obalans({ antal: 4, antalOver: 0 }) },
    { dominans: 4, hall: "för lågt", tydlig: true });
});

test("träffsäkrast: minst tre årgångar mätta ett år framåt, minsta absoluta fel", () => {
  const S = sida();
  const arg = [{ prognosAr: 2019, ettArPct: 3 }, { prognosAr: 2020, ettArPct: -1.5 },
    { prognosAr: 2021, ettArPct: null }, { prognosAr: 2022, ettArPct: 2 }];
  assert.equal(S.traffsakrast({ perArgang: arg }).prognosAr, 2020);
  assert.equal(S.traffsakrast({ perArgang: arg.slice(0, 3) }), null);
});

test("felet tre år framåt: null när horisonten saknas", () => {
  const S = sida();
  assert.equal(S.felVidTreAr({ perAvstand: [{ avstand: 3, medelAbsPct: 4.2 }] }), 4.2);
  assert.equal(S.felVidTreAr({ perAvstand: [{ avstand: 2, medelAbsPct: 4.2 }] }), null);
  assert.equal(S.felVidTreAr({}), null);
});
