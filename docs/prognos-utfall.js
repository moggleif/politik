/* Prognoskollen — samma bild inzoomad på åren med känt utfall. Alla
   prognos-filer delar läget och hjälparna genom window.PROGNOSSIDA. */
(function () {
  "use strict";

  var K = window.KIS;
  var FARG = K.FARG;
  var rampFarg = K.rampFarg;
  var el = K.el;
  var esc = K.esc;
  var talSv = K.talSv;
  var S = window.PROGNOSSIDA;
  var ENHET_LANG = S.ENHET_LANG;
  var harLuckor = S.harLuckor;
  var arsfonster = S.arsfonster;
  var prognosvarden = S.prognosvarden;
  var prognosSerie = S.prognosSerie;
  var linjePekruta = S.linjePekruta;
  var arsaxel = S.arsaxel;

  /* ---------- Samma bild, inzoomad på åren med känt utfall ---------- */

  /* Samma serier som spagettidiagrammet, men klippta vid sista året med
     utfall. Där måste skalan rymma prognoser ända till 2050, vilket
     trycker ihop kurvorna; här följer skalan de år som faktiskt går att
     jämföra. */
  function sistaUtfallsar(data) {
    return Math.max.apply(null, Object.keys(data.utfall).map(Number));
  }

  function utfallsfonster(data) {
    var sista = sistaUtfallsar(data);
    return arsfonster(data).filter(function (a) { return a <= sista; });
  }

  /* Prognoser utan något år i fönstret har ingen överlappning och tas
     inte med. */
  function utfallsSerier(data, ar) {
    var n = data.prognoser.length;
    var dataset = [];
    data.prognoser.forEach(function (p, i) {
      var v = prognosvarden(p, ar);
      if (v.some(function (x) { return x !== null; })) dataset.push(prognosSerie(p, rampFarg(i, n), v));
    });
    dataset.push({
      label: "Faktiskt utfall (SCB)",
      data: ar.map(function (a) { return data.utfall[String(a)]; }),
      borderColor: FARG.ink,
      backgroundColor: FARG.ink,
      borderWidth: 3,
      pointRadius: 4,
      pointHoverRadius: 7,
      pointBorderColor: FARG.surface,
      pointBorderWidth: 2,
      tension: 0.1
    });
    return dataset;
  }

  function utfallsForklaring(data, n) {
    return {
      display: true,
      labels: {
        generateLabels: function () {
          var poster = [{ text: "Faktiskt utfall (SCB)", strokeStyle: FARG.ink, fillStyle: FARG.ink, lineWidth: 3 }];
          if (n > 1) {
            poster.push({ text: "Äldsta prognosen (" + data.prognoser[0].prognosAr + ")",
              strokeStyle: rampFarg(0, n), fillStyle: rampFarg(0, n), lineWidth: 2 });
            poster.push({ text: "Senaste prognosen (" + data.prognoser[n - 1].prognosAr + ")",
              strokeStyle: rampFarg(n - 1, n), fillStyle: rampFarg(n - 1, n), lineWidth: 2 });
          }
          return poster;
        }
      }
    };
  }

  function utfallsaxel() {
    return {
      title: { display: true, text: ENHET_LANG, color: FARG.muted },
      grid: { color: FARG.grid },
      border: { color: FARG.baseline },
      beginAtZero: false,
      grace: "8%",   // luft runt kurvorna, men låt skalan välja runda tal
      ticks: { callback: function (v) { return talSv(v); } }
    };
  }

  function ritaUtfall(data, ar) {
    var ctx = el("diagram-utfall");
    ctx.parentElement.style.height = "420px";
    var chart = new Chart(ctx, {
      type: "line",
      data: { labels: ar.map(String), datasets: utfallsSerier(data, ar) },
      options: {
        maintainAspectRatio: false,
        responsive: true,
        interaction: { mode: "nearest", intersect: false },
        plugins: {
          legend: utfallsForklaring(data, data.prognoser.length),
          tooltip: linjePekruta()
        },
        scales: { x: arsaxel(), y: utfallsaxel() }
      }
    });
    K.aktiveraToning(chart, false);
  }

  function utfallsKalla(data) {
    return "Svart linje: SCB:s faktiska siffror. Blå linjer: kommunens prognoser, " +
      "klippta vid " + sistaUtfallsar(data) + ". Skalan börjar inte på noll, utan följer " +
      "kurvorna – det gör skillnaderna synliga, men får dem också att se större ut. " +
      "Peka på en linje så tonas de övriga ned." +
      (data.prognoser.some(harLuckor)
        ? " Streckade linjer med punkter är prognoser som bara redovisar vissa år; " +
          "linjen mellan punkterna är dragen rakt och är inte prognosvärden."
        : "");
  }

  /* Förändringen mot året före, för varje år i fönstret. Det första
     årets förändring räknas mot året innan fönstret; saknas det blir
     den null. */
  function utfallsforandring(data, ar) {
    return ar.map(function (a, i) {
      var forra = i === 0 ? data.utfall[String(a - 1)] : data.utfall[String(ar[i - 1])];
      return forra === undefined ? null : data.utfall[String(a)] - forra;
    });
  }

  /* Tabell: utfallet med förändring, som facit att läsa mot */
  function utfallsTabell(data, ar) {
    var forandring = utfallsforandring(data, ar);
    return "<caption>" + (data.serie ? esc(data.serie) + ". " : "") +
      esc(data.utfallMeta.matt) + " enligt SCB. Hämtad " + esc(data.utfallMeta.hamtad) +
      ".</caption>" +
      "<thead><tr><th scope=\"col\">År</th><th scope=\"col\">Utfall</th>" +
      "<th scope=\"col\">Förändring</th></tr></thead><tbody>" +
      ar.map(function (a, i) {
        var d = forandring[i];
        return "<tr><td>" + a + "</td><td>" + talSv(data.utfall[String(a)]) + "</td><td>" +
          (d === null ? "–" : K.medTecken(d)) + "</td></tr>";
      }).join("") + "</tbody>";
  }

  function initUtfall(data) {
    var ar = utfallsfonster(data);
    if (ar.length < 2) return;
    ritaUtfall(data, ar);
    el("kalla-utfall").textContent = utfallsKalla(data);
    el("tabell-utfall").innerHTML = utfallsTabell(data, ar);
    el("sektion-utfall").hidden = false;
  }

  S.utfallsfonster = utfallsfonster;
  S.utfallsforandring = utfallsforandring;
  S.initUtfall = initUtfall;
})();
