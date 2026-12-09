/* Kommunfullmäktiges inspelade möten — längd, visningar, ärenden och
   inlägg, med länk till varje inspelning.
   Läser docs/data-fullmaktige.json, byggd av scripts/build_fullmaktige.py
   ur kommunens sida om webbsändningarna, Screen9-sändningarna och
   YouTube-spellistan.

   Sidans delar ligger i fullmaktige-grund.js (data, tid och datum),
   -moten.js, -langd.js, -visningar.js, -partier.js och -text.js; här
   startas sidan. Sidans enda reglage är mötet vars dagordning visas.
   Valet ligger i adressen (?mote=2026-08-11), så att en länk ger samma
   vy. */
(function () {
  "use strict";

  var K = window.KIS;
  var S = window.FMSIDA;
  var el = K.el;
  var datumSv = K.datumSv;

  var DATAFIL = "data-fullmaktige.json";

  function visaMeta() {
    var moten = S.inspelade();
    K.visaMeta({
      kalla: "Kungsbacka kommun, Screen9 och YouTube",
      period: moten[0].datum.slice(0, 4) + "–" + moten[moten.length - 1].datum.slice(0, 4),
      senaste: datumSv(moten[moten.length - 1].datum),
      hamtad: S.data.hamtad.kommunsidan
    });
  }

  function kopplaMotet() {
    var valjare = el("mote-valjare");
    K.fyllValjare(valjare, S.motenMedArenden().map(function (m) { return m.datum; }), datumSv);
    K.kopplaValjare(valjare, "mote", S.ritaArenden);
    S.ritaArenden();
  }

  function start(inlast) {
    S.data = inlast;
    visaMeta();
    K.visaKortSagt(S.kortSagtPunkter());
    S.ritaMoten();
    S.ritaLangd();
    S.ritaVisningar();
    kopplaMotet();
    S.ritaPartier();
    S.visaKallor();

    ["moten", "langd", "visningar", "arenden", "partier", "kallor", "om"]
      .forEach(function (id) { el("sektion-" + id).hidden = false; });

    el("om-uppdaterad").textContent = "Uppgifterna hämtades " + inlast.hamtad.kommunsidan +
      ". Visningarna på YouTube är en ögonblicksbild från det tillfället.";
  }

  K.starta(DATAFIL, { init: start });
})();
