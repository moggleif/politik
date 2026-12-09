/* Enhetstest av elevenkätssidans uppslag och serier (#131): senaste
   värdet, värdet ett år, valet av serie i en tabellcell, segmenten när
   en serie byter skala, år utan svar och dolda värden, och jämförelsens
   förval. Sidans filer körs i en sandlåda med påhittade serier där facit
   går att räkna för hand.

   En punkt är [år, värde, antal svar, segment]; värdet null är dolt.

   Körs:  node --test tests/*.js */

"use strict";

const test = require("node:test");
const assert = require("node:assert");
const fs = require("node:fs");
const path = require("node:path");
const vm = require("node:vm");

const FILER = ["gemensam-farger.js", "gemensam-tal.js", "gemensam-diagram.js",
  "gemensam-axlar.js", "enkater-grund.js", "enkater-oversikt.js",
  "enkater-diagram.js", "enkater-skola.js", "enkater-jamfor.js"];

/* Trygghet 2019–2023: skalan byts efter 2020 (segment 0 → 1), 2021 saknas
   och 2022 är dolt. Studiero har bara ett dolt värde. */
const TRYGGHET = { omrade: "trygghet", serie: "Trygghet", kalla: "SI",
  punkter: [[2019, 7.1, 40, 0], [2020, 7.4, 38, 0], [2022, null, 3, 1], [2023, 6.9, 41, 1]] };
const STUDIERO = { omrade: "studiero", serie: "Studiero", kalla: "SI",
  punkter: [[2023, null, 2, 0]] };
const TRYGG_ANNAT_NAMN = { omrade: "trygghet", serie: "Känner mig trygg", kalla: "SI",
  punkter: [[2023, 8.0, 41, 0]] };

function sida() {
  const sandlada = {
    document: { readyState: "complete", getElementById: () => null },
    Chart: { defaults: { font: {}, plugins: { tooltip: {} } } },
    Intl, Date, console,
  };
  sandlada.window = sandlada;
  vm.createContext(sandlada);
  for (const f of FILER) {
    vm.runInContext(fs.readFileSync(path.join(__dirname, "..", "docs", f), "utf8"),
      sandlada, { filename: f });
  }
  const S = sandlada.ENKATSIDA;
  S.lage.ar = [2019, 2020, 2021, 2022, 2023];
  S.lage.omrade = { trygghet: "Trygghet", studiero: "Studiero" };
  S.lage.data = { skolor: [
    { id: "a", huvudman: "Kommunal", skolform: ["grundskola"] },
    { id: "b", huvudman: "Fristående", skolform: ["grundskola", "gymnasium"] },
  ] };
  return S;
}

test("uppslag: senaste värdet hoppar över dolda, värdet ett år", () => {
  const S = sida();
  assert.deepEqual([...S.senaste(TRYGGHET)], [2023, 6.9, 41, 1]);
  assert.equal(S.senaste(STUDIERO), null);
  assert.equal(S.punktI(TRYGGHET, 2021), null);
  assert.equal(S.punktI(TRYGGHET, 2022)[1], null);
  assert.equal(S.senasteAr([TRYGGHET, STUDIERO]), 2023);
});

test("tabellcellen: serien med värde det året, den som heter som området först", () => {
  const S = sida();
  assert.equal(S.valjSerie([TRYGG_ANNAT_NAMN, TRYGGHET], "trygghet", 2023).serie, "Trygghet");
  assert.equal(S.valjSerie([TRYGGHET, TRYGG_ANNAT_NAMN], "trygghet", 2022), null,
    "dolt värde räknas inte");
  assert.equal(S.valjSerie([STUDIERO], "studiero", 2023), null);
});

test("segmenten: ny serie vid skalbyte, lucka för år utan svar", () => {
  const S = sida();
  const ds = S.segmentSerier(TRYGGHET, "Skolan", { farg: "#000", streck: [], bredd: 2, punkt: "circle", radie: 4 });
  assert.equal(ds.length, 2);
  assert.deepEqual([...ds[0].data], [7.1, 7.4, null, null, null]);
  assert.deepEqual([...ds[1].data], [null, null, null, null, 6.9]);
  assert.deepEqual([...ds[1].antal], [null, null, null, 3, 41]);
  assert.deepEqual(ds.map((d) => d.forstaISerie), [true, false]);
});

test("segmenten: ett segment med bara dolda värden ritas inte", () => {
  const S = sida();
  const stil = { farg: "#000", streck: [], bredd: 2, punkt: "circle", radie: 4 };
  assert.equal(S.segmentSerier(STUDIERO, "Skolan", stil).length, 0);
});

test("jämförelsens förval: adressen, ingen, eller de fyra första", () => {
  const S = sida();
  const skolor = ["a", "b", "c", "d", "e"].map((id) => ({ id }));
  assert.deepEqual([...S.forvalda(skolor, "b,x,e")], ["b", "e"]);
  assert.deepEqual([...S.forvalda(skolor, "ingen")], []);
  assert.deepEqual([...S.forvalda(skolor, null)], ["a", "b", "c", "d"]);
});

test("översiktens filter: huvudman och skolform", () => {
  const S = sida();
  const id = (lista) => lista.map((s) => s.id);
  assert.deepEqual(id(S.filtreradeSkolor("alla", "alla")), ["a", "b"]);
  assert.deepEqual(id(S.filtreradeSkolor("fristående", "alla")), ["b"]);
  assert.deepEqual(id(S.filtreradeSkolor("alla", "gymnasium")), ["b"]);
});
