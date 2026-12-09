/* Enhetstest av startsidans kort (#135). Varje kort räknas fram av en
   ren funktion ur datat; här prövas de med påhittade data: värde saknas,
   förändring som avrundas till noll (skrivs utan tecken) och negativ
   förändring (skrivs med minustecken).

   Körs:  node --test tests/*.js */

"use strict";

const test = require("node:test");
const assert = require("node:assert");
const fs = require("node:fs");
const path = require("node:path");
const vm = require("node:vm");

const FILER = ["gemensam-farger.js", "gemensam-tal.js", "index-grund.js",
  "index-befolkning.js", "index-skola.js", "index-pengar.js", "index-val.js"];

function sida() {
  const sandlada = {
    document: { readyState: "complete", getElementById: () => ({}) },
    Intl, Date, console,
  };
  sandlada.window = sandlada;
  vm.createContext(sandlada);
  for (const f of FILER) {
    vm.runInContext(fs.readFileSync(path.join(__dirname, "..", "docs", f), "utf8"),
      sandlada, { filename: f });
  }
  return sandlada.STARTSIDA;
}

const S = sida();
const siffra = (rad) => rad.replace(/^.*<span class="siffra">(.*)<\/span><\/li>$/, "$1");

function resurser(avvikelse) {
  return { serier: [{ nyckel: "avvikelseProcent",
    omraden: { 1384: { sista: avvikelse, sistaAr: 2024, forstaAr: 2010 } } }] };
}

test("resurserna: avvikelse som avrundas till noll skrivs utan tecken", () => {
  const kort = S.resursKort(resurser(-0.04));
  assert.equal(siffra(kort.rader[0]), "0,0 %");
});

test("resurserna: negativ avvikelse med minustecken, utan budgetandel en rad", () => {
  const kort = S.resursKort(resurser(-3.26));
  assert.equal(siffra(kort.rader[0]), "−3,3 %");
  assert.equal(kort.rader.length, 1);
  assert.equal(S.resursKort({ serier: [] }), null);
  assert.equal(S.resursKort(null), null);
});

function kostnader(motRiket, riket = true) {
  const kb = { sista: 120000, sistaAr: 2024, forstaAr: 2000, sistaFast: 120000,
    varden: { 2010: { fast: 100000 }, 2024: { fast: 120000, motRiket } } };
  const ri = { forstaAr: 2010, sistaFast: 110000, varden: { 2010: { fast: 100000 } } };
  return { prisniva: 2024, kostnadPerElev: [{ nyckel: "kommunal",
    omraden: riket ? { 1384: kb, "0000": ri } : { 1384: kb } }] };
}

test("kostnaderna: jämförelse som saknas ger ingen rad, noll skrivs utan tecken", () => {
  const utan = S.kostnadsKort(kostnader(null));
  assert.equal(utan.rader.length, 2);
  assert.equal(siffra(utan.rader[1]), "20,0 % mot 10,0 %");
  assert.equal(siffra(S.kostnadsKort(kostnader(0.04)).rader[2]), "0,0 %");
  assert.equal(siffra(S.kostnadsKort(kostnader(-2.5)).rader[2]), "−2,5 %");
  assert.equal(S.kostnadsKort(kostnader(1, false)).rader.length, 1);
});

test("prognosfelet: horisonter utan värde hoppas över, inga alls ger null", () => {
  assert.equal(S.felPerHorisont({ perAvstand: [
    { avstand: 1, medelAbsPct: 0.84 }, { avstand: 3, medelAbsPct: null },
    { avstand: 5, medelAbsPct: 2.5 }] }), "1 år framåt 0,8 % · 5 år framåt 2,5 %");
  assert.equal(S.felPerHorisont({ perAvstand: [] }), null);
  assert.equal(S.felPerHorisont(null), null);
});

function val(ackNu, ackDa) {
  const dag = (datum, kvar, ack) => ({ datum, kvar, ack });
  return { aktuellt: 2026, forra: 2022, senastUppdaterad: "2026-09-01T10:00:00",
    val: {
      2026: { dagar: [dag("2026-08-30", 14, 900), dag("2026-08-31", 13, ackNu),
        dag("2026-09-01", 12, 5000)], rostberattigade: null },
      2022: { dagar: [dag("2022-08-30", 13, ackDa)] },
    } };
}

test("förtidsröstningen: dagen som pågår räknas inte, skillnaden med tecken", () => {
  const kort = S.valKort(val(1000, 1200), "2026-09-01");
  assert.match(kort.rader[0], /t\.o\.m\. 2026-08-31/);
  assert.equal(siffra(kort.rader[1]), "1 200 (−200)");
  assert.equal(siffra(S.valKort(val(1200, 1200), "2026-09-01").rader[1]), "1 200 (0)");
  assert.equal(kort.rader.length, 2);
  assert.equal(S.valKort(val(1, 1), "2026-08-30"), null);
});

test("nian: utan examen inom tre år och utan pendling blir det en rad", () => {
  const kort = S.nianKort({ nian: [{ lasar: "2024/25", andelBehorigYrkes: 88.04 }],
    start: [{ ar: 2021, examen3: null }], examen: [], pendling: [], kullar: [] });
  assert.equal(kort.rader.length, 1);
  assert.equal(siffra(kort.rader[0]), "88,0 %");
  assert.equal(kort.texter["undertext-nian"],
    "Slutbetyget i nian, genomströmningen och avgångsbetygen.");
});
