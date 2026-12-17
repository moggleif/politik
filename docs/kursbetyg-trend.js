/* Kursbetygen i gymnasiet — avsnitt 1, en kurs över tid för
   programgrupperna, i kommunens skolor och i riket. */
(function () {
  "use strict";

  var K = window.KIS;
  var el = K.el;
  var esc = K.esc;
  var talSv = K.talSv;
  var S = window.KURSSIDA;
  var L = S.lage;

  /* Programgrupperna i diagrammet: färgen skiljer grupperna, streckningen
     kommunen från riket. */
  var GRUPPER = [
    { namn: "Yrkesprogram", kort: "yrkesprogram", farg: 1 },
    { namn: "Högskoleförberedande program", kort: "högskoleförberedande", farg: 0 }
  ];

  function serie(g, kursId, riket) {
    var p = S.program(g.namn);
    var namn = (riket ? "Riket, " : "Kungsbacka, ") + g.kort;
    var s = K.linjeSerie(namn, K.PALETT[g.farg],
      L.data.ar.map(function (a) { return S.andel(p, a, kursId, riket); }),
      riket ? [7, 4] : []);
    s.pointRadius = 3;
    s.pointStyle = riket ? "rect" : "circle";
    s.antal = L.data.ar.map(function (a) { return S.antal(p, a, riket); });
    return s;
  }

  function serier(kursId) {
    var ut = [];
    GRUPPER.forEach(function (g) {
      ut.push(serie(g, kursId, false), serie(g, kursId, true));
    });
    return ut;
  }

  function etikett(it) {
    return S.pekrad(it.dataset.label, it.parsed.y, it.dataset.antal[it.dataIndex]);
  }

  function ritaDiagram(kursId) {
    var opt = K.arsOptions({ ytitel: "Andel med minst E (%)", etikett: etikett });
    opt.plugins.tooltip.callbacks.title = function (it) { return "Läsåret " + it[0].label; };
    opt.scales.y.suggestedMax = 100;
    K.rita("diagram-trend", {
      type: "line",
      data: { labels: L.data.ar.map(S.lasar), datasets: serier(kursId) },
      options: opt
    }, 380);
  }

  function antalRad() {
    var a = S.sistaAr();
    return "Antal avgångselever i kommunens skolor läsåret " + esc(S.lasar(a)) + ": " +
      GRUPPER.map(function (g) {
        return g.kort + " " + talSv(S.antal(S.program(g.namn), a, false), 0);
      }).join(", ") + ". Peka på en punkt för antalet ett annat läsår.";
  }

  function tabell(kursId) {
    var rubriker = [];
    GRUPPER.forEach(function (g) {
      rubriker.push("Kungsbacka, " + g.kort, "Elever", "Riket, " + g.kort);
    });
    var lasar = L.data.ar.map(S.lasar);
    K.arstabell("tabell-trend", rubriker, lasar, function (t) {
      var a = L.data.ar[lasar.indexOf(t)];
      var celler = [];
      GRUPPER.forEach(function (g) {
        var p = S.program(g.namn);
        celler.push(S.andelCell(p, a, kursId), K.visaTal(S.antal(p, a, false), 0),
          K.visaTal(S.andel(p, a, kursId, true), 1));
      });
      return celler;
    });
  }

  function ritaTrend() {
    var k = S.kurs(el("kurs-valjare").value);
    ritaDiagram(k.id);
    el("antal-trend").innerHTML = antalRad();
    el("kalla-trend").textContent = "Källa: Skolverket, avgångselever per kommun och " +
      "program. Kungsbacka: kommunens egna skolor. Riket: alla kommuner, vägda med " +
      "antalet elever. Kurs: " + k.namn + ".";
    tabell(k.id);
  }

  S.ritaTrend = ritaTrend;
})();
