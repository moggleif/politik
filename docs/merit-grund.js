/* Meritvärden på Kungsbackas gymnasieskolor — reformerna och sidans läge
   och hjälpare. Alla merit-filer delar läget och hjälparna genom
   window.MERITSIDA. */
(function () {
  "use strict";

  var K = window.KIS;

  /* Sidans läge, som alla merit-filer delar: datafilen när den är
     inläst. */
  var S = window.MERITSIDA = {
    lage: {
      data: null
    }
  };
  var L = S.lage;

  /* Färger, kategorisk palett (validerad för färgblindhet), talformat
     och diagraminställningar delas med de andra sidorna via gemensam-*.js.
     Serierna skiljs inte bara med färg utan också med punktform, och
     efter åtta serier med streckning. */

  /* Reformer i det som mäts, markerade men inte borträknade. Serien delas
     inte: vilka utbildningar som ändrats "på riktigt" är en bedömning av
     innehåll som antagningsstatistiken inte innehåller. Datat kan inte
     skilja reformens verkan från elevernas, och sidan påstår därför
     ingenting om den. Åren är de första antagningsomgångarna under
     respektive reform i GR:s rapporter. */
  var GYMNASIEREFORMER = [
    { vid: 2022, text: "Gy21" },
    { vid: 2025, text: "Gy25" }
  ];

  /* ---------- Gemensamt ---------- */

  /* Årsskalan och de år som saknar rapport delas med slutbetygssidan via
     gemensam-*.js; wrapparna skickar in sidans egen årslista. */
  function arsskala() { return K.arsskala(L.data.ar); }

  function saknadeAr() { return K.saknadeAr(L.data.ar); }

  function saknadeArText() { return K.saknadeArText(L.data.ar); }

  /* Alla utbildningar på de nationella programmen, båda skolorna. */
  function nationella() {
    return L.data.utbildningar.filter(function (u) { return u.typ !== "introduktion"; });
  }

  /* Program som gått på båda skolorna samma år har fler än en serie. Bara då
     behöver skolans namn skrivas ut – annars säger det inget läsaren behöver. */
  function delatProgram(namn) {
    var n = 0;
    L.data.program.forEach(function (p) { if (p.namn === namn) n++; });
    return n > 1;
  }

  function utbildningsetikett(u) {
    return u.namn + (delatProgram(u.program) ? " (" + u.skolaKort + ")" : "");
  }

  S.GYMNASIEREFORMER = GYMNASIEREFORMER;
  S.arsskala = arsskala;
  S.saknadeAr = saknadeAr;
  S.saknadeArText = saknadeArText;
  S.nationella = nationella;
  S.utbildningsetikett = utbildningsetikett;
})();
