/* Enhetstest av de delade byggstenarna i docs/gemensam-*.js.

   Testerna är ett regressionsnät: de låser fast vad KIS-funktionerna
   svarar i dag, så att omskrivningar av sidskripten kan göras utan att
   någon detalj tyst ändrar sig. Facit är skrivet för hand – ingenting
   räknas fram ur koden som testas.

   Bara de rena funktionerna prövas, alltså de som svarar på indata utan
   att röra sidan. Det som ritar och bygger markup granskas i stället i
   riktig webbläsare av scripts/smoke_webbplats.js och
   scripts/tillganglighet.js.

   Körs:  node --test tests/*.js
     eller node tests/test_gemensam.js
   Kräver ingenting utöver Node (node:test ingår). */

"use strict";

const test = require("node:test");
const assert = require("node:assert");
const fs = require("node:fs");
const path = require("node:path");
const vm = require("node:vm");

/* gemensam-*.js är skrivna för webbläsaren och lägger till på window.KIS
   när de körs. Här körs de i en sandlåda med precis så mycket DOM som
   filerna rör vid när de läses in: readyState (så att uppstarten inte
   väntar på DOMContentLoaded) och de Chart.js-standarder som
   gemensam-diagram.js sätter. Tabellverktygen rör bara sidan och prövas
   i webbläsaren. Ingen webbläsare behövs. */
const ALLA = ["farger", "tal", "diagram", "axlar", "adress", "sida"];

function chartAttrapp() {
  return { defaults: { font: {}, plugins: { tooltip: {} } } };
}

function laddaKis(extra = {}, rot = undefined, filer = ALLA) {
  const dokument = {
    documentElement: rot,
    readyState: "complete",
    querySelector() { return null; },
    querySelectorAll() { return []; },
    addEventListener() {},
    createElement() { return { value: "", textContent: "" }; },
  };
  const sandlada = { document: dokument, Chart: chartAttrapp(), Intl, Date, console, ...extra };
  sandlada.window = sandlada;
  vm.createContext(sandlada);
  for (const del of filer) {
    const fil = `gemensam-${del}.js`;
    const kalla = fs.readFileSync(path.join(__dirname, "..", "docs", fil), "utf8");
    vm.runInContext(kalla, sandlada, { filename: fil });
  }
  return sandlada.KIS;
}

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
