/* Prognoskollen — sidans inställningar och hjälpare. Alla prognos-filer
   delar läget och hjälparna genom window.PROGNOSSIDA. */
(function () {
  "use strict";

  var K = window.KIS;
  /* Sidans läge, som alla prognos-filer delar: diagrammet i sektion 1,
     som ritas om när året byts. */
  var S = window.PROGNOSSIDA = {
    lage: {
      malarChart: null
    }
  };

  /* Sidans inställningar, ur <body data-…>. */
  var KONF = document.body.dataset;
  var DATAFIL = KONF.datafil || "data.json";
  var ENHET = KONF.enhet || "invånare";                 // "invånare" / "ungdomar"
  var ENHET_LANG = KONF.enhetLang || "Antal invånare";  // axelrubrik
  var JAMFORFIL = KONF.jamforfil || null;               // seriens jämförelsefil
  var JAMFORSERIE = KONF.jamforserie || "";
  var TOTALSIDA = KONF.totalsida || "befolkningsprognos.html";  // kommunens totalsida
  var ANNAN_INDELNING = KONF.annanIndelning || "";      // t.ex. "16–18 år i stället för 16–19"

  /* En prognos som bara redovisar vissa år – budgettabellerna i Varberg
     ger t.ex. 2018, 2023, 2025, 2030 och 2032 – har luckor mellan sina
     redovisade år. Sådana serier ritas streckade med en punkt vid varje
     redovisat år, så att det syns var prognosvärdena faktiskt finns. */
  function harLuckor(p) {
    var ar = Object.keys(p.prognos).map(Number).sort(function (a, b) { return a - b; });
    return ar.length > 1 && ar[ar.length - 1] - ar[0] + 1 > ar.length;
  }
  function glesStil(p) {
    return harLuckor(p)
      ? { spanGaps: true, borderDash: [5, 4], pointRadius: 3, pointStyle: "circle" }
      : { spanGaps: false, pointRadius: 0 };
  }

  /* Diagrammen och tabellerna per avstånd, sektion 2 och 2b, delar
     staplarnas namn och den liggande axeln. */
  function avstandsetikett(r) {
    return r.avstand === 0 ? "Samma år" : K.esc(r.avstand) + " år före";
  }

  function avstandsaxel() {
    return {
      title: { display: true, text: "Kalenderår mellan prognosårgång och målår", color: K.FARG.muted },
      grid: { display: false },
      border: { color: K.FARG.baseline }
    };
  }

  /* En årgång vars fel ett år framåt går att mäta. */
  function harEttAr(r) {
    return r.ettArPct !== null && r.ettArPct !== undefined;
  }

  S.DATAFIL = DATAFIL;
  S.ENHET = ENHET;
  S.ENHET_LANG = ENHET_LANG;
  S.JAMFORFIL = JAMFORFIL;
  S.JAMFORSERIE = JAMFORSERIE;
  S.TOTALSIDA = TOTALSIDA;
  S.ANNAN_INDELNING = ANNAN_INDELNING;
  S.harLuckor = harLuckor;
  S.glesStil = glesStil;
  S.avstandsetikett = avstandsetikett;
  S.avstandsaxel = avstandsaxel;
  S.harEttAr = harEttAr;
})();
