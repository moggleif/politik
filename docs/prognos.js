/* Prognoskollen — läser en datafil och ritar diagrammen.
   Vilken fil och vilket ord som används om de räknade personerna styrs
   från sidans <body data-datafil="…" data-enhet="…" data-enhet-lang="…">,
   så att samma kod driver både totalsidan och åldersgruppssidan – och
   både Kungsbackas och Varbergs sidor. Kommunens namn läses ur datafilen.

   Skriptet är delat i en fil per sektion (#127), från prognos-grund.js
   till prognos-kortsagt.js, som läses in i ordning före den här. Här
   står bara starten. */
(function () {
  "use strict";

  var K = window.KIS;
  var visaStatus = K.visaStatus;
  var S = window.PROGNOSSIDA;
  var DATAFIL = S.DATAFIL;
  var JAMFORFIL = S.JAMFORFIL;
  var initMalar = S.initMalar;
  var initAvstand = S.initAvstand;
  var initSkevhet = S.initSkevhet;
  var initSpagetti = S.initSpagetti;
  var initUtfall = S.initUtfall;
  var initKallor = S.initKallor;
  var initNotArgangar = S.initNotArgangar;
  var initMeta = S.initMeta;
  var initKortSagt = S.initKortSagt;

  /* ---------- Start ---------- */

  K.starta(DATAFIL, {
    jamforfil: JAMFORFIL,
    tomt: function (data) { return !data.prognoser || !data.prognoser.length; },
    tomtText: "Prognossiffrorna håller på att samlas in.",
    vidTomt: function (data) { if (data.utfallMeta) initKallor(data); },
    init: function (data, jamfor) {
      var antalJamforelser = data.prognoser.reduce(function (n, p) {
        return n + Object.keys(p.avvikelser || {}).length;
      }, 0);
      if (!antalJamforelser) {
        visaStatus("<strong>Jämförelserna är inte klara ännu.</strong> För att kunna " +
          "visa hur väl prognoserna slagit in behövs äldre prognosrapporter, som " +
          "gäller år där facit redan finns. De samlas in nu. Så länge visas " +
          "kommunens senaste prognos tillsammans med den faktiska utvecklingen.");
      }
      initKortSagt(data, jamfor);
      initNotArgangar(data, jamfor);
      initMeta(data);
      initMalar(data);
      initAvstand(data);
      initSkevhet(data);
      /* Kohortsektionerna finns bara på 16–19-sidan; den läser in
         kohort.js, som registrerar initieraren. */
      if (K.kohortInit) K.kohortInit(data);
      initSpagetti(data);
      initUtfall(data);
      initKallor(data);
    }
  });
})();
