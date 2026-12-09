/* Från nian till gymnasiet — "Kort sagt" och källorna. Alla nian-filer
   delar läget och hjälparna genom window.NIANSIDA. */
(function () {
  "use strict";

  var K = window.KIS;
  var el = K.el;
  var esc = K.esc;
  var sakerUrl = K.sakerUrl;
  var S = window.NIANSIDA;
  var L = S.lage;
  var pct = S.pct;
  var num = S.num;
  var sistaMed = S.sistaMed;
  var forstaMed = S.forstaMed;

  /* ---------- Kort sagt, källor och start ---------- */

  function kortSagt() {
    var n = L.data.nian[L.data.nian.length - 1];
    var n0 = forstaMed(L.data.nian, "andelBehorigYrkes");
    var s = sistaMed(L.data.start, "examen3");
    var e = L.data.examen[L.data.examen.length - 1];
    var p = L.data.pendling[L.data.pendling.length - 1].gymnasiet;

    var punkter = [
      "Läsåret " + esc(n.lasar) + " var <strong>" + pct(n.andelBehorigYrkes) +
        "</strong> av niondeklassarna i Kungsbacka behöriga till gymnasiets " +
        "yrkesprogram, mot " + pct(n0.andelBehorigYrkes) + " läsåret " +
        esc(n0.lasar) + ".",
      "Av dem som började ett nationellt gymnasieprogram i kommunen " + esc(s.ar) +
        " hade <strong>" + pct(s.examen3) + "</strong> examen inom tre år.",
      "Avgångseleverna " + esc(e.ar) + " hade en genomsnittlig betygspoäng på " +
        "<strong>" + num(e.betygspoang) + "</strong> av " + esc(L.data.poangMax) +
        ", och " + pct(e.andelExamen) + " tog examen.",
      "<strong>" + pct(p.andelUt) + "</strong> av kommunens gymnasieelever " +
        "läser i en annan kommun, och " + pct(p.andelInAvEleverna) +
        " av eleverna i kommunens gymnasieskolor kommer utifrån &ndash; " +
        "mätpunkterna ovan följer alltså inte samma individer."
    ];
    K.visaKortSagt(punkter);
  }

  function visaKallor() {
    var grupper = {};
    L.data.kallor.forEach(function (k) {
      (grupper[k.rapportTitel] = grupper[k.rapportTitel] || []).push(k);
    });
    el("kallgrupper").innerHTML = Object.keys(grupper).map(function (titel) {
      var rader = grupper[titel].slice().reverse();
      return "<details><summary>" + esc(titel) + " (" + rader.length +
        " år)</summary><ul class=\"kallista\">" +
        rader.map(function (k) {
          var url = sakerUrl(k.kallaUrl);
          var text = esc(k.lasar || k.ar);
          return "<li>" +
            (url ? '<a href="' + url + '">' + text + "</a>" : text) +
            " &ndash; " + esc(k.kalla) + ", hämtad " +
            esc(k.hamtad) + ".</li>";
        }).join("") + "</ul></details>";
    }).join("");
  }

  S.kortSagt = kortSagt;
  S.visaKallor = visaKallor;
})();
