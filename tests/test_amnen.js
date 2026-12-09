/* Enhetstest av ämnessidans urval (#134): rangordningen av ämnena,
   ett ämnes serier och noten om prickade år, och ordningen i diagrammet
   med alla ämnen. Sidans filer körs i en sandlåda med påhittade ämnen där
   facit går att räkna för hand: ett ämne som aldrig redovisas och ett år
   med färre än tio elever.

   Körs:  node --test tests/*.js */

"use strict";

const test = require("node:test");
const assert = require("node:assert");
const fs = require("node:fs");
const path = require("node:path");
const vm = require("node:vm");

const FILER = ["gemensam-farger.js", "gemensam-tal.js", "gemensam-diagram.js",
  "gemensam-axlar.js", "gemensam-sida.js", "amnen-grund.js", "amnen-rang.js",
  "amnen-amne.js", "amnen-alla.js", "amnen-overtid.js", "amnen-kon.js",
  "amnen-kortsagt.js"];

const rad = (poang, flickor, pojkar) => ({ betygspoang: poang,
  betygspoangFlickor: flickor, betygspoangPojkar: pojkar, andelAE: 90,
  konsskillnad: flickor === null || pojkar === null ? null : flickor - pojkar });

/* Engelska har båda åren. Musik är prickad 2025 (färre än tio elever).
   Teckenspråk redovisas aldrig. */
const AMNEN = [
  { namn: "Engelska", redovisas: true, sista: 15,
    varden: { 2024: rad(14, 15, 13), 2025: rad(15, 16, 14) } },
  { namn: "Musik", redovisas: true, sista: 13,
    varden: { 2024: rad(13, 14, 12), 2025: rad(null, null, null) } },
  { namn: "Teckenspråk", redovisas: false, sista: null, varden: {} },
];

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
  const S = sandlada.AMNESSIDA;
  S.lage.data = { ar: [2024, 2025], lasar: { 2024: "2023/24", 2025: "2024/25" },
    amnen: AMNEN };
  return S;
}

test("rangordningen: ämnen som inte redovisas eller är prickade året står inte med", () => {
  const S = sida();
  assert.deepEqual(S.rangordnadeAmnen(2025, "betygspoang").map((r) => [r.namn, r.v]),
    [["Engelska", 15]]);
  assert.deepEqual(S.rangordnadeAmnen(2024, "konsskillnad").map((r) => r.namn),
    ["Engelska", "Musik"]);
});

test("ett ämne: det prickade året blir en lucka, inte noll, och nämns i noten", () => {
  const S = sida();
  const serier = S.amnesserier(AMNEN[1], [2024, 2025]);
  assert.deepEqual([...serier.poang], [13, null]);
  assert.deepEqual([...serier.flickor], [14, null]);
  assert.equal(S.prickadeArNot("Musik", [2024, 2025], serier.poang),
    "Läsåren 2024/25 redovisas inte för musik: uppgiften bygger på färre än tio elever.");
  assert.equal(S.prickadeArNot("Engelska", [2024, 2025], [14, 15]), "");
});

test("alla ämnen: ordnade efter senaste värdet, stilen efter ämnets plats", () => {
  const S = sida();
  const serier = S.allaSerier([AMNEN[1], AMNEN[0]], [2024, 2025]);
  assert.deepEqual(serier.map((s) => [s.namn, s.stil]), [["Engelska", 1], ["Musik", 0]]);
  assert.deepEqual([...serier[1].varden], [13, null]);
});
