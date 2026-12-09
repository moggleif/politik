/* Enhetstest av de delar i docs/gemensam-*.js som kopplar sig till ett
   diagram, en väljare eller sidans uppstart (#122): regimmarkeringens
   plats, vilka serier som tonas, vilket värde en väljare får ur
   adressraden och vad uppstarten ger sidan. Diagrammet, väljaren och
   webbläsaren är attrapper med precis det som koden rör vid.

   Körs:  node --test tests/*.js */

"use strict";

const test = require("node:test");
const assert = require("node:assert");
const fs = require("node:fs");
const path = require("node:path");
const vm = require("node:vm");
const { URLSearchParams } = require("node:url");

function laddaKis(extra = {}) {
  const sandlada = {
    document: { readyState: "complete", getElementById: () => null },
    Chart: { defaults: { font: {}, plugins: { tooltip: {} } } },
    Intl, Date, console, Promise, URLSearchParams,
    ...extra,
  };
  sandlada.window = sandlada;
  vm.createContext(sandlada);
  for (const del of ["farger", "tal", "diagram", "adress", "sida"]) {
    const fil = `gemensam-${del}.js`;
    vm.runInContext(fs.readFileSync(path.join(__dirname, "..", "docs", fil), "utf8"),
      sandlada, { filename: fil });
  }
  return sandlada;
}

const K = laddaKis().KIS;

/* ---------- Regimmarkeringen ---------- */

function ritytaAttrapp() {
  const ingenting = () => {};
  return new Proxy({ measureText: () => ({ width: 10 }) }, {
    get: (mal, namn) => (namn in mal ? mal[namn] : ingenting),
    set: () => true,
  });
}

function diagramMedAr(ar) {
  return {
    scales: {
      x: { getLabels: () => ar.map(String), getPixelForValue: (i) => 100 + 10 * i },
      y: {},
    },
    chartArea: { top: 0, bottom: 100, left: 0, right: 300 },
    ctx: ritytaAttrapp(),
  };
}

test("regimmarkeringen hamnar mitt emellan året före och året själv", () => {
  const diagram = diagramMedAr([2020, 2021, 2022]);
  K.regimmarkering([{ vid: 2022, text: "Reform" }]).beforeDatasetsDraw(diagram);
  assert.deepEqual(JSON.parse(JSON.stringify(diagram.$regimmarkeringar)), [{ vid: 2022, px: 115 }]);
});

test("regimmarkeringen på första året ligger på året, och ett okänt år ritas inte", () => {
  const diagram = diagramMedAr([2020, 2021]);
  K.regimmarkering([{ vid: 2020 }, { vid: 2019 }]).beforeDatasetsDraw(diagram);
  assert.deepEqual(JSON.parse(JSON.stringify(diagram.$regimmarkeringar)), [{ vid: 2020, px: 100 }]);
});

/* ---------- Tonade linjer ---------- */

function toningsdiagram() {
  const diagram = {
    data: { datasets: [
      { borderColor: "#ff0000", backgroundColor: "#ff0000", borderWidth: 2 },
      { borderColor: "#0000ff", backgroundColor: "#0000ff", borderWidth: 2 },
    ] },
    options: { plugins: { legend: {} } },
    canvas: { addEventListener() {} },
    update() {},
  };
  K.aktiveraToning(diagram);
  return diagram;
}

test("pekning på en serie tonar de andra och gör den valda bredare", () => {
  const diagram = toningsdiagram();
  diagram.options.plugins.legend.onHover(null, { datasetIndex: 0 });
  const [vald, annan] = diagram.data.datasets;
  assert.equal(vald.borderColor, "#ff0000");
  assert.equal(vald.borderWidth, 3);
  assert.equal(annan.borderColor, "rgba(0,0,255,0.14)");
  assert.equal(annan.borderWidth, 2);
});

test("när pekaren lämnar förklaringen återställs alla serier", () => {
  const diagram = toningsdiagram();
  diagram.options.plugins.legend.onHover(null, { datasetIndex: 1 });
  diagram.options.plugins.legend.onLeave();
  assert.deepEqual(diagram.data.datasets.map((ds) => [ds.borderColor, ds.borderWidth]),
    [["#ff0000", 2], ["#0000ff", 2]]);
});

test("pekning långt från närmaste punkt tonar ingenting", () => {
  const diagram = toningsdiagram();
  diagram.getElementsAtEventForMode = () => [{ datasetIndex: 1, element: { x: 0, y: 0 } }];
  diagram.options.onHover({ x: 100, y: 0 });
  assert.equal(diagram.data.datasets[0].borderColor, "#ff0000");
  diagram.options.onHover({ x: 10, y: 0 });
  assert.equal(diagram.data.datasets[0].borderColor, "rgba(255,0,0,0.14)");
});

/* ---------- Väljaren och adressraden ---------- */

function valjarMiljo(sok) {
  const lyssnare = {};
  const sandlada = laddaKis({
    location: { search: sok, pathname: "/sida.html", hash: "" },
    history: { pushState() {}, replaceState() {} },
    addEventListener: (typ, fn) => { lyssnare[typ] = fn; },
  });
  const valjare = {
    value: "Matematik",
    options: [{ value: "Bild" }, { value: "Matematik" }, { value: "Engelska åk 9" }],
    addEventListener: (typ, fn) => { lyssnare["valjare-" + typ] = fn; },
  };
  const ritningar = [];
  sandlada.KIS.kopplaValjare(valjare, "amne", () => ritningar.push(valjare.value));
  return { sandlada, valjare, lyssnare, ritningar };
}

test("väljaren får värdet ur adressraden, matchat som slug", () => {
  const { valjare } = valjarMiljo("?amne=engelska-ak-9");
  assert.equal(valjare.value, "Engelska åk 9");
});

test("bakåt till en adress utan nyckeln ger sidans förval, inte första alternativet", () => {
  const { sandlada, valjare, lyssnare, ritningar } = valjarMiljo("?amne=bild");
  assert.equal(valjare.value, "Bild");
  sandlada.location.search = "";
  lyssnare.popstate();
  assert.equal(valjare.value, "Matematik");
  assert.deepEqual(ritningar, ["Matematik"]);
});

test("bakåt till samma värde ritar inte om", () => {
  const { lyssnare, ritningar } = valjarMiljo("");
  lyssnare.popstate();
  assert.deepEqual(ritningar, []);
});

/* ---------- Uppstarten ---------- */

function starta(filer, alternativ) {
  const status = { innerHTML: "", hidden: true };
  const sandlada = laddaKis({
    fetch: (fil) => Promise.resolve(fil in filer
      ? { ok: true, json: () => Promise.resolve(filer[fil]) }
      : { ok: false, status: 404 }),
  });
  sandlada.document.getElementById = (id) => (id === "status" ? status : null);
  return new Promise((klar) => {
    sandlada.KIS.starta("data.json", {
      ...alternativ,
      init: (...arg) => klar({ arg, status }),
      vidTomt: () => klar({ status }),
    });
    setTimeout(() => klar({ status }), 50);
  });
}

test("uppstarten ger init datat, jämförelsen och sidofilerna, null där de saknas", async () => {
  const { arg } = await starta({ "data.json": { a: 1 }, "z.json": { z: 1 } },
    { jamforfil: "j.json", extrafiler: { z: "z.json", y: "y.json" } });
  assert.deepEqual(JSON.parse(JSON.stringify(arg)), [{ a: 1 }, null, { z: { z: 1 }, y: null }]);
});

test("uppstarten visar att datat inte är på plats och kör det som ändå går", async () => {
  const { status } = await starta({ "data.json": {} },
    { tomt: () => true, tomtText: "Vänta." });
  assert.match(status.innerHTML, /inte på plats ännu.*Vänta\. Titta gärna/);
  assert.equal(status.hidden, false);
});

test("uppstarten visar felet när sidans egen datafil inte går att läsa", async () => {
  const { status } = await starta({}, {});
  assert.match(status.innerHTML, /Kunde inte läsa in datat.*HTTP 404 \(data\.json\)/);
});
