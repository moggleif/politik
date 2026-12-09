/* Enhetstest av facit-plockningens rensning (#139): funktioner blir
   källtext, flyttal avrundas, cykler, djup, datum och diagramobjekt blir
   markörer, och nycklarna sorteras. Samma funktioner körs i sidan genom
   PLOCK, som också prövas: uttrycket ska gå att köra för sig.

   Körs:  node --test tests/*.js */

"use strict";

const test = require("node:test");
const assert = require("node:assert");
const vm = require("node:vm");
const { PLOCK, rensa } = require("../scripts/facit_plock");

test("funktioner blir källtext med hopslagna mellanrum", function () {
  assert.strictEqual(rensa(function (it) {
    return it;
  }, [], 0), "fn:function (it) { return it; }");
});

test("flyttal avrundas till sex decimaler, och oändligt blir text", function () {
  assert.strictEqual(rensa(0.1 + 0.2, [], 0), 0.3);
  assert.strictEqual(rensa(Infinity, [], 0), "Infinity");
  assert.strictEqual(rensa(NaN, [], 0), "NaN");
  assert.strictEqual(rensa(0, [], 0), 0);
});

test("cykler, djup, datum och diagramobjekt blir markörer", function () {
  const a = { namn: "a" };
  a.sjalv = a;
  assert.deepStrictEqual(rensa(a, [], 0), { namn: "a", sjalv: "…cykel" });
  assert.strictEqual(rensa({}, [], 13), "…djup");
  assert.strictEqual(rensa(new Date("2026-01-02T00:00:00Z"), [], 0), "2026-01-02T00:00:00.000Z");
  assert.strictEqual(rensa({ ctx: 1 }, [], 0), "…diagramobjekt");
});

test("nycklarna sorteras och listor behåller ordningen", function () {
  assert.deepStrictEqual(Object.keys(rensa({ b: 1, a: [3, null, "x"] }, [], 0)), ["a", "b"]);
  assert.deepStrictEqual(rensa([3, null, "x"], [], 0), [3, null, "x"]);
});

test("PLOCK går att köra i en sida utan Chart.js", function () {
  const tom = { querySelectorAll: () => [] };
  const ut = vm.runInNewContext(PLOCK, { document: tom });
  assert.deepStrictEqual(JSON.parse(JSON.stringify(ut)), { diagram: [], tabeller: [], text: {}, reglage: [] });
});
