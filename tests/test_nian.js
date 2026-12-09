/* Enhetstest av sidan Från nian till gymnasiet (#132): urvalet i
   pendlingen, meritvärdets två serier, kullkedjan, programmens not och
   gymnasietabellens rader. Sidans filer körs i en sandlåda med påhittade
   tal där facit går att räkna för hand.

   Körs:  node --test tests/*.js */

"use strict";

const test = require("node:test");
const assert = require("node:assert");
const fs = require("node:fs");
const path = require("node:path");
const vm = require("node:vm");

const FILER = ["gemensam-farger.js", "gemensam-tal.js", "gemensam-diagram.js",
  "nian-grund.js", "nian-nian.js", "nian-gymnasiet.js", "nian-kedjan.js",
  "nian-pendling.js", "nian-program.js"];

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
  return sandlada.NIANSIDA;
}

function gymnasiet(folkbokforda, inpendling, utpendling, andelUt) {
  return { folkbokforda, studerarHar: folkbokforda - utpendling + inpendling,
    inpendling, utpendling, netto: inpendling === null ? null : inpendling - utpendling,
    andelUt, andelInAvEleverna: 10 };
}

/* Tre läsår. 2021/22 har inga gymnasietal alls (kommunen saknas i
   rapporten), 2022/23 saknar grundskolans tal och har inpendlingen
   prickad. */
const PENDLING = [
  { lasar: "2020/21", gymnasiet: gymnasiet(1000, 100, 300, 30),
    grundskolan: { andelUt: 2 } },
  { lasar: "2021/22", gymnasiet: null, grundskolan: { andelUt: 3 } },
  { lasar: "2022/23", gymnasiet: gymnasiet(1100, null, 330, 30), grundskolan: null },
];

test("pendlingen: ett läsår utan gymnasietal står inte med, och blir ingen nolla", () => {
  const U = sida().pendlingsurval(PENDLING);
  assert.deepEqual([...U.etiketter], ["2020/21", "2022/23"]);
  assert.deepEqual([...U.folkbokforda], [1000, 1100]);
});

test("pendlingen: ett läsår utan grundskolans tal blir en lucka, inte noll", () => {
  const U = sida().pendlingsurval(PENDLING);
  assert.deepEqual([...U.andelUtGrundskolan], [2, null]);
});

test("pendlingen: ett prickat tal förblir null i kurvan och skrivs '..' i tabellen", () => {
  const S = sida();
  const U = S.pendlingsurval(PENDLING);
  assert.deepEqual([...U.inpendling], [100, null]);
  const rad = S.pendlingsrad(PENDLING[2]);
  assert.match(rad, /<td>\.\.<\/td>/);
  assert.match(rad, /<td>–<\/td><\/tr>$/);
  assert.doesNotMatch(rad, /<td>0<\/td>/);
});

test("meritvärdet: 16 och 17 ämnen blir två serier med luckor, aldrig ihopbundna", () => {
  const serier = sida().meritserier([
    { ar: 2013, meritamnen: 16, meritvarde: 220 },
    { ar: 2014, meritamnen: 17, meritvarde: 230 },
  ]);
  assert.deepEqual(serier.map((s) => [...s.data]), [[220, null], [null, 230]]);
  const bara17 = sida().meritserier([{ ar: 2020, meritamnen: 17, meritvarde: 230 }]);
  assert.equal(bara17.length, 1);
});

test("kullkedjan: bara kullar med både start och examen räknas", () => {
  const kull = (ar, start, examen) => ({ ar, start: { status: start },
    examen: { status: examen } });
  const hela = sida().helaKullar([kull(2015, "ok", "ok"), kull(2016, "ok", "framtid"),
    kull(2017, "rapport_saknas", "ok")]);
  assert.deepEqual(hela.map((k) => k.ar), [2015]);
});

test("programmet: prickade startår nämns i noten, slutsatsen kräver två år", () => {
  const S = sida();
  const p = { namn: "Bygg", kohorter: [
    { startAr: 2018, start: { examen3: null } },
    { startAr: 2019, start: { examen3: 70 } },
  ] };
  assert.match(S.programnot(p), /^Startåren 2018 redovisas inte för bygg/);
  assert.match(S.programslutsats(p), /färre än två startår/);
  p.kohorter[0].start.examen3 = 60;
  assert.equal(S.programnot(p), "");
  assert.match(S.programslutsats(p), /började 2018 examen inom tre år/);
});

test("gymnasietabellen: ett år utan start- eller avgångsserie får streck", () => {
  const S = sida();
  const rader = S.arsrader({ start: [{ ar: 2019, antal: 120, examen3: 70, examen5: 80 }],
    examen: [{ ar: 2020, antal: null, betygspoang: 14, andelExamen: 90,
      andelGrundlBehorighet: 60 }] });
  assert.deepEqual(rader.map((r) => r.ar), [2019, 2020]);
  assert.equal((S.gymnasierad(rader[0]).match(/<td>–<\/td>/g) || []).length, 4);
  assert.match(S.gymnasierad(rader[1]), /^<tr><th scope="row">2020<\/th><td>–<\/td><td>–<\/td><td>–<\/td><td>–<\/td>/);
});
