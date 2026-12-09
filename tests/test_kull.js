/* Enhetstest av sidan Från antagning till examen (#137): pekrutans
   rader, tabellens celler (prickat skilt från saknas), meningarna i
   sammanfattningen, databegränsningarna och Kort sagt. Sidans filer
   körs i en sandlåda med påhittade kullar där facit går att räkna för
   hand.

   Körs:  node --test tests/*.js */

"use strict";

const test = require("node:test");
const assert = require("node:assert");
const fs = require("node:fs");
const path = require("node:path");
const vm = require("node:vm");

const FILER = ["gemensam-farger.js", "gemensam-tal.js", "gemensam-diagram.js",
  "kull-paneler.js", "kull-tabell.js", "kull-text.js"];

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
  return sandlada.KULLSIDA;
}

const S = sida();

function kull(ar, antagning, examen) {
  return { antagningsar: ar, examensar: ar + 3, antagning, examen };
}

const OK = (medel) => ({ status: "ok", medel });
const EXAMEN = (betygspoang, andelExamen) => ({ status: "ok", betygspoang, andelExamen,
  andelGrundlBehorighet: null, antal: 12 });

test("pekrutan säger båda sidorna, eller varför en saknas", function () {
  assert.deepStrictEqual(Array.from(S.tooltipRader(kull(2020, OK(250), EXAMEN(14.2, 90)))), [
    "Meritvärde vid antagningen: 250,0 (max 340)",
    "Betygspoäng vid examen: 14,2 (max 20)",
    "Andel med examen: 90,0 %",
    "12 avgångselever"]);
  assert.deepStrictEqual(Array.from(S.tooltipRader(kull(2024, { status: "rapport_saknas" }, { status: "framtid" }))), [
    "Antagningen: antagningsrapporten saknas",
    "Examen: kullen har inte hunnit gå ut"]);
});

test("en andel på noll är noll, inte en lucka", function () {
  const r = S.tooltipRader(kull(2020, OK(250), EXAMEN(14.2, 0)));
  assert.ok(r.includes("Andel med examen: 0,0 %"));
  assert.ok(!S.tooltipRader(kull(2020, OK(250), EXAMEN(14.2, null))).some((x) => /Andel/.test(x)));
});

test("tabellen skiljer prickat (..) från saknas (–), med orsaken", function () {
  const prickad = S.kullrad(kull(2020, OK(250), { status: "sekretess" }));
  assert.strictEqual((prickad.match(/class="sekretess"/g) || []).length, 4);
  const saknas = S.kullrad(kull(2024, OK(250), { status: "framtid" }));
  assert.strictEqual((saknas.match(/title="Kullen 2024\u2009→\u20092027: kullen har inte hunnit gå ut"/g) || []).length, 4);
  const lucka = S.kullrad(kull(2020, OK(250), EXAMEN(14.2, null)));
  assert.match(lucka, /<td>14,2<\/td><td>–<\/td><td>–<\/td>/);
});

test("sammanfattningen: ingen komplett kull, en, och flera med förändring", function () {
  const p = { etikett: "Programmet" };
  assert.match(S.slutsatsText(p, [kull(2024, OK(250), { status: "framtid" })]), /finns ingen kull/);
  const en = S.slutsatsText(p, [kull(2020, OK(250), EXAMEN(14, 90))]);
  assert.match(en, /har 1 kullar/);
  assert.doesNotMatch(en, /Mellan den första/);
  const tva = S.slutsatsText(p, [kull(2020, OK(250), EXAMEN(14, 90)), kull(2021, OK(250), EXAMEN(13.5, 80))]);
  assert.match(tva, /från 250,0 till 250,0 \(0,0 meritpoäng\)/);
  assert.match(tva, /\(−0,5 betygspoäng\)/);
  assert.match(tva, /mellan 80,0 och 90,0 procent/);
});

test("databegränsningarna nämner saknad rapport, sekretess och att examen saknas helt", function () {
  const text = S.notText([kull(2019, { status: "rapport_saknas" }, { status: "sekretess" })], false);
  assert.match(text, /2019 års antagningsrapport/);
  assert.match(text, /färre än tio avgångselever 2022/);
  assert.match(text, /bara antagningssidan kan visas/);
  assert.strictEqual(S.notText([kull(2020, OK(250), EXAMEN(14, 90))], true), "");
});

test("Kort sagt räknar kompletta kullar och program utan kullar", function () {
  const data = {
    program: [
      { etikett: "A", antalKompletta: 2, kohorter: [kull(2018, OK(1), EXAMEN(1, 1)), kull(2020, OK(1), EXAMEN(1, 1))] },
      { etikett: "B", antalKompletta: 0, kohorter: [] }
    ],
    oparade: { antagningUtanSlutbetyg: ["C"], slutbetygUtanAntagning: ["D"] },
    meritKallor: { forsta: 2017 }
  };
  const p = Array.from(S.kortSagtPunkter(data));
  assert.strictEqual(p[0], "<strong>2 kullar</strong> på 1 program har både antagning och examen redovisade, från antagningen 2018 till examen 2023.");
  assert.match(p[2], /^2 program saknar kullar/);
  const ej = Array.from(S.ejParade(data));
  assert.deepStrictEqual(ej.map((t) => t.slice(8, 9)), ["B", "C", "D"]);
});
