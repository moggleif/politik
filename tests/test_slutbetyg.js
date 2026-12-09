/* Enhetstest av slutbetygssidans urval (#125): vilka utbildningar varje
   avsnitt tar med och i vilken ordning. Sidans filer körs i en sandlåda
   med en påhittad datafil där facit går att räkna för hand; programfiltret
   är en attrapp med ett värde.

   Körs:  node --test tests/*.js */

"use strict";

const test = require("node:test");
const assert = require("node:assert");
const fs = require("node:fs");
const path = require("node:path");
const vm = require("node:vm");

const FILER = ["gemensam-farger.js", "gemensam-tal.js", "gemensam-diagram.js",
  "gemensam-axlar.js", "slutbetyg-grund.js", "slutbetyg-utvecklingstext.js",
  "slutbetyg-utveckling.js", "slutbetyg-rangordning.js", "slutbetyg-forandring.js",
  "slutbetyg-examen.js", "slutbetyg-typ.js", "slutbetyg-kortsagt.js"];

function utbildning(namn, typ, poang, ovrigt = {}) {
  const varden = {};
  Object.entries(poang).forEach(([ar, p]) => {
    varden[ar] = { betygspoang: p, antal: 20, skola: "Aranäs" };
  });
  return { namn, typ, varden, skola: "Aranäsgymnasiet", skolhistorik: [],
    forandring: null, antalArMedPoang: 0, ...ovrigt };
}

/* Natur har värden alla tre åren, Bygg saknar 2024 (färre än tio elever)
   och Estet har inga värden alls. */
const DATA = {
  ar: [2023, 2024, 2025],
  utbildningar: [
    utbildning("Natur", "hogskoleforberedande", { 2023: 15, 2024: 15.5, 2025: 14 },
      { forandring: -1, antalArMedPoang: 3 }),
    utbildning("Bygg", "yrkesprogram", { 2023: 12, 2024: null, 2025: 14.5 },
      { forandring: 2.5, antalArMedPoang: 2 }),
    utbildning("Estet", "hogskoleforberedande", { 2023: null },
      { forandring: null, antalArMedPoang: 0 }),
  ],
  perTyp: [
    { typ: "hogskoleforberedande", varden: { 2023: { betygspoang: 15 }, 2025: { betygspoang: 14 } } },
    { typ: "yrkesprogram", varden: { 2025: { betygspoang: 14.5 } } },
  ],
};

function sida(grupp = "") {
  const sandlada = {
    document: { readyState: "complete",
      getElementById: (id) => (id === "grupp-valjare" ? { value: grupp } : null) },
    Chart: { defaults: { font: {}, plugins: { tooltip: {} } } },
    Intl, Date, console,
  };
  sandlada.window = sandlada;
  vm.createContext(sandlada);
  for (const f of FILER) {
    vm.runInContext(fs.readFileSync(path.join(__dirname, "..", "docs", f), "utf8"),
      sandlada, { filename: f });
  }
  sandlada.SLUTBETYGSIDA.lage.data = DATA;
  return sandlada.SLUTBETYGSIDA;
}

const namn = (lista) => lista.map((r) => (r.u || r).namn || r.etikett);

test("tomt filter släpper fram alla utbildningar, ett filter bara sin grupp", () => {
  assert.deepEqual(namn(sida().synligaProgram()), ["Natur", "Bygg", "Estet"]);
  assert.deepEqual(namn(sida("yrkesprogram").synligaProgram()), ["Bygg"]);
});

test("utvecklingen: ett år utan värde blir en lucka, en utbildning utan värden faller bort", () => {
  const S = sida();
  const serier = S.utvecklingsSerier(S.synligaProgram(), DATA.ar, S.MATT[0]);
  assert.deepEqual(namn(serier), ["Bygg", "Natur"], "ordnade efter senaste kända värde");
  assert.deepEqual([...serier[0].varden], [12, null, 14.5]);
});

test("hela perioden: bara utbildningar med värde både första och sista året, störst ökning först", () => {
  const S = sida();
  const serier = S.utvecklingsSerier(S.synligaProgram(), DATA.ar, S.MATT[0]);
  const rader = S.helaPerioden(serier, DATA.ar);
  assert.deepEqual(rader.map((r) => [r.etikett, r.diff]), [["Bygg", 2.5], ["Natur", -1]]);
});

test("rangordningen ett år: utbildningar utan betygspoäng det året faller bort, högst först", () => {
  const S = sida();
  assert.deepEqual(namn(S.rangordningsRader(S.synligaProgram(), 2025)), ["Bygg", "Natur"]);
  assert.deepEqual(namn(S.rangordningsRader(S.synligaProgram(), 2024)), ["Natur"]);
  assert.deepEqual(namn(S.rangordningsRader(S.synligaProgram(), 2030)), []);
});

test("förändringen: minst två mätår, störst ökning först", () => {
  const S = sida();
  assert.deepEqual(namn(S.forandringsRader(S.synligaProgram())), ["Bygg", "Natur"]);
  assert.deepEqual(namn(S.forandringsRader([])), []);
});

test("programgrupperna jämförs bara de år båda grupperna redovisas", () => {
  const S = sida();
  assert.deepEqual({ ...S.typpoang(DATA.perTyp, 2025) }, { hf: 14, yp: 14.5 });
  assert.equal(S.typpoang(DATA.perTyp, 2023), null);
  assert.equal(S.typpoang([], 2025), null);
});

test("ett program som flyttat får sin väg utskriven med skolans kortform", () => {
  const S = sida();
  S.lage.kort = { "Aranäsgymnasiet": "Aranäs", "Elof Lindälvs gymnasium": "Elof" };
  const flyttat = utbildning("Teknik", "hogskoleforberedande", {}, {
    skolhistorik: [{ skola: "Aranäsgymnasiet", forstaAr: 2020, sistaAr: 2022 },
      { skola: "Elof Lindälvs gymnasium", forstaAr: 2023, sistaAr: 2023 }] });
  assert.equal(S.skolText(flyttat), "Aranäs 2020–2022 → Elof 2023");
  assert.equal(S.harFlyttat(flyttat), true);
  assert.equal(S.skolText(DATA.utbildningar[0]), "Aranäs", "ett program som inte flyttat");
});
