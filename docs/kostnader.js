/* Kostnad per elev i grundskolan — Kungsbacka och riket, i fasta priser.
   Läser docs/data-kostnader.json, byggd av scripts/build_kostnader.py ur
   Kolada (kostnaderna) och SCB (konsumentprisindex).

   Sidans genomgående val är *måttet*: kostnaden för de elever som bor i
   kommunen, eller kostnaden för kommunens egna skolor. De två svarar på
   olika frågor och får aldrig ritas i samma linje. Valet ligger i
   adressen (?matt=), så att en länk ger samma vy.

   Skriptet är delat i en fil per avsnitt (#133), från kostnader-grund.js
   till kostnader-kortsagt.js, som läses in i ordning före den här. Här
   står bara starten. */
(function () {
  "use strict";

  var K = window.KIS;
  var el = K.el;
  var S = window.KOSTNADSSIDA;
  var L = S.lage;
  var DATAFIL = S.DATAFIL;
  var ritaSlag = S.ritaSlag;
  var fyllValjare = S.fyllValjare;
  var beskrivMatt = S.beskrivMatt;
  var ritaOm = S.ritaOm;
  var kortSagt = S.kortSagt;
  var visaKallor = S.visaKallor;

  /* ---------- Start ---------- */

  function visaMetaraden(d) {
    K.visaMeta({
      kalla: d.kalla,
      period: d.ar[0] + "–" + d.ar[d.ar.length - 1],
      senaste: String(d.ar[d.ar.length - 1]),
      hamtad: d.hamtad
    });
  }

  function start(inlast) {
    L.data = inlast;
    visaMetaraden(L.data);
    fyllValjare();
    beskrivMatt();
    kortSagt();
    /* Måttväljaren kopplas till ?matt= innan första ritningen. Kopplingen
       läser adressraden och ställer väljaren, men ritar inte om av sig
       själv – ritades sidan först stod väljaren på det delade måttet
       medan diagrammen visade förvalet. Samma ordning som på de andra
       sidorna. */
    K.kopplaValjare(el("matt-valjare"), "matt", ritaOm);
    ritaOm();
    ritaSlag();
    visaKallor();

    ["matt", "fast", "riket", "index", "forandring", "slag", "kallor", "om"]
      .forEach(function (id) {
        var s = el("sektion-" + id);
        if (s) s.hidden = false;
      });

    var upp = el("om-uppdaterad");
    if (upp) {
      upp.textContent = "Kostnaderna hämtades " + L.data.hamtad +
        " och konsumentprisindex " + L.data.kpiHamtad + ".";
    }
  }

  K.starta(DATAFIL, { init: start });
})();
