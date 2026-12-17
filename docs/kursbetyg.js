/* Kursbetygen i gymnasiet — andelen med minst E i de gymnasiegemensamma
   kurserna per program, i kommunens skolor och i riket.
   Läser docs/data-kursbetyg.json, byggd av scripts/bygg_kursbetyg.py.

   Skriptet är delat i en fil per avsnitt, från kursbetyg-grund.js till
   kursbetyg-kortsagt.js, som läses in i ordning före den här. Här står
   bara starten. */
(function () {
  "use strict";

  var K = window.KIS;
  var el = K.el;
  var S = window.KURSSIDA;
  var L = S.lage;

  /* Förvalet är Historia 1, den kurs nämndens huvudmannarapport lyfter. */
  var FORVALD_KURS = "hi1";

  function ritaKursen() {
    S.ritaTrend();
    S.ritaProgram();
    S.ritaNian();
  }

  function kopplaKurs() {
    var valjare = el("kurs-valjare");
    K.fyllValjare(valjare, L.data.kurser.map(function (k) { return k.id; }),
      function (id) { return S.kurs(id).namn; });
    valjare.value = FORVALD_KURS;
    K.kopplaValjare(valjare, "kurs", ritaKursen);
  }

  function visaKallor() {
    K.kallista("lista-kallor", L.data.kallor, function (k) {
      return {
        titel: k.rapportTitel + ", läsåret " + k.lasar,
        detalj: k.kalla + ", hämtad " + k.hamtad + ".",
        lankar: [[k.kallaUrl, "Kungsbacka (CSV)"], [k.kallaRiketUrl, "Alla kommuner (CSV)"]]
      };
    });
  }

  function start(data) {
    L.data = data;
    var hamtad = data.kallor[data.kallor.length - 1].hamtad;
    K.visaMeta({ kalla: "Skolverket, utbildningsstatistik",
      period: S.lasar(data.ar[0]) + "–" + S.lasar(S.sistaAr()),
      senaste: S.lasar(S.sistaAr()), hamtad: hamtad });
    S.kortSagt();
    kopplaKurs();
    S.kopplaAr();
    ritaKursen();
    S.ritaMatris();
    visaKallor();
    ["trend", "matris", "program", "nian", "kallor", "om"].forEach(function (id) {
      el("sektion-" + id).hidden = false;
    });
    el("om-uppdaterad").textContent = "Datat på den här sidan hämtades " + hamtad + ".";
  }

  K.starta(S.DATAFIL, { init: start });
})();
