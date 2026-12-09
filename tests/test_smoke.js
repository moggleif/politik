/* Enhetstest av rök-testets jämförelser (#138). Kontrollerna i
   scripts/smoke_*.js läser ut sidans läge i Chromium och bedömer det i
   rena funktioner; här prövas de funktionerna med påhittade lägen, ett
   fel i taget, så att varje kontroll visar sig falla.

   Körs:  node --test tests/*.js */

"use strict";

const test = require("node:test");
const assert = require("node:assert");
const sida = require("../scripts/smoke_sida");
const val = require("../scripts/smoke_valresultat");
const harkomst = require("../scripts/smoke_harkomst");
const byte = require("../scripts/smoke_valbyte");
const tre = require("../scripts/smoke_treval");

const HEL = { h1: 1, main: true, status: null, canvas: 2, tabellrader: 3 };

test("sidan: en h1, huvudinnehåll, ingen felruta och det sidan ska ha ritat", function () {
  assert.deepStrictEqual(sida.bedomInnehall(HEL, { diagram: true }), []);
  assert.deepStrictEqual(sida.bedomInnehall({ ...HEL, h1: 2 }, {}), ["förväntade exakt en h1, fann 2"]);
  assert.deepStrictEqual(sida.bedomInnehall({ ...HEL, status: "Datat kunde inte läsas" }, {}),
    ["felruta visas: Datat kunde inte läsas"]);
  assert.deepStrictEqual(sida.bedomInnehall({ ...HEL, canvas: 0, tabellrader: 0 }, { diagram: true }),
    ["inga diagram ritade", "inga tabellrader ritade"]);
  assert.deepStrictEqual(sida.bedomInnehall({ ...HEL, canvas: 0, tabellrader: 0 }, { tabell: true }),
    ["inga tabellrader ritade"]);
  assert.deepStrictEqual(sida.bedomInnehall({ ...HEL, canvas: 0, tabellrader: 0 }, {}), []);
});

function regim(px) {
  return { gallrade: true, yta: { vanster: 40, hoger: 340 },
    markeringar: [{ vid: 2022, px }], arPixel: [{ ar: 2022, fore: 100, sjalv: 120 }] };
}

test("regimmarkeringen: i övergången, inne i ritytan, ritad och gallrad vy", function () {
  assert.deepStrictEqual(sida.bedomRegim(regim(110), "d", [2022]), []);
  assert.match(sida.bedomRegim(regim(125), "d", [2022])[0], /inte i övergången 100–120/);
  assert.match(sida.bedomRegim(regim(345), "d", [2022])[0], /utanför ritytan/);
  assert.match(sida.bedomRegim({ ...regim(110), markeringar: [] }, "d", [2022])[0], /ritades inte/);
  assert.match(sida.bedomRegim({ ...regim(110), gallrade: false }, "d", [2022])[0], /gallrade inga tickar/);
  assert.deepStrictEqual(sida.bedomRegim({ saknas: true }, "d", [2022]), ["d: diagrammet ritades aldrig"]);
});

test("två markeringar på samma plats faller", function () {
  const m = { ...regim(110), markeringar: [{ vid: 2022, px: 110 }, { vid: 2023, px: 110.2 }] };
  assert.match(sida.bedomRegim(m, "d", [2022]).pop(), /två markeringar hamnade på samma plats \(110, 110\)/);
});

test("små diagram: ett per distrikt, samma skala, rivna över taket", function () {
  const slugar = ["a", "b"];
  assert.deepStrictEqual(val.bedomSmadiagram({ antal: 2, teckenposter: 3, skalor: [[0, 10], [0, 10]] }, slugar), []);
  assert.match(val.bedomSmadiagram({ antal: 2, teckenposter: 3, skalor: [[0, 10], [0, 12]] }, slugar)[0],
    /b: y-axeln 0–12 skiljer sig från as 0–10/);
  assert.deepStrictEqual(val.bedomSmadiagram({ antal: 1, teckenposter: 0, skalor: [[0, 10], null] }, slugar),
    ["förväntade 2 små diagram, fann 1", "teckenförklaringen över rutnätet är tom", "b: diagrammet ritades aldrig"]);
  assert.deepStrictEqual(val.bedomOverTaket({ antal: 0, not: 40 }), []);
  assert.strictEqual(val.bedomOverTaket({ antal: 3, not: 0 }).length, 2);
});

test("den gamla adressen: vidare med frågesträngen, och länken utan JavaScript", function () {
  const ratt = { rader: 4, parti: "SD", val: "kommun" };
  const adress = "http://x/valresultat.html?parti=sd&distrikt=innerstaden";
  assert.deepStrictEqual(val.bedomVidaresand(adress, ratt), []);
  assert.match(val.bedomVidaresand("http://x/kommunval.html?parti=sd&distrikt=innerstaden", ratt)[0], /skickades inte vidare/);
  assert.match(val.bedomVidaresand("http://x/valresultat.html", ratt)[0], /frågesträngen följde inte med: \(tom\)/);
  assert.deepStrictEqual(val.bedomUtanJs({ h1: 1, main: true, href: "valresultat.html" }), []);
  assert.deepStrictEqual(val.bedomUtanJs({ h1: 1, main: true, href: "x.html" }), ["utan JavaScript: länken pekar på x.html"]);
});

function kollaNorra(falt) {
  return Object.assign({ etiketter: ["2010", "2014", "2018", "2022", "2026"], varden: [1, 2, 3, 4, 5],
    linjefarg: "L", punktfarg: ["V", "V", "V", "L", "L"], streck: ["streck", "streck", "streck", "hel"],
    not: "indikator", tabellrad: ["–", "–", "–", "4", "5"] }, falt);
}

test("indikatorn bakåt: fem punkter, tre ihåliga och streckade, aldrig i tabellen", function () {
  assert.deepStrictEqual(harkomst.bedomHarkomst(kollaNorra({})), []);
  assert.match(harkomst.bedomHarkomst(kollaNorra({ varden: [null, null, null, 4, 5] }))[0], /fem punkter utan hål/);
  assert.match(harkomst.bedomHarkomst(kollaNorra({ punktfarg: ["V", "L", "V", "L", "L"] }))[0], /punkten 2014 är fylld/);
  assert.match(harkomst.bedomHarkomst(kollaNorra({ streck: ["hel", "hel", "hel", "hel"] }))[0], /streckningen/);
  assert.match(harkomst.bedomHarkomst(kollaNorra({ tabellrad: ["1", "2", "3", "4", "5"] }))[0], /läckt in i tabellen/);
  assert.deepStrictEqual(harkomst.bedomSmaPunkter([{ slug: "a", punkter: 5 }, { slug: "b", punkter: 2 }]),
    ["det lilla diagrammet för b har 2 punkter, förväntade 5 (indikatorerna saknas)"]);
});

function lage(falt) {
  return Object.assign({ val: "kommun", parti: "M", markerade: ["a", "b"], rubrik: "i kommunvalet",
    varden: ["1,2"], valjare: [{ id: "valj-parti", varden: ["M", "S"] }] }, falt);
}

test("bytet av val: markering och parti står kvar, nya siffror, valet i adressen", function () {
  const fore = lage({});
  const efter = lage({ val: "riksdag", rubrik: "i riksdagsvalet", varden: ["3,4"] });
  assert.deepStrictEqual(byte.bedomStart(fore), []);
  assert.deepStrictEqual(byte.bedomBytet(fore, efter, "http://x/v.html?val=riksdag"), []);
  assert.match(byte.bedomBytet(fore, { ...efter, markerade: ["a"] }, "http://x/v.html?val=riksdag")[0], /markeringen ändrades/);
  assert.match(byte.bedomBytet(fore, { ...efter, varden: ["1,2"] }, "http://x/v.html?val=riksdag")[0], /datafilen byttes inte/);
  assert.match(byte.bedomBytet(fore, efter, "http://x/v.html")[0], /valet hamnade inte i adressen/);
  assert.match(byte.bedomTillbaka(fore, efter)[0], /bakåtknappen tog inte tillbaka/);
  assert.match(byte.bedomFramat(fore)[0], /framåtknappen kom inte tillbaka/);
  assert.deepStrictEqual(byte.bedomDubbletter(lage({ valjare: [{ id: "v", varden: ["A", "B", "A", "A"] }] }), "nu"),
    ["väljaren #v har dubbla alternativ nu: A (4 alternativ totalt)"]);
});

test("de tre valen: valt val tjockast, andel vid antal, förklaring i stället för bild", function () {
  const serier = [{ namn: "Kommunen", bredd: 2 }, { namn: "Regionen", bredd: 2 }, { namn: "Riksdagen", bredd: 4 }];
  const sd = { saknas: false, serier, valjarkar: "väljarkåren", kort: ["riksdagsvalet mot kommunvalet"] };
  assert.deepStrictEqual(tre.bedomValtVal(sd), []);
  assert.match(tre.bedomValtVal({ ...sd, serier: serier.slice(0, 2) })[0], /förväntade tre val/);
  assert.deepStrictEqual(tre.bedomAntal({ ytitel: "Andel (%)" }), []);
  assert.strictEqual(tre.bedomAntal({ ytitel: "Antal" }).length, 1);
  const kbabo = { saknas: true, kortDolt: true, not: "finns inte i alla tre valen, bara kommunvalet och regionvalet" };
  assert.deepStrictEqual(tre.bedomLokaltParti(kbabo), []);
  assert.match(tre.bedomLokaltParti({ ...kbabo, kortDolt: false })[0], /ligger kvar synligt/);
  assert.match(tre.bedomRestposten({ saknas: false })[0], /övriga partier ritas/);
  assert.match(tre.bedomUtanTal({ kort: [] })[0], /är tom/);
  assert.deepStrictEqual(tre.bedomUtanTal({ kort: ["Partiet fanns inte på valsedeln"] }), []);
});
