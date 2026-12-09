/* Meritvärden på Kungsbackas gymnasieskolor – läser docs/data-meritvarden.json
   och ritar diagrammen. Enheten är programmet, inte skolan: kommunen flyttar
   program mellan sina två gymnasieskolor, och en serie per skola skulle brytas
   av en organisationsförändring i stället för av att utbildningen ändrats.
   Skolan skrivs bara ut när samma program gått på båda skolorna samma år.

   Skriptet är delat i en fil per avsnitt (#126), från merit-grund.js till
   merit-kortsagt.js, som läses in i ordning före den här. Här står bara
   starten. */
(function () {
  "use strict";

  var K = window.KIS;
  var el = K.el;
  var fyllValjare = K.fyllValjare;
  var S = window.MERITSIDA;
  var L = S.lage;
  var ritaUtveckling = S.ritaUtveckling;
  var ritaRangordning = S.ritaRangordning;
  var ritaForandring = S.ritaForandring;
  var ritaKonkurrens = S.ritaKonkurrens;
  var ritaTyp = S.ritaTyp;
  var initKallor = S.initKallor;
  var initKortSagt = S.initKortSagt;
  var initMeta = S.initMeta;

  /* ---------- Reglage och start ---------- */

  function init(data) {
    L.data = data;

    var programVal = el("program-valjare");
    fyllValjare(programVal, [""], function () { return "Alla program"; });
    K.laggTillAlternativ(programVal,
      L.data.program.map(function (p) { return p.etikett; }));
    K.kopplaValjare(programVal, "program", ritaUtveckling);

    var arVal = el("ar-valjare");
    fyllValjare(arVal, data.ar.slice().reverse());
    K.kopplaValjare(arVal, "year", ritaRangordning);

    el("sektion-utveckling").hidden = false;

    initKortSagt();
    initMeta();
    ritaUtveckling();
    ritaRangordning();
    ritaForandring();
    ritaKonkurrens();
    ritaTyp();
    initKallor();
  }

  K.starta("data-meritvarden.json", {
    tomt: function (data) { return !data.program || !data.program.length; },
    tomtText: "Antagningsstatistiken håller på att läsas in.",
    init: init
  });
})();
