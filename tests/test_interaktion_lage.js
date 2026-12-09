/* Enhetstest av interaktionstestets jämförelser (#139): dubbla
   alternativ, samma vy oavsett adress, skillnaden i klartext och
   urvalet av alternativ.

   Körs:  node --test tests/*.js */

"use strict";

const test = require("node:test");
const assert = require("node:assert");
const vm = require("node:vm");
const L = require("../scripts/interaktion_lage");

function lage(falt) {
  return Object.assign({ valjare: [{ id: "p", varde: "M", alternativ: ["M", "S"] }],
    kryss: [], diagram: ["d:1,2"], tabeller: ["t:x"], sok: "" }, falt);
}

test("dubbla alternativ nämns en gång var, med antalet", function () {
  const l = lage({ valjare: [{ id: "p", alternativ: ["M", "S", "M", "M", "S"] }] });
  assert.deepStrictEqual(L.granskaDubbletter(l, "nu"), ["#p har dubbla alternativ nu: M, S (5 alternativ totalt)"]);
  assert.deepStrictEqual(L.granskaDubbletter(lage({}), "nu"), []);
});

test("samma vy bortser från adressen men inte från det ritade", function () {
  assert.ok(L.sammaVy(lage({}), lage({ sok: "?parti=m" })));
  assert.ok(!L.sammaVy(lage({}), lage({ diagram: ["d:1,3"] })));
});

test("skillnaden i klartext: värde, antal, ordning, försvunnen väljare och resten", function () {
  const fore = lage({});
  assert.strictEqual(L.beskrivSkillnad(fore, lage({ valjare: [{ id: "p", varde: "S", alternativ: ["M", "S"] }] })),
    "#p står på S i stället för M");
  assert.strictEqual(L.beskrivSkillnad(fore, lage({ valjare: [{ id: "p", varde: "M", alternativ: ["M", "S", "M"] }] })),
    "#p har 3 alternativ i stället för 2");
  assert.strictEqual(L.beskrivSkillnad(fore, lage({ valjare: [{ id: "p", varde: "M", alternativ: ["S", "M"] }] })),
    "#p har bytt ordning eller innehåll på sina alternativ");
  assert.strictEqual(L.beskrivSkillnad(fore, lage({ valjare: [] })), "väljaren #p försvann");
  assert.strictEqual(L.beskrivSkillnad(fore, lage({ tabeller: [] })), "tabeller skiljer sig");
  assert.strictEqual(L.beskrivSkillnad(fore, lage({ sok: "?a=1" })), "okänd skillnad (adressen: ?a=1)");
});

test("urvalet: korta väljare helt, långa första, andra, mitten och sista", function () {
  assert.deepStrictEqual(L.urval(["a", "b", "c"]), ["a", "b", "c"]);
  assert.deepStrictEqual(L.urval(["a", "b", "c", "d", "e", "f", "g"]), ["a", "b", "d", "g"]);
});

test("LAGE går att köra i en sida utan reglage och utan Chart.js", function () {
  const tom = { querySelectorAll: () => [] };
  const ut = vm.runInNewContext(L.LAGE, { document: tom, location: { search: "?x=1" } });
  assert.deepStrictEqual(JSON.parse(JSON.stringify(ut)),
    { valjare: [], kryss: [], diagram: [], tabeller: [], sok: "?x=1" });
});
