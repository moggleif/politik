/* Enhetstest av sidan Kommunfullmäktiges möten (#136): längd och
   klockslag, tomt som lucka, längsta och kortaste mötet, partiets år
   utan inlägg, källornas avvikelser och Kort sagt. Sidans filer körs i
   en sandlåda med påhittade tal där facit går att räkna för hand.

   Körs:  node --test tests/*.js */

"use strict";

const test = require("node:test");
const assert = require("node:assert");
const fs = require("node:fs");
const path = require("node:path");
const vm = require("node:vm");

const FILER = ["gemensam-farger.js", "gemensam-tal.js", "gemensam-diagram.js",
  "gemensam-axlar.js", "gemensam-sida.js",
  "fullmaktige-grund.js", "fullmaktige-moten.js", "fullmaktige-langd.js",
  "fullmaktige-visningar.js", "fullmaktige-partier.js", "fullmaktige-text.js"];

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
  return sandlada.FMSIDA;
}

const S = sida();

function mote(datum, sekunder, youtube) {
  return { datum, sekunder, screen9: null, youtube: youtube || null };
}

S.data = {
  moten: [
    mote("2024-01-10", 7200, { visningar: 40, sekunder: 7200 }),
    mote("2024-02-14", null),
    mote("2024-03-12", 3600, { visningar: 0, sekunder: 3600 }),
    mote("2024-04-09", 7200, null)
  ],
  ar: [{ ar: 2023, arenden: null, inlagg: null }, { ar: 2024, arenden: 12, inlagg: 30 },
    { ar: 2025, arenden: 8, inlagg: 0 }],
  anmarkningar: [
    { slag: "kommunlank", datum: "2024-02-14", lederTill: "2024-01-10" },
    { slag: "youtubedatum", datum: "2024-03-12", sandningsdatum: "2024-03-13" }
  ],
  youtubeAngivet: 3,
  youtubeSynliga: 2
};

test("längden avrundas till hel minut, och saknad längd är en lucka", function () {
  assert.strictEqual(S.langd(3 * 3600 + 55 * 60 + 20), "3 h 55 min");
  assert.strictEqual(S.langd(29), "0 min");
  assert.strictEqual(S.langd(null), "&ndash;");
  assert.strictEqual(S.langd(undefined), "&ndash;");
  assert.strictEqual(S.timmar(null), null);
  assert.strictEqual(S.timmar(5400), 1.5);
});

test("tidpunkten i inspelningen skrivs med två siffror för minut och sekund", function () {
  assert.strictEqual(S.klocka(3723), "1:02:03");
  assert.strictEqual(S.klocka(0), "0:00:00");
});

test("bara möten med längd räknas som inspelade", function () {
  assert.deepStrictEqual(S.inspelade().map((m) => m.datum), ["2024-01-10", "2024-03-12", "2024-04-09"]);
});

test("längsta och kortaste mötet; vid lika längd det första", function () {
  const y = S.ytterlagen(S.inspelade());
  assert.strictEqual(y.langst.datum, "2024-01-10");
  assert.strictEqual(y.kortast.datum, "2024-03-12");
});

test("visningarnas summa och spann räknar noll visningar som noll", function () {
  assert.deepStrictEqual({ ...S.visningarnasSpann(S.paYoutube()) }, { summa: 40, minst: 0, flest: 40 });
});

test("ett parti utan inlägg ett år är en lucka, inte noll", function () {
  const p = { perAr: { 2024: [{ parti: "A", totalt: 0 }] } };
  assert.strictEqual(S.arsInlagg(p, "A", 2024), 0);
  assert.strictEqual(S.arsInlagg(p, "B", 2024), null);
  assert.strictEqual(S.arsInlagg(p, "A", 2025), null);
});

test("där källorna inte stämmer: kommunens länk, YouTubes datum och dolda videor", function () {
  const html = S.motenasNoter();
  assert.match(html, /leder till inspelningen av mötet 10 januari 2024/);
  assert.match(html, /sändes enligt YouTube den 13 mars 2024/);
  assert.match(html, /anger 3 videor, men bara 2 går att se/);
});

test("Kort sagt: inspelat, visningar, ärenden år för år och felaktig länk", function () {
  const p = Array.from(S.kortSagtPunkter());
  assert.strictEqual(p.length, 4);
  assert.match(p[0], /^<strong>3 möten<\/strong> från 10 januari 2024 till 9 april 2024 .*<strong>5 timmar<\/strong>\.$/);
  assert.match(p[1], /De 2 mötena på YouTube har mellan <strong>0 och 40<\/strong>/);
  assert.strictEqual(p[2], "Under 2024–2025 behandlades <strong>20 ärenden</strong> med <strong>30 inlägg</strong>.");
  assert.match(p[3], /^Mötet 14 februari 2024 saknar länkad inspelning/);
});
