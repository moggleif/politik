/* Feriejobb för gymnasieettorna — sökande, tillsatta jobb och anmälda
   platser år för år, feriearbetarnas svar i kommunens enkät och de
   sommarjobb för unga som Vård & Omsorg har utöver feriejobben.
   Läser docs/data-feriejobb.json, byggd av scripts/build_feriejobb.py
   ur data/feriejobb/uppgifter.json.

   Sidans delar ligger i feriejobb-grund.js (data och talens text),
   -diagram.js, -tabeller.js, -sommarjobb.js och -text.js; här startas
   sidan. */
(function () {
  "use strict";

  var K = window.KIS;
  var S = window.FERIESIDA;
  var el = K.el;
  var datumSv = K.datumSv;

  var DATAFIL = "data-feriejobb.json";

  function start(inlast) {
    var data = S.data = inlast;

    K.visaMeta({
      kalla: "Nämndernas handlingar, Kungsbacka kommun, och Kolada",
      period: data.ar[0] + "–" + data.ar[data.ar.length - 1],
      hamtad: datumSv(data.hamtad)
    });

    K.visaKortSagt(S.kortSagtPunkter());
    S.ritaUtveckling();
    S.ritaTabell();
    S.ritaForvaltningar();
    S.ritaEnkat();
    S.ritaSommarjobb();
    S.visaOsakerheter();
    S.visaKallor();
    ["utveckling", "forvaltningar", "enkat", "sommarjobb", "osakerheter", "kallor", "om"].forEach(function (id) {
      el("sektion-" + id).hidden = false;
    });
    el("om-uppdaterad").textContent = "Talen lästes in " + datumSv(data.hamtad) + ".";
  }

  K.starta(DATAFIL, { init: start });
})();
