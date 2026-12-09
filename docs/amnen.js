/* Slutbetyg per ämne i årskurs 9 — hela Kungsbacka kommun.
   Två mått med olika skalor hålls isär: betygspoäng (0–20) och andelen
   med godkänt (0–100 %) visas aldrig i samma diagram.
   Läser docs/data-amnesbetyg.json, byggd av scripts/build_amnesbetyg.py.

   Skriptet är delat i en fil per avsnitt (#134), från amnen-grund.js till
   amnen-kortsagt.js, som läses in i ordning före den här. Här står bara
   starten. */
(function () {
  "use strict";

  var K = window.KIS;
  var el = K.el;
  var esc = K.esc;
  var S = window.AMNESSIDA;
  var L = S.lage;
  var DATAFIL = S.DATAFIL;
  var lasar = S.lasar;
  var ritaRangordning = S.ritaRangordning;
  var fyllValjare = S.fyllValjare;
  var ritaAmne = S.ritaAmne;
  var ritaAlla = S.ritaAlla;
  var sattAllaSynliga = S.sattAllaSynliga;
  var ritaPoang = S.ritaPoang;
  var ritaGodkant = S.ritaGodkant;
  var ritaKon = S.ritaKon;
  var kortSagt = S.kortSagt;
  var noter = S.noter;

  function visaKallor(kallor) {
    var lista = el("lista-kallor");
    if (!lista) return;
    lista.innerHTML = kallor.slice().reverse().map(function (k) {
      return "<li>" + K.lankadKalla(k.kallaUrl, k.rapportTitel + ", läsåret " + k.lasar) +
        " &ndash; " + esc(k.kalla) + ", hämtad " + esc(k.hamtad) + ".</li>";
    }).join("");
  }

  /* Ämnesväljaren kopplas till ?amne= före första ritningen, och
     knapparna visar eller döljer alla linjer i diagrammet med alla ämnen. */
  function kopplaValjarna() {
    fyllValjare();
    K.kopplaValjare(el("amne-valjare"), "amne", ritaAmne);
    el("knapp-visa-alla").addEventListener("click", function () {
      sattAllaSynliga(true);
    });
    el("knapp-dolj-alla").addEventListener("click", function () {
      sattAllaSynliga(false);
    });
  }

  /* Ritar avsnitten och ger sektionerna som ska visas; avsnittet om
     flickor och pojkar bara när det fanns något att rita. */
  function ritaAvsnitten() {
    [kortSagt, noter, ritaRangordning].forEach(function (f) { f(); });
    kopplaValjarna();
    [ritaAmne, ritaAlla, ritaPoang, ritaGodkant].forEach(function (f) { f(); });
    var sektioner = ["rang", "amne", "alla", "poang", "godkant", "kallor", "om"];
    if (ritaKon()) sektioner.push("kon");
    return sektioner;
  }

  function start(data) {
    L.data = data;
    var sista = L.data.sammanfattning[L.data.sammanfattning.length - 1];
    var hamtad = (L.data.kallor[L.data.kallor.length - 1] || {}).hamtad;
    K.visaMeta({
      kalla: "Skolverket, utbildningsstatistik",
      period: lasar(L.data.ar[0]) + "–" + lasar(sista.ar),
      senaste: lasar(sista.ar),
      hamtad: hamtad
    });
    ritaAvsnitten().forEach(function (id) {
      var s = el("sektion-" + id);
      if (s) s.hidden = false;
    });
    visaKallor(L.data.kallor);
    var upp = el("om-uppdaterad");
    if (upp) upp.textContent = "Datat på den här sidan hämtades " + hamtad + ".";
  }

  K.starta(DATAFIL, { init: start });
})();
