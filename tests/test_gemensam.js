/* Enhetstest av de delade byggstenarna i docs/gemensam-*.js.

   Testerna är ett regressionsnät: de låser fast vad KIS-funktionerna
   svarar i dag, så att omskrivningar av sidskripten kan göras utan att
   någon detalj tyst ändrar sig. Facit är skrivet för hand – ingenting
   räknas fram ur koden som testas.

   Bara de rena funktionerna prövas, alltså de som svarar på indata utan
   att röra sidan. Det som ritar och bygger markup granskas i stället i
   riktig webbläsare av scripts/smoke_webbplats.js och
   scripts/tillganglighet.js.

   Testerna är delade på test_gemensam*.js; sandlådan de laddar KIS i
   ligger i gemensam_sandlada.js.

   Körs:  node --test tests/*.js
     eller node tests/test_gemensam.js
   Kräver ingenting utöver Node (node:test ingår). */

"use strict";

const test = require("node:test");
const assert = require("node:assert");
const { laddaKis } = require("./gemensam_sandlada.js");

const K = laddaKis();

test("gemensam-*.js exponerar sig som window.KIS", () => {
  assert.equal(typeof K, "object");
});

/* ---------- esc: allt ur datafilerna passerar hit ---------- */

test("esc växlar de fem tecken som kan bryta ut ur markupen", () => {
  assert.equal(K.esc("<script>"), "&lt;script&gt;");
  assert.equal(K.esc('han sa "nej"'), "han sa &quot;nej&quot;");
  assert.equal(K.esc("Ove's"), "Ove&#39;s");
  assert.equal(K.esc("R&D"), "R&amp;D");
  /* Ampersanden växlas först, annars dubbelväxlas de andra. */
  assert.equal(K.esc("&lt;"), "&amp;lt;");
});

test("esc släpper igenom svenska tecken och gör om icke-strängar", () => {
  assert.equal(K.esc("Fjärås Bräcka"), "Fjärås Bräcka");
  assert.equal(K.esc(2026), "2026");
  assert.equal(K.esc(null), "null");
});

/* ---------- sakerUrl: adresser ur datafilerna ---------- */

test("sakerUrl släpper igenom https och relativa sökvägar", () => {
  assert.equal(K.sakerUrl("https://www.scb.se/x?a=1&b=2"),
    "https://www.scb.se/x?a=1&amp;b=2");
  assert.equal(K.sakerUrl("rapporter/prognos-2026.pdf"),
    "rapporter/prognos-2026.pdf");
  assert.equal(K.sakerUrl("  https://example.org/a  "), "https://example.org/a");
});

test("sakerUrl stoppar allt som inte är https eller relativt", () => {
  for (const url of ["javascript:alert(1)", "data:text/html,<b>x", "//evil.example",
                     "http://example.org", "JavaScript:alert(1)", "vbscript:x"]) {
    assert.equal(K.sakerUrl(url), "", url);
  }
});

test("sakerUrl ger tom sträng för tomt och saknat värde", () => {
  assert.equal(K.sakerUrl(""), "");
  assert.equal(K.sakerUrl(null), "");
  assert.equal(K.sakerUrl(undefined), "");
  assert.equal(K.sakerUrl("   "), "");
});

/* ---------- slug: nyckeln i adressraden ----------
   Samma regel måste gälla i byggskripten (scripts/val.py och
   scripts/build_fortidsroster.py), annars matchar inte ?omrade= och
   ?distrikt= det sidan räknar fram. Facit här och i
   tests/test_fortidsroster_filer.py är samma lista. */

test("slug följer reglerna för adressnycklar", () => {
  const fall = [
    ["Kungsbacka", "kungsbacka"],
    ["Hallands län", "hallands-lan"],
    ["Västra Götalands län", "vastra-gotalands-lan"],
    ["Östra Göinge", "ostra-goinge"],
    ["Åre", "are"],
    ["Fjärås Bräcka", "fjaras-bracka"],
    ["Malung-Sälen", "malung-salen"],
    ["Kolla Norra", "kolla-norra"],
    ["Café Ö", "cafe-o"],
    ["Ñuñoa", "nunoa"],
    ["São Paulo", "sao-paulo"],
    ["  Hela riket  ", "hela-riket"],
    ["A/B & C", "a-b-c"],
    ["2026", "2026"],
  ];
  for (const [namn, vantat] of fall) {
    assert.equal(K.slug(namn), vantat, namn);
  }
});

test("slug tål sammansatt form av samma bokstav", () => {
  /* "Åre" skrivet med kombinerande ring i stället för ett enda tecken. */
  assert.equal(K.slug("Åre"), K.slug("Åre"));
});

/* ---------- Årsskala och luckor ---------- */

test("arsskala fyller i åren mellan första och sista mätår", () => {
  assert.deepEqual(K.arsskala([2017, 2019, 2020]), [2017, 2018, 2019, 2020]);
  assert.deepEqual(K.arsskala([2021]), [2021]);
  assert.deepEqual(K.arsskala([2021, 2022]), [2021, 2022]);
});

test("saknadeAr pekar ut de år som inte har någon rapport", () => {
  assert.deepEqual(K.saknadeAr([2017, 2019, 2020]), [2018]);
  assert.deepEqual(K.saknadeAr([2017, 2018]), []);
  assert.deepEqual(K.saknadeAr([2015, 2018, 2021]), [2016, 2017, 2019, 2020]);
});

test("saknadeArText skriver ut luckorna i klartext", () => {
  assert.equal(K.saknadeArText([2017, 2018]), "");
  assert.equal(K.saknadeArText([2017, 2019]),
    " Året 2018 saknar rapport, därav luckan.");
  assert.equal(K.saknadeArText([2017, 2020]),
    " Åren 2018 och 2019 saknar rapport, därav luckorna.");
  assert.equal(K.saknadeArText([2017, 2021]),
    " Åren 2018, 2019 och 2020 saknar rapport, därav luckorna.");
});

/* ---------- Tal ---------- */

test("talSv skriver tal på svenskt vis", () => {
  /* Tusentalsavgränsaren är ett hårt mellanslag (U+00A0), så att talet
     aldrig bryts över en radbrytning. Minustecknet är U+2212. */
  assert.equal(K.talSv(135993), "135 993");
  assert.equal(K.talSv(14.53, 1), "14,5");
  assert.equal(K.talSv(14.55, 1), "14,6");
  assert.equal(K.talSv(0), "0");
  assert.equal(K.talSv(-4.7, 1), "−4,7");
});

test("talSv skriver aldrig minus framför en nolla", () => {
  assert.equal(K.talSv(-0), "0");
  assert.equal(K.talSv(-0.04, 1), "0,0");
  assert.equal(K.talSv(-0.4), "0");
  assert.equal(K.talSv(-0.05, 1), "\u22120,1");
});

test("talSv utan decimalargument avrundar till heltal", () => {
  assert.equal(K.talSv(14.53), "15");
  assert.equal(K.talSv(2.5), "3");
});
