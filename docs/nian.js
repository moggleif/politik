/* Från nian till gymnasiet — Kungsbacka kommun.
   Tre mätpunkter på samma årtal: slutbetyget i årskurs 9 år X,
   genomströmningen för dem som började gymnasiet hösten år X, och
   avgångsbetygen år X+3. Måtten har olika skalor (meritvärde 0–340,
   andelar 0–100 %, betygspoäng 0–20) och visas därför aldrig i samma
   diagram. Läser docs/data-nian-gymnasiet.json, byggd av
   scripts/build_nian_gymnasiet.py.

   Skriptet är delat i en fil per avsnitt (#132), från nian-grund.js
   till nian-kortsagt.js, som läses in i ordning före den här. Här står
   bara starten. */
(function () {
  "use strict";

  var K = window.KIS;
  var el = K.el;
  var S = window.NIANSIDA;
  var L = S.lage;
  var DATAFIL = S.DATAFIL;
  var ritaMerit = S.ritaMerit;
  var ritaBehorighet = S.ritaBehorighet;
  var ritaGenomstromning = S.ritaGenomstromning;
  var ritaPoang = S.ritaPoang;
  var ritaExamen = S.ritaExamen;
  var ritaKedjan = S.ritaKedjan;
  var ritaPendling = S.ritaPendling;
  var fyllProgramValjare = S.fyllProgramValjare;
  var ritaProgram = S.ritaProgram;
  var kortSagt = S.kortSagt;
  var visaKallor = S.visaKallor;

  /* Senaste hämtningen bland källorna. */
  function senastHamtad(kallor) {
    return kallor.reduce(function (a, k) {
      return k.hamtad > a ? k.hamtad : a;
    }, "");
  }

  function ritaAvsnitten() {
    kortSagt();
    ritaMerit();
    ritaBehorighet();
    ritaGenomstromning();
    ritaPoang();
    ritaExamen();
    ritaKedjan();
    ritaPendling();
    fyllProgramValjare();
    K.kopplaValjare(el("program-valjare"), "program", ritaProgram);
    ritaProgram();
    visaKallor();
  }

  function start(data) {
    L.data = data;
    var n = L.data.nian[L.data.nian.length - 1];
    var hamtad = senastHamtad(L.data.kallor);

    K.visaMeta({
      kalla: "Skolverket, utbildningsstatistik",
      period: L.data.nian[0].lasar + "–" + n.lasar,
      senaste: n.lasar,
      hamtad: hamtad
    });

    ritaAvsnitten();

    ["nian", "gymnasiet", "kedjan", "pendling", "program",
     "kallor", "om"].forEach(function (id) {
      var s = el("sektion-" + id);
      if (s) s.hidden = false;
    });

    var upp = el("om-uppdaterad");
    if (upp) upp.textContent = "Datat på den här sidan hämtades " + hamtad + ".";
  }

  K.starta(DATAFIL, { init: start });
})();
