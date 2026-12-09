/* Inga egna tecken på sidorna, och det mörka temat.

   Del av enhetstesterna av de delade byggstenarna i docs/gemensam-*.js;
   upplägget står i tests/test_gemensam.js.

   Körs:  node --test tests/*.js */

"use strict";

const test = require("node:test");
const assert = require("node:assert");
const fs = require("node:fs");
const path = require("node:path");
const { laddaKis } = require("./gemensam_sandlada.js");

const K = laddaKis();

/* Regeln "Noll är noll" i CLAUDE.md: ett eget `? "+" :` på en sida är hur
   "+0" och "−0,0" kom in förut (#88). Tecknet sätts bara i gemensam-tal.js. */
test("inget sidskript sätter tecken själv", () => {
  const docs = path.join(__dirname, "..", "docs");
  const syndare = fs.readdirSync(docs)
    .filter((f) => f.endsWith(".js") && !f.startsWith("gemensam-") && f !== "chart.umd.js")
    .filter((f) => /"\+"/.test(fs.readFileSync(path.join(docs, f), "utf8")));
  assert.deepEqual(syndare, []);
});

/* ---------- Mörkt tema (Giffås beslut 0015) ---------- */

/* En webbläsare med light-dark(), läsarens inställning och en
   MutationObserver som fångar vad gemensam-farger.js lyssnar på. */
function temaMiljo(tema, morkInstallning) {
  const rot = { dataset: { tema } };
  const lyssnare = [];
  const lage = { omladdad: 0 };
  const extra = {
    CSS: { supports: () => true },
    matchMedia: () => ({ matches: morkInstallning }),
    MutationObserver: function (fn) { this.observe = () => lyssnare.push(fn); },
    location: { reload: () => { lage.omladdad += 1; } },
  };
  return { K: laddaKis(extra, rot, ["farger"]), rot, lyssnare, lage };
}

test("ljust tema ger de ljusa färgerna, som utan stöd för light-dark()", () => {
  const { K: ljus } = temaMiljo("ljust", true);
  assert.equal(ljus.FARG.ink, K.FARG.ink);
  assert.deepEqual(ljus.PALETT, K.PALETT);
  assert.equal(K.FARG.ink, "#0b0b0b");
});

test("mörkt tema, valt eller ur inställningen, ger de mörka färgerna", () => {
  for (const [tema, installning] of [["morkt", false], ["", true]]) {
    const { K: mork } = temaMiljo(tema, installning);
    assert.equal(mork.FARG.ink, "#ecebe7");
    assert.equal(mork.PALETT[0], "#8dbbf2");
    assert.equal(mork.rampFarg(4, 5), "#c2dcf8");
  }
});

test("sidan laddas om bara när temat faktiskt byts", () => {
  const { rot, lyssnare, lage } = temaMiljo("", false);
  rot.dataset.tema = "ljust";
  lyssnare.forEach((fn) => fn());
  assert.equal(lage.omladdad, 0);
  rot.dataset.tema = "morkt";
  lyssnare.forEach((fn) => fn());
  assert.equal(lage.omladdad, 1);
});
