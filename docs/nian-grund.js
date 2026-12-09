/* Från nian till gymnasiet — sidans läge och de delade hjälparna. Alla
   nian-filer delar läget och hjälparna genom window.NIANSIDA. */
(function () {
  "use strict";

  var K = window.KIS;
  var FARG = K.FARG;
  var el = K.el;
  var talSv = K.talSv;

  /* Sidans läge, som alla nian-filer delar: datafilen när den är
     inläst. */
  var S = window.NIANSIDA = {
    lage: {
      data: null
    }
  };

  var DATAFIL = "data-nian-gymnasiet.json";

  function pct(v, dec) {
    return v === null || v === undefined ? ".." : talSv(v, dec === undefined ? 1 : dec) + " %";
  }
  function num(v, dec) {
    return v === null || v === undefined ? ".." : talSv(v, dec === undefined ? 1 : dec);
  }

  /* Gemensamma diagraminställningar. `ytitel` namnger enheten, så att
     ingen ska behöva gissa vilken skala en panel har. */
  function linjeOptions(ytitel, nollstall, formatera) {
    return {
      maintainAspectRatio: false,
      responsive: true,
      interaction: { mode: "index", intersect: false },
      plugins: {
        legend: { display: true, position: "bottom",
                  labels: { boxWidth: 22, usePointStyle: true } },
        tooltip: {
          callbacks: {
            label: function (it) {
              return it.dataset.label + ": " +
                (it.parsed.y === null ? ".." : formatera(it.parsed.y));
            }
          }
        }
      },
      scales: {
        x: { grid: { display: false }, border: { color: FARG.baseline },
             ticks: { autoSkip: true, autoSkipPadding: 16, maxRotation: 0 } },
        y: { beginAtZero: !!nollstall,
             title: { display: true, text: ytitel, color: FARG.muted },
             grid: { color: FARG.grid }, border: { display: false } }
      }
    };
  }

  function linje(etikett, varden, i, bredd) {
    var stil = K.serieStil(i);
    return {
      label: etikett, data: varden,
      borderColor: stil.farg, backgroundColor: stil.farg,
      borderWidth: bredd || 2, borderDash: stil.streck,
      pointStyle: stil.punkt, pointRadius: 3, pointHoverRadius: 6,
      pointBorderColor: FARG.surface, pointBorderWidth: 1,
      spanGaps: false, tension: 0.1
    };
  }

  function hojd(id, px) { el(id).parentElement.style.height = px + "px"; }

  function sistaMed(serie, falt) {
    for (var i = serie.length - 1; i >= 0; i--) {
      if (serie[i][falt] !== null && serie[i][falt] !== undefined) return serie[i];
    }
    return null;
  }
  function forstaMed(serie, falt) {
    for (var i = 0; i < serie.length; i++) {
      if (serie[i][falt] !== null && serie[i][falt] !== undefined) return serie[i];
    }
    return null;
  }

  S.DATAFIL = DATAFIL;
  S.pct = pct;
  S.num = num;
  S.linjeOptions = linjeOptions;
  S.linje = linje;
  S.hojd = hojd;
  S.sistaMed = sistaMed;
  S.forstaMed = forstaMed;
})();
