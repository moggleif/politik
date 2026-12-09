/* Enhetstest av "Kort sagt" på valresultatsidan (#124): varje punkt i
   rutan prövas för sig med en påhittad datafil, där facit går att räkna
   för hand. Sidans filer körs i en sandlåda; reglagen är attrapper med
   ett värde, och det som skrivs till rutan fångas i stället för att
   ritas.

   Körs:  node --test tests/*.js */

"use strict";

const test = require("node:test");
const assert = require("node:assert");
const fs = require("node:fs");
const path = require("node:path");
const vm = require("node:vm");

const FILER = ["gemensam-farger.js", "gemensam-tal.js", "gemensam-diagram.js",
  "gemensam-axlar.js", "valresultat-uppslag.js", "valresultat-adress.js",
  "valresultat-grund.js", "valresultat-omrade.js", "valresultat-diagram.js",
  "valresultat-andel.js", "valresultat-forandring.js", "valresultat-distrikt.js",
  "valresultat-kortsagt.js"];

/* Tre år, två distrikt och tre partier: S i alla år, L från 2022 och
   ett lokalt parti, KB, som inte ställde upp 2026. */
const PARTIER = [{ kod: "S", namn: "Socialdemokraterna" }, { kod: "L", namn: "Lokalpartiet" },
  { kod: "KB", namn: "Kungsbackaborna" }];

const DISTRIKT = [
  {
    slug: "gamla", namn: "Gamla",
    giltiga: { 2018: 200, 2022: 100, 2026: 100 },
    roster: { S: { 2018: 100, 2022: 50, 2026: 60 }, L: { 2018: null, 2022: 10, 2026: 20 },
      KB: { 2018: 20, 2022: 30, 2026: null } },
    jamforbart: { "2018-2022": true, "2022-2026": true },
  },
  {
    slug: "nytt", namn: "Nytt",
    giltiga: { 2018: 100, 2022: 300, 2026: 400 },
    roster: { S: { 2018: 50, 2022: 150, 2026: 160 }, L: { 2018: null, 2022: 30, 2026: 80 },
      KB: { 2018: 10, 2022: 30, 2026: null } },
    jamforbart: { "2018-2022": true, "2022-2026": true },
  },
];

function fil(valNyckel, valKort, skala = 1) {
  return {
    valNyckel, valKort,
    ar: [2018, 2022, 2026],
    overgangar: ["2018-2022", "2022-2026"],
    partier: JSON.parse(JSON.stringify(PARTIER)),
    kommunTotalt: {
      giltiga: { 2018: 300, 2022: 400, 2026: 500 },
      roster: {
        S: { 2018: 150, 2022: 200 * skala, 2026: 200 * skala },
        L: { 2018: null, 2022: 40, 2026: 100 },
        KB: { 2018: 30, 2022: 60, 2026: null },
      },
    },
    distrikt: JSON.parse(JSON.stringify(DISTRIKT)),
  };
}

function sandladan(reglage) {
  const sandlada = {
    document: { readyState: "complete", getElementById: (id) => reglage[id] || null },
    Chart: { defaults: { font: {}, plugins: { tooltip: {} } } },
    Intl, Date, console,
  };
  sandlada.window = sandlada;
  vm.createContext(sandlada);
  for (const f of FILER) {
    vm.runInContext(fs.readFileSync(path.join(__dirname, "..", "docs", f), "utf8"),
      sandlada, { filename: f });
  }
  return sandlada;
}

const STANDARDVAL = { parti: "S", matt: "andel", jamfor: "2022-2026", valda: {}, andra: {} };

function kortSagt(val = {}) {
  const { parti, matt, jamfor, valda, andra } = { ...STANDARDVAL, ...val };
  const data = val.data ?? fil("kommun", "kommunvalet");
  const sandlada = sandladan({ "valj-parti": { value: parti }, "valj-matt": { value: matt },
    "valj-jamfor": { value: jamfor } });
  let punkter = null;
  sandlada.KIS.visaKortSagt = (p) => { punkter = p; };
  const lage = sandlada.VALSIDA.lage;
  lage.data = data;
  lage.valda = valda;
  lage.filer = { kommun: data, ...andra };
  sandlada.VALSIDA.kortSagt();
  return punkter;
}

const SENASTE_S = "<strong>Socialdemokraterna</strong> fick 40,0 % i hela Kungsbacka i " +
  "kommunvalet 2026, −10,0 pe mot 2022.";
const STARKAST_S = "Starkast 2026: <strong>Gamla</strong> med 60,0 %. Svagast: " +
  "<strong>Nytt</strong> med 40,0 %.";
const RORELSE_S = "Mellan 2022 och 2026 gick partiet mest fram i <strong>Gamla</strong> " +
  "(+10,0 pe) och mest bakåt i <strong>Nytt</strong> (−10,0 pe). 2 av 2 distrikt gick att jämföra.";

test("andel i hela kommunen: senaste valet, starkast och svagast, största rörelsen", () => {
  assert.deepEqual(kortSagt(), [SENASTE_S, STARKAST_S, RORELSE_S]);
});

test("antal röster i stället för andel, och noll förändring utan tecken", () => {
  assert.deepEqual(kortSagt({ matt: "antal" }), [
    "<strong>Socialdemokraterna</strong> fick 200 röster i hela Kungsbacka i kommunvalet 2026, " +
      "0 röster mot 2022.",
    "Starkast 2026: <strong>Nytt</strong> med 160 röster. Svagast: <strong>Gamla</strong> med 60 röster.",
    "Mellan 2022 och 2026 gick partiet mest fram i <strong>Gamla</strong> (+10 röster) och mest " +
      "bakåt i <strong>Nytt</strong> (+10 röster). 2 av 2 distrikt gick att jämföra.",
  ]);
});

test("ett parti som saknas på senaste valsedeln: när det senast ställde upp och var det var starkast", () => {
  assert.deepEqual(kortSagt({ parti: "KB" }), [
    "<strong>Kungsbackaborna</strong> fanns inte på kommunvalets valsedel 2026 – senast partiet " +
      "ställde upp var 2022, då det fick 15,0 % i hela Kungsbacka.",
    "Starkast 2022: <strong>Gamla</strong> med 30,0 %. Svagast: <strong>Nytt</strong> med 10,0 %.",
  ]);
});

test("ett parti som är nytt: förändringen mot förra valet finns, inte före det", () => {
  const [senaste] = kortSagt({ parti: "L" });
  assert.equal(senaste, "<strong>Lokalpartiet</strong> fick 20,0 % i hela Kungsbacka i " +
    "kommunvalet 2026, +10,0 pe mot 2022.");
});

test("ett markerat distrikt heter som distriktet", () => {
  assert.equal(kortSagt({ valda: { gamla: true } })[0],
    "<strong>Socialdemokraterna</strong> fick 60,0 % i Gamla i kommunvalet 2026, +10,0 pe mot 2022.");
});

test("ett distrikt som ritats om: förändringen märks, och rörelsen behöver två jämförbara", () => {
  const data = fil("kommun", "kommunvalet");
  data.distrikt[0].jamforbart["2022-2026"] = false;
  const punkter = kortSagt({ data, valda: { gamla: true } });
  assert.equal(punkter[0], "<strong>Socialdemokraterna</strong> fick 60,0 % i Gamla i " +
    "kommunvalet 2026, +10,0 pe mot 2022 (men valdistrikten ritades om mellan valen).");
  assert.equal(punkter.length, 2, "ingen rörelse med bara ett jämförbart distrikt");
});

test("de tre valen bredvid varandra, med det valda först", () => {
  const andra = { region: fil("region", "regionvalet", 0.5), riksdag: fil("riksdag", "riksdagsvalet", 1.5) };
  assert.deepEqual(kortSagt({ andra }), [SENASTE_S,
    "I kommunvalet 2026 fick <strong>Socialdemokraterna</strong> 40,0 % i hela Kungsbacka, mot " +
      "20,0 % i regionvalet och 60,0 % i riksdagsvalet.",
    STARKAST_S, RORELSE_S]);
});

test("de tre valen jämförs inte för ett parti som saknas i något av dem", () => {
  const riksdag = fil("riksdag", "riksdagsvalet");
  riksdag.partier = riksdag.partier.filter((p) => p.kod !== "KB");
  const andra = { region: fil("region", "regionvalet"), riksdag };
  assert.ok(kortSagt({ parti: "KB", andra }).every((p) => !p.startsWith("I kommunvalet")));
});
