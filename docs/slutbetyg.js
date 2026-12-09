/* Slutbetyg från Kungsbackas gymnasieskolor – läser docs/data-slutbetyg.json
   och ritar diagrammen.

   Sidan är program för program, inte skola för skola: en linje är ett
   program på Aranäsgymnasiet eller Elof Lindälvs gymnasium – övriga
   skolenheter i Skolverkets rapport sorteras bort redan i bygget. Ett
   program som flyttat mellan de två skolorna är fortfarande ett program
   och tar sina gamla år med sig. Låg samma program på två skolor
   samtidigt är det däremot två utbildningar, och då står skolan i
   namnet. Uppdelningen görs i scripts/build_slutbetyg.py.

   Rapporten gäller avgångselever på nationella program, och de
   sammanräknade avsnitten (examen, programgrupper) bygger på rapportens
   egna summeringsrader – "Nationella program", "Högskoleförberedande
   program" och "Yrkesprogram" – för de två skolornas enheter.
   Introduktionsprogrammen finns alltså inte med någonstans på sidan.

   Skriptet är delat i en fil per avsnitt (#125), från slutbetyg-grund.js
   till slutbetyg-kortsagt.js, som läses in i ordning före den här. Här
   står bara reglagen och starten. */
(function () {
  "use strict";

  var K = window.KIS;
  var TYPNAMN = K.TYPNAMN;
  var el = K.el;
  var fyllValjare = K.fyllValjare;
  var S = window.SLUTBETYGSIDA;
  var L = S.lage;
  var MATT = S.MATT;
  var arMedProgram = S.arMedProgram;
  var ritaUtveckling = S.ritaUtveckling;
  var ritaRangordning = S.ritaRangordning;
  var ritaForandring = S.ritaForandring;
  var ritaExamen = S.ritaExamen;
  var ritaTyp = S.ritaTyp;
  var initKallor = S.initKallor;
  var initSkollista = S.initSkollista;
  var initKortSagt = S.initKortSagt;
  var initMeta = S.initMeta;

  /* ---------- Reglage och start ---------- */

  function ritaAllt() {
    // Årväljaren visar bara de år som har någon redovisad utbildning i det
    // valda urvalet. Året behålls vid filterbyte om det finns kvar.
    var arVal = el("ar-valjare");
    var tidigare = arVal.value;
    fyllValjare(arVal, arMedProgram());
    if (tidigare) arVal.value = tidigare;
    if (!arVal.value && arVal.options.length) arVal.selectedIndex = 0;

    ritaUtveckling();
    ritaRangordning();
    ritaForandring();
  }

  function kopplaGruppvaljaren(data) {
    var gruppVal = el("grupp-valjare");
    fyllValjare(gruppVal, [""], function () { return "Alla nationella program"; });
    ["hogskoleforberedande", "yrkesprogram"].forEach(function (typ) {
      if (data.utbildningar.some(function (u) { return u.typ === typ; })) {
        K.laggTillAlternativ(gruppVal, [typ], function (t) { return TYPNAMN[t]; });
      }
    });
    K.kopplaValjare(gruppVal, "grupp", ritaAllt);
  }

  function kopplaMattvaljaren() {
    var mattVal = el("matt-valjare");
    MATT.forEach(function (m) {
      var o = document.createElement("option");
      o.value = m.id;
      o.textContent = m.namn;
      mattVal.appendChild(o);
    });
    K.kopplaValjare(mattVal, "matt", ritaUtveckling);
  }

  /* Årväljarens alternativ finns först när allt ritats en gång – koppla
     den till ?year= då, och rita om ifall adressraden pekade ut ett
     annat år. */
  function kopplaArvaljaren() {
    var arVal = el("ar-valjare");
    var innan = arVal.value;
    K.kopplaValjare(arVal, "year", ritaRangordning);
    if (arVal.value !== innan) ritaRangordning();
  }

  function init(data) {
    L.data = data;
    data.skolor.forEach(function (s) { L.kort[s.namn] = s.kort; });
    kopplaGruppvaljaren(data);
    kopplaMattvaljaren();
    el("valjarrad").hidden = false;

    initKortSagt();
    initMeta();
    ritaAllt();
    kopplaArvaljaren();
    ritaExamen();
    ritaTyp();
    initSkollista();
    initKallor();
  }

  K.starta("data-slutbetyg.json", {
    tomt: function (data) { return !data.utbildningar || !data.utbildningar.length; },
    tomtText: "Betygsstatistiken håller på att läsas in.",
    init: init
  });
})();
