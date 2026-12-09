/* Barn och unga 0–15 år — enbart faktiskt utfall ur SCB.
   Till skillnad från prognossidorna finns här inga prognossiffror alls:
   varje tal i diagrammen är folkmängd den 31 december ett år som varit.
   Läser den datafil som <body data-datafil="…"> pekar ut (Kungsbacka:
   data-befolkning.json, Varberg: data-varberg-befolkning.json), byggd av
   scripts/build_befolkning.py. Kommunens namn och jämförelsegruppens
   åldrar (16–19 eller 16–18 år) läses ur datafilen.

   Sidans delar ligger i befolkning-grund.js (serierna och stommen),
   befolkning-antal.js och befolkning-jamfor.js; här skrivs Kort sagt
   och källan, och sidan startas. */
(function () {
  "use strict";

  var K = window.KIS;
  var S = window.BEFSIDA;
  var el = K.el;
  var talSv = K.talSv;
  var esc = K.esc;
  var cell = S.cell;

  var DATAFIL = document.body.dataset.datafil || "data-befolkning.json";

  function kortSagtPunkter(data) {
    var a15 = S.hittaSerie(data, S.HUVUD), tot = S.hittaSerie(data, "total");
    return [
      "År " + esc(a15.sistaAr) + " fanns <strong>" + talSv(a15.sista) +
        "</strong> barn och unga 0&ndash;15 år i " + esc(data.kommun) + ".",
      "Gruppen var som störst <strong>" + esc(a15.hogstaAr) + "</strong> och har sedan dess " +
        "minskat med " + talSv(a15.hogsta - a15.sista) + " personer.",
      "Andelen av befolkningen har gått från " + talSv(cell(a15, data.ar[0], "andel"), 1) +
        "&nbsp;% till <strong>" + talSv(cell(a15, a15.sistaAr, "andel"), 1) + "&nbsp;%</strong> sedan " +
        esc(data.ar[0]) + ".",
      "Under samma tid växte hela folkmängden från " + talSv(tot.forsta) + " till " +
        talSv(tot.sista) + " invånare."
    ];
  }

  function kallpost(data) {
    var kallaUrl = K.sakerUrl(data.kallaUrl);
    return "<li>" + (kallaUrl
      ? '<a href="' + kallaUrl + '">' + esc(data.kalla) + '</a>'
      : esc(data.kalla)) +
      ' &ndash; folkmängd 31 december, hämtad ur SCB:s öppna API ' +
      esc(data.hamtad) + ".</li>";
  }

  /* Sektionerna, källistan och uppdateringsraden finns inte på alla
     sidor som använder skriptet. */
  function visaRamen(data) {
    ["antal", "andel", "forandring", "index", "kallor", "om"].forEach(function (id) {
      var s = el("sektion-" + id);
      if (s) s.hidden = false;
    });
    var lista = el("lista-kallor");
    if (lista) lista.innerHTML = kallpost(data);
    var upp = el("om-uppdaterad");
    if (upp) upp.textContent = "Datat på den här sidan hämtades " + data.hamtad + ".";
  }

  function start(data) {
    S.sattJamfor(data);
    K.visaMeta({
      kalla: data.kalla,
      period: data.ar[0] + "–" + data.ar[data.ar.length - 1],
      senaste: String(data.ar[data.ar.length - 1]),
      hamtad: data.hamtad
    });
    K.visaKortSagt(kortSagtPunkter(data));
    S.ritaAntal(data);
    S.ritaAndel(data);
    S.ritaForandring(data);
    S.ritaIndex(data);
    visaRamen(data);
  }

  S.kortSagtPunkter = kortSagtPunkter;
  K.starta(DATAFIL, { init: start });
})();
