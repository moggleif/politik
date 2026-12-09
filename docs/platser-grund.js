/* Platser på gymnasieprogrammen — sidans läge och urval. Alla platser-
   filer delar läget och hjälparna genom window.PLATSSIDA. */
(function () {
  "use strict";

  var K = window.KIS;

  /* Sidans läge, som alla platser-filer delar: datafilen när den är
     inläst. */
  var S = window.PLATSSIDA = {
    lage: {
      data: null
    }
  };
  var L = S.lage;

  function arsskala() { return K.arsskala(L.data.ar); }

  /* Elevstatistikens egen årsaxel. Null när statistiken inte är hämtad –
     då hoppas de två elevavsnitten över i stället för att ritas tomma. */
  function elevar() {
    return L.data.borjade ? K.arsskala(L.data.borjade.ar) : null;
  }

  function lasaret(ar) { return ar + "/" + (Number(ar) + 1); }

  function lasarsspann(ar) {
    return lasaret(ar[0]) + "–" + lasaret(ar[ar.length - 1]);
  }

  /* De nationella programmen och IB. Anpassade gymnasieskolan,
     lärlingsprogrammet och individuellt alternativ är inte program och
     redovisas för sig. */
  function programmen() {
    return L.data.program.filter(function (p) { return p.typ !== "okant"; });
  }

  function ovriga() {
    return L.data.program.filter(function (p) { return p.typ === "okant"; });
  }

  /* Första året som inte är beslutat. Där går diagrammet från fattade
     beslut till planering, och markeringen säger det. */
  function forstaPlanerade() {
    var funnet = null;
    L.data.kallor.forEach(function (k) {
      if (funnet === null && k.status === "planerad") funnet = k.ar;
    });
    return funnet;
  }

  function markeringar() {
    var ar = forstaPlanerade();
    return ar === null ? [] : [{ vid: ar, text: "planerat" }];
  }

  S.arsskala = arsskala;
  S.elevar = elevar;
  S.lasaret = lasaret;
  S.lasarsspann = lasarsspann;
  S.programmen = programmen;
  S.ovriga = ovriga;
  S.forstaPlanerade = forstaPlanerade;
  S.markeringar = markeringar;
})();
