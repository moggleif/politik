/* Från antagning till examen — det delade och panelerna. Läggs på
   window.KULLSIDA och används av kull-tabell.js, kull-text.js och
   kull.js. Meritvärdet (max 340) och betygspoängen (0–20) är olika mått
   på olika skalor och ritas därför i skilda paneler med var sin axel –
   aldrig i samma diagram. */
(function () {
  "use strict";

  var K = window.KIS;
  var FARG = K.FARG;
  var talSv = K.talSv;

  var ANTAGNING_STATUS = {
    rapport_saknas: "antagningsrapporten saknas",
    ingen_antagning: "ingen antagning det året"
  };
  var EXAMEN_STATUS = {
    framtid: "kullen har inte hunnit gå ut",
    rapport_saknas: "Skolverkets rapport saknas",
    ej_redovisad: "programmet redovisas inte det året",
    sekretess: "färre än tio avgångselever – Skolverket redovisar inte värdet"
  };

  function kullEtikett(r) { return r.antagningsar + " → " + r.examensar; }

  function harVarde(v) { return v !== null && v !== undefined; }

  function examensRader(e) {
    var rader = ["Betygspoäng vid examen: " + talSv(e.betygspoang, 1) + " (max 20)"];
    if (harVarde(e.andelExamen)) rader.push("Andel med examen: " + talSv(e.andelExamen, 1) + " %");
    if (e.antal) rader.push(e.antal + " avgångselever");
    return rader;
  }

  /* Pekrutans rader för en kull: båda sidorna, eller varför en saknas. */
  function tooltipRader(r) {
    var rader = [r.antagning.status === "ok"
      ? "Meritvärde vid antagningen: " + talSv(r.antagning.medel, 1) + " (max 340)"
      : "Antagningen: " + ANTAGNING_STATUS[r.antagning.status]];
    return r.examen.status === "ok"
      ? rader.concat(examensRader(r.examen))
      : rader.concat(["Examen: " + EXAMEN_STATUS[r.examen.status]]);
  }

  /* Panelens y-axel: inklippt kring kurvan, eller hela skalan
     (stil.minMax). */
  function ySkala(stil) {
    var dec = stil.dec, enhet = stil.enhet;
    var skala = {
      grid: { color: FARG.grid },
      border: { color: FARG.baseline },
      ticks: { callback: function (v) { return talSv(v, dec) + (enhet === "%" ? " %" : ""); } }
    };
    if (stil.minMax) { skala.min = stil.minMax[0]; skala.max = stil.minMax[1]; }
    else { skala.beginAtZero = false; skala.grace = "15%"; }
    return skala;
  }

  function serie(rader, hamta, farg) {
    return {
      data: rader.map(hamta),
      borderColor: farg,
      backgroundColor: farg,
      borderWidth: 2.5,
      pointRadius: 4,
      pointHoverRadius: 7,
      pointBorderColor: FARG.surface,
      pointBorderWidth: 1,
      spanGaps: false,
      tension: 0.1
    };
  }

  function pekruta(rader) {
    return {
      callbacks: {
        title: function (it) {
          var r = rader[it[0].dataIndex];
          return "Antagen " + r.antagningsar + ", examen " + r.examensar;
        },
        label: function (it) { return tooltipRader(rader[it.dataIndex]); }
      }
    };
  }

  /* En panel: stil = { farg, enhet, dec, minMax }. */
  function panelKonf(rader, hamta, stil) {
    return {
      type: "line",
      data: { labels: rader.map(kullEtikett), datasets: [serie(rader, hamta, stil.farg)] },
      options: {
        maintainAspectRatio: false,
        responsive: true,
        interaction: { mode: "nearest", intersect: false },
        plugins: { legend: { display: false }, tooltip: pekruta(rader) },
        scales: {
          x: {
            grid: { display: false },
            border: { color: FARG.baseline },
            ticks: { maxRotation: 45, autoSkipPadding: 6, font: { size: 13 } }
          },
          y: ySkala(stil)
        }
      }
    };
  }

  window.KULLSIDA = {
    DATA: null,
    ANTAGNING_STATUS: ANTAGNING_STATUS,
    EXAMEN_STATUS: EXAMEN_STATUS,
    kullEtikett: kullEtikett,
    harVarde: harVarde,
    tooltipRader: tooltipRader,
    panelKonf: panelKonf
  };
})();
