/* Grundskolorna i årskurs 9, skola för skola.
   Läser docs/data-grundskolor.json, byggd av scripts/build_grundskolor.py.

   Måtten har olika skalor – andelar 0–100 % och meritvärde 0–340 – och
   visas därför aldrig i samma diagram: ett mått i taget, med en väljare.

   Serierna skiljs åt med färg *och* punktform (K.serieStilPunkt). Den
   streckade linjen är reserverad för kopplingen mellan en skola som gått
   upp i en annan och efterträdaren, och används aldrig för att skilja
   två skolor åt.

   Skriptet är delat i en fil per del (#134), från grundskolor-grund.js
   till grundskolor-kortsagt.js, som läses in i ordning före den här. Här
   står bara starten. */
(function () {
  "use strict";

  var K = window.KIS;
  var el = K.el;
  var S = window.SKOLSIDA;
  var L = S.lage;
  var DATAFIL = S.DATAFIL;
  var MATT = S.MATT;
  var VISA = S.VISA;
  var sistaAr = S.sistaAr;
  var lasar = S.lasar;
  var sattAllaSynliga = S.sattAllaSynliga;
  var ritaTrend = S.ritaTrend;
  var ritaSenaste = S.ritaSenaste;
  var ritaSkolor = S.ritaSkolor;
  var kortSagt = S.kortSagt;
  var noter = S.noter;

  /* Väljarna fylls och kopplas till adressraden (?matt=, ?visa=) före
     första ritningen; knapparna döljer eller visar alla linjer. */
  function kopplaValjarna() {
    K.fyllValjare(el("matt-valjare"), MATT.map(function (m) { return m.id; }),
      function (id) { return MATT.filter(function (m) { return m.id === id; })[0].namn; });
    K.fyllValjare(el("visa-valjare"), VISA.map(function (v) { return v.id; }),
      function (id) { return VISA.filter(function (v) { return v.id === id; })[0].namn; });
    K.kopplaValjare(el("matt-valjare"), "matt", ritaTrend);
    K.kopplaValjare(el("visa-valjare"), "visa", ritaTrend);
    el("knapp-dolj-alla").addEventListener("click", function () { sattAllaSynliga(false); });
    el("knapp-visa-alla").addEventListener("click", function () { sattAllaSynliga(true); });
  }

  function visaKallor(kallor) {
    K.kallista("lista-kallor", kallor, function (k) {
      return {
        titel: "Läsåret " + k.lasar,
        detalj: k.kalla + ", hämtad " + k.hamtad,
        lankar: (k.rapporter || []).map(function (r) {
          return [r.kallaUrl, r.rapportTitel];
        })
      };
    });
  }

  function start(data) {
    L.data = data;
    L.data.skolor.forEach(function (s, i) { L.skola[s.id] = s; L.stilnr[s.id] = i; });
    var kallor = L.data.kallor || [];
    var senaste = kallor[kallor.length - 1] || {};
    K.visaMeta({
      kalla: "Skolverket, utbildningsstatistik",
      period: lasar(L.data.ar[0]) + "–" + lasar(sistaAr()),
      senaste: lasar(sistaAr()),
      hamtad: senaste.hamtad
    });
    kopplaValjarna();
    [kortSagt, noter, ritaTrend, ritaSenaste, ritaSkolor].forEach(function (f) { f(); });
    visaKallor(kallor);
    el("om-uppdaterad").textContent = "Datat på den här sidan hämtades " +
      (senaste.hamtad || "") + ".";
    ["trend", "senaste", "skolor", "kallor", "om"].forEach(function (id) {
      el("sektion-" + id).hidden = false;
    });
  }

  K.starta(DATAFIL, { init: start });
})();
