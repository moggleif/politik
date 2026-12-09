/* Enhetstest av sidan Barn och unga (#137): jämförelsegruppen ur datat,
   åldersordet, saknat år som lucka, meningarna under diagrammen och Kort
   sagt. Sidans filer körs i en sandlåda med påhittade tal där facit går
   att räkna för hand.

   Körs:  node --test tests/*.js */

"use strict";

const test = require("node:test");
const assert = require("node:assert");
const fs = require("node:fs");
const path = require("node:path");
const vm = require("node:vm");

const FILER = ["gemensam-farger.js", "gemensam-tal.js", "gemensam-diagram.js",
  "befolkning-grund.js", "befolkning-antal.js", "befolkning-jamfor.js"];

function sida() {
  const sandlada = {
    document: { readyState: "complete", getElementById: () => ({}), body: { dataset: {} } },
    Chart: { defaults: { font: {}, plugins: { tooltip: {} } } },
    Intl, Date, console,
  };
  sandlada.window = sandlada;
  vm.createContext(sandlada);
  for (const f of FILER) {
    vm.runInContext(fs.readFileSync(path.join(__dirname, "..", "docs", f), "utf8"),
      sandlada, { filename: f });
  }
  return sandlada.BEFSIDA;
}

const S = sida();

function serie(nyckel, etikett, varden, falt) {
  return Object.assign({ nyckel, etikett, varden }, falt);
}

const DATA = {
  ar: [2020, 2021, 2022],
  kommun: "Kommunen",
  serier: [
    serie("0-15", "0–15 år", {
      2020: { antal: 1000, andel: 20, index: 100, forandring: null },
      2021: { antal: 1100, andel: 21.5, index: 110, forandring: 100 },
      2022: { antal: 1100, andel: 21, index: 110, forandring: 0 }
    }, { hogsta: 1100, hogstaAr: 2021, sista: 1100, sistaAr: 2022, lagsta: 1000 }),
    serie("16-18", "16–18 år", {
      2020: { andel: 5 }, 2021: { andel: 5.5 }, 2022: { andel: 6 }
    }, { sistaAr: 2022 }),
    serie("total", "Hela folkmängden", {
      2020: { index: 100 }, 2021: { index: 103 }, 2022: { index: 105.25 }
    }, { forsta: 5000, sista: 5240, sistaAr: 2022 })
  ]
};

test("jämförelsegruppen är den serie som varken är huvudgruppen eller totalen", function () {
  assert.strictEqual(S.jamforNyckel(DATA), "16-18");
  S.sattJamfor(DATA);
  assert.strictEqual(S.JAMFOR, "16-18");
  assert.ok(S.SERIEFARG["16-18"]);
  assert.notStrictEqual(S.SERIEFARG["16-18"], S.SERIEFARG["0-15"]);
  assert.strictEqual(S.jamforNyckel({ serier: [{ nyckel: "0-15" }, { nyckel: "total" }] }), null);
});

test("åldersordet byggs ur etiketten", function () {
  assert.strictEqual(S.aringar({ etikett: "16–19 år" }), "16–19-åringarna");
});

test("ett år utan uppgift är en lucka, inte noll", function () {
  assert.strictEqual(S.cell(DATA.serier[0], 2019, "antal"), null);
  assert.strictEqual(S.cell(DATA.serier[0], 2022, "forandring"), 0);
});

test("antalets mening: största året och minskningen sedan dess", function () {
  assert.match(S.antalSlutsats(DATA.serier[0]),
    /störst <strong>2021<\/strong> \(1\s100 personer\) .*minskat med <strong>0<\/strong> personer, till 1\s100 år 2022/);
});

test("andelens mening för båda grupperna", function () {
  const t = S.andelSlutsats(DATA, DATA.serier[0], DATA.serier[1]);
  assert.match(t, /från <strong>20,0&nbsp;%<\/strong> år 2020 till <strong>21,0&nbsp;%<\/strong> år 2022/);
  assert.match(t, /För 16–18-åringarna gick andelen från 5,0&nbsp;% till 6,0&nbsp;%/);
});

test("ett år utan förändring räknas inte som minskning", function () {
  assert.match(S.forandringSlutsats([100, 0, -3]), /^<p>Av 3 år .*under <strong>1<\/strong> av dem/);
});

test("indexets mening ger totalen och huvudgruppen sista året", function () {
  assert.match(S.indexSlutsats(DATA), /index <strong>105,3<\/strong> \(2022\) och 0&ndash;15-åringarna på index <strong>110,0<\/strong>/);
});
