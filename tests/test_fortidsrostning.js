/* Enhetstest av förtidsröstningens läge och texter:
   docs/fortidsrostning-lage.js (#115) och fortidsrostning-texter.js (#130).

   Facit körs med en frusen klocka och låser därför sidan i ett enda
   läge. Här ges dagen som argument, så att varje läge går att pröva:
   före första dagen, mitt i perioden, sista dagen, efter valdagen och
   med en dag som saknas i det förra valet. Datat är påhittat och litet
   nog att räkna för hand: 1 000 röstberättigade båda valen, tre dagar.

   Körs:  node --test tests/*.js */

"use strict";

const test = require("node:test");
const assert = require("node:assert");
const fs = require("node:fs");
const path = require("node:path");
const vm = require("node:vm");

function ladda() {
  const sandlada = {
    document: {
      readyState: "complete",
      querySelector() { return null; },
      querySelectorAll() { return []; },
      addEventListener() {},
      createElement() { return { value: "", textContent: "" }; },
    },
    Intl, Date, console,
  };
  sandlada.window = sandlada;
  vm.createContext(sandlada);
  for (const fil of ["gemensam-tal.js", "fortidsrostning-lage.js", "fortidsrostning-texter.js"]) {
    const kalla = fs.readFileSync(path.join(__dirname, "..", "docs", fil), "utf8");
    vm.runInContext(kalla, sandlada, { filename: fil });
  }
  return sandlada.FORTIDSLAGE;
}

const F = ladda();

function dag(datum, kvar, antal, ack) {
  return { datum, veckodag: "mån", kvar, antal, ack };
}

const RB = { riksdag: 1000 };
const NU = {
  ar: 2026, typ: "kommun", klart: false, rostberattigade: RB,
  dagar: [dag("2026-09-11", 2, 100, 100), dag("2026-09-12", 1, 150, 250), dag("2026-09-13", 0, 150, 400)],
  lokaler: [{ namn: "Biblioteket", kommun: "Kungsbacka", total: 300, andel: 75 }],
};
const DA = {
  ar: 2022, total: 300, rostberattigade: RB,
  dagar: [dag("2022-09-09", 2, 80, 80), dag("2022-09-10", 1, 120, 200), dag("2022-09-11", 0, 100, 300)],
};
const DATA = { typ: "kommun", omrade: "Kungsbacka", senastUppdaterad: "2026-09-13T06:00",
               preliminarTom: "2026-09-13", kallaUrl: "https://www.val.se/" };

function utan(nu, falt) { return Object.assign({}, nu, falt); }

/* Mitt i perioden har filen dagarna till och med i dag. */
const MITT = utan(NU, { dagar: NU.dagar.slice(0, 2) });

/* ---------- Läget ---------- */

test("före första dagen finns ingen dag och inget att jämföra", () => {
  const L = F.lage(utan(NU, { dagar: [] }), DA, "2026-08-01");
  assert.equal(L.sista, null);
  assert.equal(L.pagaende, null);
  assert.equal(L.daVid, null);
  assert.equal(L.andelNu, null);
  assert.equal(L.andelSlutDa, 30);
  assert.deepEqual(F.nyckeltal(DATA, L, DA), []);
  assert.deepEqual(F.kortSagt(DATA, L, utan(NU, { lokaler: [] }), DA), []);
});

test("mitt i perioden jämförs senaste avslutade dag, och dagen som pågår räknas inte", () => {
  const L = F.lage(MITT, DA, "2026-09-12");
  assert.equal(L.pagaende.datum, "2026-09-12");
  assert.equal(L.sista.datum, "2026-09-11");
  assert.equal(L.daVid.ack, 80);
  assert.equal(L.diff, 20);
  assert.equal(L.diffPct, 25);
  assert.equal(L.andelNu, 10);
  assert.equal(L.andelDa, 8);
  assert.equal(L.storsta.datum, "2026-09-11");
});

test("sista dagen pågår: jämförelsen görs dagen före", () => {
  const L = F.lage(NU, DA, "2026-09-13");
  assert.equal(L.pagaende.kvar, 0);
  assert.equal(L.sista.kvar, 1);
  assert.equal(L.diff, 50);
  assert.equal(L.storsta.datum, "2026-09-12");
});

test("efter valdagen är alla dagar avslutade", () => {
  const L = F.lage(NU, DA, "2026-09-20");
  assert.equal(L.pagaende, null);
  assert.equal(L.sista.kvar, 0);
  assert.equal(L.diff, 100);
  assert.equal(L.andelNu, 40);
});

test("en dag som saknas i det förra valet ger ingen jämförelse", () => {
  const da = utan(DA, { dagar: DA.dagar.filter((d) => d.kvar !== 2) });
  const L = F.lage(MITT, da, "2026-09-12");
  assert.equal(L.daVid, null);
  assert.equal(L.diff, null);
  assert.equal(L.andelDa, null);
  assert.equal(F.nyckeltal(DATA, L, da).length, 2);
});

test("utan förra valet och utan röstberättigade", () => {
  const L = F.lage(utan(NU, { rostberattigade: null }), null, "2026-09-20");
  assert.equal(L.andelNu, null);
  assert.equal(L.andelSlutDa, null);
  assert.equal(F.nyckeltal(DATA, L, null).length, 1);
});

/* ---------- Texterna ---------- */

test("nyckeltalen mitt i perioden", () => {
  const [forst, da, skillnad, andel] = F.nyckeltal(DATA, F.lage(MITT, DA, "2026-09-12"), DA);
  assert.match(forst, /Förtidsröster t\.o\.m\. 11 sep/);
  assert.match(forst, /Därtill 150 hittills i dag\./);
  assert.doesNotMatch(forst, /kompletteras/);
  assert.match(da, /2 dagar kvar\. Slutligt 2022: 300/);
  assert.match(skillnad, /\+20<\/span>.*\+25,0 %/);
  assert.match(andel, /10,0 %.*2022 vid samma punkt: 8,0 %.*Slutligt 2022: 30,0 %/);
});

test("sista dagen hämtad samma dag kompletteras vid nästa uppdatering", () => {
  const data = utan(DATA, { senastUppdaterad: "2026-09-12T14:00" });
  const [forst] = F.nyckeltal(data, F.lage(NU, DA, "2026-09-13"), DA);
  assert.match(forst, /Sista dagen kompletteras/);
});

test("källraden säger hur länge talen är preliminära", () => {
  assert.match(F.nyckeltalKalla(DATA), /Preliminärt t\.o\.m\. 13 sep\./);
  assert.match(F.nyckeltalKalla(utan(DATA, { preliminarTom: null })), /t\.o\.m\. efter valet\./);
});

test("kort sagt efter valdagen, och lokalen i ett län", () => {
  const p = F.kortSagt(DATA, F.lage(NU, DA, "2026-09-20"), NU, DA);
  assert.match(p[0], /<strong>400<\/strong> förtidsröster i Kungsbacka t\.o\.m\. 13 sep, valdagen &ndash; 40,0/);
  assert.match(p[1], /Vid samma punkt 2022: 300 \(30,0&nbsp;%\), skillnad <strong>\+100<\/strong>/);
  assert.equal(p[2], "Flest på <strong>Biblioteket</strong>: 75,0&nbsp;% av rösterna.");
  const lan = F.kortSagt(DATA, F.lage(NU, DA, "2026-09-20"), utan(NU, { typ: "lan" }), DA);
  assert.match(lan[2], /Biblioteket<\/strong> i Kungsbacka:/);
});

test("kvarText och iOmradet", () => {
  assert.deepEqual([0, 1, 5].map(F.kvarText), ["valdagen", "1 dag kvar", "5 dagar kvar"]);
  assert.equal(F.iOmradet({ typ: "riket", omrade: "Sverige" }), "i hela riket");
  assert.equal(F.datumTidSv("2026-09-13T06:05"), "13 sep 2026 kl. 06.05");
  assert.equal(F.datumSv("2026-09-13", "sön"), "sön 13 sep");
});

/* ---------- Ångerrösterna ---------- */

const ANGER = { kalla: "Valmyndigheten", kallaUrl: "https://www.val.se/r.pdf", val: {
  2022: { angerroster: 300, fortidsrosterRiket: 3000, andelAvRostande: 0.5 },
  2018: { angerroster: 20, fortidsrosterRiket: 2000 } } };

test("ångerrösterna räknas om på det förra valets förtidsröster här", () => {
  const text = F.angerNot(utan(DATA, { angerroster: ANGER }), DA);
  assert.match(text, /gjorde <strong>300<\/strong> personer det 2022, 10,00&nbsp;% av förtidsrösterna/);
  assert.match(text, /\(0,50&nbsp;% av alla röstande\); 2018: 20\./);
  assert.match(text, /Samma andel på de 300 förtidsrösterna i Kungsbacka 2022 motsvarar ungefär 30\./);
  assert.match(text, /<a href="https:\/\/www\.val\.se\/r\.pdf">Valmyndigheten<\/a>/);
});

test("ångerrösterna i riket, utan förra valet och utan siffror", () => {
  const riket = F.angerNot({ typ: "riket", angerroster: ANGER }, DA);
  assert.doesNotMatch(riket, /per kommun/);
  assert.match(F.angerNot(utan(DATA, { angerroster: ANGER }), null), /Siffran finns inte per kommun\. Källa/);
  assert.equal(F.angerNot(DATA, DA), "");
  assert.equal(F.angerNot(utan(DATA, { angerroster: { val: {} } }), DA), "");
});

/* ---------- Varningen för gammalt data ---------- */

const timme = 36e5;
const senast = Date.parse("2026-09-12T06:00");

test("varningen kommer efter 30 timmar under pågående röstning", () => {
  const data = utan(DATA, { senastUppdaterad: "2026-09-12T06:00", preliminarTom: "2026-09-20" });
  assert.equal(F.varning(data, NU, senast + 30 * timme), null);
  assert.match(F.varning(data, NU, senast + 31 * timme), /för 31 timmar sedan/);
});

test("ingen varning när perioden är slut eller tiden okänd", () => {
  const data = utan(DATA, { senastUppdaterad: "2026-09-12T06:00", preliminarTom: "2026-09-12" });
  assert.equal(F.varning(data, utan(NU, { klart: true }), senast + 99 * timme), null);
  assert.equal(F.varning(data, NU, senast + 99 * timme), null);
  assert.equal(F.varning(utan(DATA, { senastUppdaterad: "okänt" }), NU, senast), null);
  const utanSlut = utan(data, { preliminarTom: null });
  assert.match(F.varning(utanSlut, NU, senast + 99 * timme), /inaktuellt/);
});
