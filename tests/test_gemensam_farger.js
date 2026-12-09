/* Seriestilar, språk, utfallslinjen, programtyper, paletten och väljarna.

   Del av enhetstesterna av de delade byggstenarna i docs/gemensam-*.js;
   upplägget står i tests/test_gemensam.js.

   Körs:  node --test tests/*.js */

"use strict";

const test = require("node:test");
const assert = require("node:assert");
const { laddaKis } = require("./gemensam_sandlada.js");

const K = laddaKis();

/* ---------- Seriestilar: ingen information bärs av färgen ensam ---------- */

test("serieStil ger de åtta första serierna var sin färg och punktform", () => {
  const farger = new Set();
  for (let i = 0; i < 8; i++) {
    const s = K.serieStil(i);
    assert.equal(s.farg, K.PALETT[i]);
    assert.deepEqual(s.streck, [], "de åtta första är heldragna");
    farger.add(s.farg);
  }
  assert.equal(farger.size, 8, "åtta olika färger");
});

test("serieStil börjar strecka när paletten tar slut", () => {
  assert.equal(K.serieStil(8).farg, K.PALETT[0]);
  assert.deepEqual(K.serieStil(8).streck, [7, 4]);
  assert.deepEqual(K.serieStil(16).streck, [2, 3]);
  /* Punktformen växlar snabbare än färgen, så två serier med samma färg
     ändå skiljer sig på mer än streckningen. */
  assert.equal(K.serieStil(0).punkt, "circle");
  assert.equal(K.serieStil(1).punkt, "rect");
});

test("serieStilPunkt byter form i stället för streckning", () => {
  const set = new Set();
  for (let i = 0; i < 32; i++) {
    const s = K.serieStilPunkt(i);
    assert.deepEqual(s.streck, [], "aldrig streckad: streck är reserverat");
    set.add(s.farg + "/" + s.punkt);
  }
  assert.equal(set.size, 32, "trettiotvå serier, trettiotvå olika märken");
  assert.equal(K.serieStilPunkt(0).punkt, "circle");
  assert.equal(K.serieStilPunkt(8).farg, K.PALETT[0]);
  assert.equal(K.serieStilPunkt(8).punkt, "rect");
});

test("rampFarg går från ljust till mörkt över antalet årgångar", () => {
  assert.equal(K.rampFarg(0, 5), "#86b6ef");
  assert.equal(K.rampFarg(4, 5), "#104281");
  /* En ensam årgång får rampens mörkaste ände, inte dess ljusaste. */
  assert.equal(K.rampFarg(0, 1), "#104281");
  assert.equal(K.rampFargOrange(0, 5), "#f2d08a");
  assert.equal(K.rampFargOrange(4, 5), "#845a00");
  assert.equal(K.rampFargOrange(0, 1), "#845a00");
});

/* ---------- Språk ---------- */

test("kommunGenitiv sätter s bara där namnet inte slutar på vokal", () => {
  assert.equal(K.kommunGenitiv("Kungsbacka"), "Kungsbacka");
  assert.equal(K.kommunGenitiv("Varberg"), "Varbergs");
  assert.equal(K.kommunGenitiv("Mölndal"), "Mölndals");
  assert.equal(K.kommunGenitiv("Åre"), "Åre");
  assert.equal(K.kommunGenitiv("Halmstad"), "Halmstads");
});

/* ---------- Utfallslinjen ---------- */

test("utfallDataset följer årsskalan och lämnar hål där utfall saknas", () => {
  const data = { utfall: { 2020: 85000, 2022: 86000 } };
  const d = K.utfallDataset(data, [2020, 2021, 2022, 2023]);
  assert.equal(d.label, "Faktiskt utfall (SCB)");
  assert.deepEqual(d.data, [85000, null, 86000, null]);
  assert.equal(d.borderColor, K.FARG.ink);
  assert.equal(d.spanGaps, false, "luckan ska synas, inte överbryggas");
});

/* ---------- Programtyper ---------- */

test("TYPNAMN skriver ut Skolverkets två typer i klartext", () => {
  assert.equal(K.TYPNAMN.hogskoleforberedande,
    "Högskoleförberedande program (inkl. IB)");
  assert.equal(K.TYPNAMN.yrkesprogram, "Yrkesprogram");
});

/* ---------- Paletten ---------- */

test("paletten är åtta kontrastvaliderade färger i fast ordning", () => {
  assert.deepEqual(K.PALETT, [
    "#1c5cab", "#e69f00", "#009e73", "#cc79a7",
    "#56b4e9", "#d55e00", "#7a5195", "#6b8f00",
  ]);
  assert.equal(K.FARG.bla, "#2a78d6");
  assert.equal(K.FARG.orange, "#e69f00");
  assert.equal(K.FARG.ink, "#0b0b0b");
});

/* ---------- Väljare ----------
   En <select> som fylls om vid varje byte (valresultatsidans partiväljare
   byter val, slutbetygssidans årväljare byter filter) måste bli av med
   sina gamla alternativ. Gör den inte det växer listan för varje byte och
   fylls med dubbletter. */

/* Så mycket <select> som funktionerna rör vid. */
function valjarstump() {
  const options = [];
  return {
    options: options,
    appendChild(o) { options.push(o); },
    set innerHTML(v) { if (v === "") options.length = 0; },
    get innerHTML() { return ""; },
    etiketter() { return options.map((o) => o.textContent); },
    varden() { return options.map((o) => o.value); },
  };
}

test("fyllValjare lägger in värdena som alternativ", () => {
  const v = valjarstump();
  K.fyllValjare(v, ["2024", "2025", "2026"]);
  assert.deepEqual(v.varden(), ["2024", "2025", "2026"]);
  assert.deepEqual(v.etiketter(), ["2024", "2025", "2026"]);
});

test("fyllValjare skriver etiketten när den skiljer sig från värdet", () => {
  const v = valjarstump();
  K.fyllValjare(v, ["m", "s"], (k) => (k === "m" ? "Moderaterna" : "Socialdemokraterna"));
  assert.deepEqual(v.varden(), ["m", "s"]);
  assert.deepEqual(v.etiketter(), ["Moderaterna", "Socialdemokraterna"]);
});

test("fyllValjare fyller om från grunden i stället för att växa", () => {
  /* Det här är felet som gjorde att valresultatsidans partiväljare fick
     tio alternativ till för varje byte av val: efter fyra byten stod
     Moderaterna fem gånger i listan. */
  const v = valjarstump();
  K.fyllValjare(v, ["m", "s", "sd"]);
  K.fyllValjare(v, ["m", "s", "sd"]);
  K.fyllValjare(v, ["m", "s"]);
  assert.deepEqual(v.varden(), ["m", "s"],
    "en omfyllning ska ersätta de gamla alternativen, inte läggas till dem");
});

test("laggTillAlternativ bygger vidare på en väljare som redan har alternativ", () => {
  /* Ett par väljare byggs av två anrop: ett inledande "Alla program" och
     listan sedan. Det ska fortfarande gå. */
  const v = valjarstump();
  K.fyllValjare(v, [""], () => "Alla program");
  K.laggTillAlternativ(v, ["Teknik", "Natur"]);
  assert.deepEqual(v.varden(), ["", "Teknik", "Natur"]);
  assert.deepEqual(v.etiketter(), ["Alla program", "Teknik", "Natur"]);
});
