/* Diagrammens gemensamma stomme och det merit.js och slutbetyg.js delar.

   Del av enhetstesterna av de delade byggstenarna i docs/gemensam-*.js;
   upplägget står i tests/test_gemensam.js.

   Körs:  node --test tests/*.js */

"use strict";

const test = require("node:test");
const assert = require("node:assert");
const { laddaKis } = require("./gemensam_sandlada.js");

const K = laddaKis();

/* ---------- Diagrammens gemensamma stomme ---------- */

test("diagramStomme ger proportioner, pekning och tooltipens plats", () => {
  const o = K.diagramStomme();
  assert.equal(o.maintainAspectRatio, false);
  assert.equal(o.responsive, true);
  assert.deepEqual(o.interaction, { mode: "index", intersect: false },
    "index är förvalet: pekning träffar hela årets kolumn, inte en punkt");
  assert.deepEqual(o.plugins.legend, { display: true });
  assert.deepEqual(o.plugins.tooltip.callbacks, {});
});

test("diagramStomme äger inga axlar", () => {
  /* Poängen med att stommen inte har någon: en liggande stapelaxel, en
     dagsaxel och en årsaxel är genuint olika, och att rymma dem i en
     funktion skulle kräva lägesflaggor. */
  assert.equal(K.diagramStomme().scales, undefined);
});

test("diagramStomme tar hela legend- och tooltipobjektet", () => {
  /* De skiljer sig för mycket mellan sidorna för att beskrivas med
     flaggor. Stommen äger deras plats i strukturen, inte innehållet. */
  const etikett = () => "x";
  const o = K.diagramStomme({
    pekar: "nearest",
    legend: { display: true, position: "bottom" },
    tooltip: { label: etikett },
  });
  assert.equal(o.interaction.mode, "nearest");
  assert.equal(o.interaction.intersect, false, "intersect är alltid false");
  assert.deepEqual(o.plugins.legend, { display: true, position: "bottom" });
  assert.equal(o.plugins.tooltip.callbacks.label, etikett);
});

test("kategoriAxel har baslinje men inget rutnät", () => {
  const a = K.kategoriAxel();
  assert.deepEqual(a.grid, { display: false });
  assert.equal(a.border.color, K.FARG.baseline);
  assert.deepEqual(a.ticks, {});
  assert.equal(a.title, undefined, "utan rubrik ska nyckeln inte finnas alls");
});

test("kategoriAxel tar rubrik och tickinställningar", () => {
  /* Tätheten hör till diagrammet: årtal tål att gallras, ämnesnamn inte. */
  const a = K.kategoriAxel({ titel: "Dagar kvar", ticks: { autoSkip: false } });
  assert.deepEqual(a.title, { display: true, text: "Dagar kvar", color: K.FARG.muted });
  assert.deepEqual(a.ticks, { autoSkip: false });
});

test("mattAxel har rutnät men ingen ram", () => {
  const a = K.mattAxel({ titel: "Kronor per elev" });
  assert.deepEqual(a.title, { display: true, text: "Kronor per elev", color: K.FARG.muted });
  assert.deepEqual(a.grid, { color: K.FARG.grid });
  assert.deepEqual(a.border, { display: false });
  assert.equal(a.beginAtZero, undefined);
  assert.equal(a.ticks, undefined,
    "utan åsikt om talformatet ska ticks inte finnas alls");
});

test("mattAxel ger ett tickobjekt att fylla i efteråt när ett skickas in", () => {
  /* Sidorna sätter opt.scales.y.ticks.callback efter att optionsobjektet
     byggts. Utan objektet skulle den raden falla. */
  const a = K.mattAxel({ titel: "Andel", ticks: {} });
  assert.deepEqual(a.ticks, {});
  a.ticks.callback = (v) => v + " %";
  assert.equal(a.ticks.callback(3), "3 %");
});

test("mattAxel börjar vid noll bara när den ombeds", () => {
  assert.equal(K.mattAxel({ titel: "x" }).beginAtZero, undefined);
  assert.equal(K.mattAxel({ titel: "x", franNoll: true }).beginAtZero, true);
});

test("arsOptions bygger på stommen och sätter årsaxeln", () => {
  const o = K.arsOptions({ ytitel: "Antal invånare" });
  const stomme = K.diagramStomme();
  assert.equal(o.maintainAspectRatio, stomme.maintainAspectRatio);
  assert.equal(o.responsive, stomme.responsive);
  assert.deepEqual(o.interaction, stomme.interaction);
  assert.deepEqual(o.scales.x, K.kategoriAxel({ ticks: { maxRotation: 0, autoSkipPadding: 12 } }));
  assert.equal(o.scales.y.title.text, "Antal invånare");
  assert.deepEqual(o.scales.y.ticks, {}, "sidorna fyller i talformatet efteråt");
});

test("arsOptions rubricerar tooltipen med året", () => {
  const o = K.arsOptions({});
  assert.equal(o.plugins.tooltip.callbacks.title([{ label: "2025" }]), "År 2025");
});

test("arsOptions kan stänga av legenden", () => {
  assert.equal(K.arsOptions({}).plugins.legend.display, true);
  assert.equal(K.arsOptions({ legend: false }).plugins.legend.display, false);
});

/* ---------- Det merit.js och slutbetyg.js delar (#66) ---------- */

test("liggandeStaplar ritar liggande staplar utan legend", () => {
  const c = K.liggandeStaplar({
    etiketter: ["A", "B"], varden: [3, -1], farger: ["#111111", "#222222"],
    titel: "Förändring", tick: (v) => String(v), etikett: () => "x",
  });
  assert.equal(c.type, "bar");
  assert.equal(c.options.indexAxis, "y");
  assert.equal(c.options.plugins.legend.display, false);
  assert.deepEqual(c.data.labels, ["A", "B"]);
  assert.deepEqual(c.data.datasets[0].data, [3, -1]);
  assert.deepEqual(c.data.datasets[0].backgroundColor, ["#111111", "#222222"]);
  assert.equal(c.data.datasets[0].borderSkipped, "start");
  assert.equal(c.options.plugins.tooltip.callbacks.label(), "x");
});

test("liggandeStaplar: x bär siffran och baslinjen, y kategorin utan rutnät", () => {
  const c = K.liggandeStaplar({ titel: "Medelmeritvärde", tick: (v) => v + "p" });
  const { x, y } = c.options.scales;
  assert.equal(x.title.text, "Medelmeritvärde");
  assert.equal(x.title.color, K.FARG.muted);
  assert.equal(x.border.color, K.FARG.baseline);
  assert.equal(x.grid.color, K.FARG.grid);
  assert.equal(x.ticks.callback(5), "5p");
  assert.equal(y.grid.display, false);
  assert.equal(y.border.color, K.FARG.baseline);
});

test("liggandeStaplar: noll och tak bara när de ombeds", () => {
  const utan = K.liggandeStaplar({ titel: "t" }).options.scales.x;
  assert.equal("beginAtZero" in utan, false);
  assert.equal("max" in utan, false);
  const med = K.liggandeStaplar({ titel: "t", franNoll: true, max: 20 }).options.scales.x;
  assert.equal(med.beginAtZero, true);
  assert.equal(med.max, 20);
});

test("liggandeStaplar pekar som Chart.js förval, inte som tidsserierna", () => {
  assert.equal(K.liggandeStaplar({ titel: "t" }).options.interaction, undefined);
});

test("stapelhojd: trettio punkter per stapel plus marginal, aldrig under 260", () => {
  assert.equal(K.stapelhojd(1, 90), 260);
  assert.equal(K.stapelhojd(10, 90), 390);
  assert.equal(K.stapelhojd(10, 100), 400);
});

test("typserier: en linje per grupp, den första mörk, luckor som null", () => {
  const grupper = [
    { typ: "hogskoleforberedande", varden: { 2024: { medel: 250, antal: 9 } } },
    { typ: "yrkesprogram", varden: { 2023: { medel: 200, antal: 4 }, 2024: { medel: 210, antal: 5 } } },
  ];
  const s = K.typserier(grupper, [2023, 2024], "medel");
  assert.equal(s.length, 2);
  assert.equal(s[0].label, K.TYPNAMN.hogskoleforberedande);
  assert.deepEqual(s[0].data, [null, 250]);
  assert.deepEqual(s[0].antal, [null, 9]);
  assert.deepEqual(s[1].data, [200, 210]);
  assert.equal(s[0].borderColor, K.FARG.blaMork);
  assert.equal(s[1].borderColor, K.FARG.bla);
  assert.equal(s[0].spanGaps, false);
});

test("typserier läser det fält som anges och visar okänd typ som den är", () => {
  const s = K.typserier([{ typ: "okand", varden: { 2024: { betygspoang: 14.2, antal: 30 } } }],
    [2024], "betygspoang");
  assert.equal(s[0].label, "okand");
  assert.deepEqual(s[0].data, [14.2]);
});

test("medTecken: plus uppåt, riktigt minustecken nedåt", () => {
  assert.equal(K.medTecken(1.25, 1), "+1,3");
  assert.equal(K.medTecken(-0.3, 1), "\u22120,3");
  assert.equal(K.medTecken(-12, 0), "\u221212");
  assert.equal(K.medTecken(1234), "+1\u00a0234");
});

test("medTecken: noll har inget tecken", () => {
  assert.equal(K.medTecken(0, 1), "0,0");
  assert.equal(K.medTecken(0), "0");
  assert.equal(K.medTecken(-0, 1), "0,0");
});

test("medTecken: det som avrundas till noll är noll", () => {
  assert.equal(K.medTecken(-0.04, 1), "0,0");
  assert.equal(K.medTecken(0.04, 1), "0,0");
  assert.equal(K.medTecken(0.4), "0");
  assert.equal(K.medTecken(-0.4), "0");
  assert.equal(K.medTecken(0.05, 1), "+0,1");
});

test("riktning: ordet följer det avrundade talet, som tecknet", () => {
  const ord = { upp: "upp", ner: "ner", noll: "oförändrat" };
  assert.equal(K.riktning(1.2, 1, ord), "upp");
  assert.equal(K.riktning(-1.2, 1, ord), "ner");
  assert.equal(K.riktning(0, 1, ord), "oförändrat");
  assert.equal(K.riktning(-0.04, 1, ord), "oförändrat");
  assert.equal(K.riktning(0.4, 0, ord), "oförändrat");
  assert.equal(K.riktning(0.05, 1, ord), "upp");
});

test("typOptions bygger på stommen, med årsaxeln och en y-axel som inte börjar vid noll", () => {
  const titel = () => "t", etikett = () => "e";
  const o = K.typOptions("Medelmeritvärde", { title: titel, label: etikett });
  assert.deepEqual(o.interaction, K.diagramStomme().interaction);
  assert.equal(o.plugins.legend.position, "bottom");
  assert.equal(o.plugins.tooltip.callbacks.title, titel);
  assert.equal(o.plugins.tooltip.callbacks.label, etikett);
  assert.deepEqual(o.scales.x, K.kategoriAxel({ ticks: { maxRotation: 0, autoSkipPadding: 8 } }));
  assert.equal(o.scales.y.title.text, "Medelmeritvärde");
  assert.equal(o.scales.y.border.color, K.FARG.baseline);
  assert.equal(o.scales.y.beginAtZero, false);
  assert.equal(o.scales.y.grace, "10%");
  assert.equal(o.scales.y.ticks.callback(1500), K.talSv(1500));
});
