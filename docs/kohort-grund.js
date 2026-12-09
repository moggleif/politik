/* Kohortframskrivningen på 16–19-årssidan — inställningarna och det
   som de tre sektionerna delar. Läses bara av gymnasiealdern-sidorna,
   efter gemensam-*.js. Alla kohort-filer delar hjälparna genom
   window.KOHORTSIDA, och kohort.js registrerar sektionerna sist.

   Barnen som redan bor i kommunen blir ett år äldre varje år, så
   antalet 16–19-åringar om k år är summan av dagens 16−k … 19−k-åringar.
   Ingen modell och inga födelsetal – men den är inte antagandefri:
   att bära kohorten rakt fram förutsätter att kohorterna är oförändrade,
   alltså noll nettoflyttning, ingen dödlighet och inga ändringar i
   folkbokföringen. Skillnaden mot utfallet mäter de tre tillsammans, i
   proportioner datat inte visar. Sektionerna finns bara på
   åldersgruppssidan, och datat bara i dess datafil, så båda kontrolleras
   innan något ritas. */
(function () {
  "use strict";

  var K = window.KIS;
  var FARG = K.FARG;
  var talSv = K.talSv;

  var KONF = document.body.dataset;
  var ENHET = KONF.enhet || "invånare";                 // "invånare" / "ungdomar"
  var ENHET_LANG = KONF.enhetLang || "Antal invånare";  // axelrubrik

  /* Åren från `forsta` till och med `sista`. */
  function arsintervall(forsta, sista) {
    var ar = [];
    for (var a = forsta; a <= sista; a++) ar.push(a);
    return ar;
  }

  /* Några år bakåt som sammanhang, sedan hela framskrivningen. */
  function kohortAr(data) {
    var sistaUtfall = Math.max.apply(null, Object.keys(data.utfall).map(Number));
    return arsintervall(sistaUtfall - 8, data.kohort.sistaAr);
  }

  /* Värdena på årsskalan; ett år utan värde blir null, en lucka. */
  function arsserie(varden, ar) {
    return ar.map(function (a) {
      var v = varden[String(a)];
      return v === undefined ? null : v;
    });
  }

  /* Den orange linjen, återanvänd i tre diagram. `bredd` skiljer det
     diagram där den är huvudsaken från dem där den är en linje bland
     många. */
  function kohortDataset(data, ar, bredd) {
    return {
      label: "Kohortframskrivning (SCB " + data.kohort.basAr + ")",
      data: arsserie(data.kohort.framskrivning, ar),
      borderColor: FARG.orange,
      backgroundColor: FARG.orange,
      borderWidth: bredd,
      pointStyle: "triangle",
      pointRadius: bredd > 2 ? 3 : 0,
      pointHoverRadius: 6,
      spanGaps: false,
      tension: 0.1
    };
  }

  /* Årsaxeln och antalsaxeln i de två linjediagrammen. */
  function linjeSkalor() {
    return {
      x: { grid: { display: false }, border: { color: FARG.baseline },
           ticks: { maxRotation: 0, autoSkipPadding: 12 } },
      y: { title: { display: true, text: ENHET_LANG, color: FARG.muted },
           grid: { color: FARG.grid }, border: { color: FARG.baseline },
           ticks: { callback: function (v) { return talSv(v); } } }
    };
  }

  function talEllerStreck(v) {
    return v === undefined ? "–" : talSv(v);
  }

  window.KOHORTSIDA = {
    ENHET: ENHET,
    arsintervall: arsintervall,
    kohortAr: kohortAr,
    arsserie: arsserie,
    kohortDataset: kohortDataset,
    linjeSkalor: linjeSkalor,
    talEllerStreck: talEllerStreck
  };
})();
