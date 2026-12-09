/* Slutbetyg per ämne i årskurs 9 — alla ämnen i samma diagram. Alla
   amnen-filer delar läget och hjälparna genom window.AMNESSIDA. */
(function () {
  "use strict";

  var K = window.KIS;
  var FARG = K.FARG;
  var el = K.el;
  var talSv = K.talSv;
  var esc = K.esc;
  var S = window.AMNESSIDA;
  var L = S.lage;
  var LGR22 = S.LGR22;
  var lasar = S.lasar;
  var cell = S.cell;
  var redovisade = S.redovisade;
  var basOptions = S.basOptions;

  /* ---------- 2b. Alla ämnen i samma diagram ----------
     Bara serien för alla elever — flickor och pojkar hör hemma i
     diagrammet ovanför, där ett ämne i taget får plats. Med ett tjugotal
     linjer bär färgen inte informationen ensam: varje ämne får också sin
     egen streckning och punktform ur den delade serieStil(). */

  /* Ett ämnes betygspoäng över åren, med stilens plats och senaste
     värdet (-1 utan värde) för sorteringen. Färgen följer ämnet, inte
     dess placering: stilen väljs på ämnets plats i den alfabetiska
     listan, inte på sorteringen. Så byter ingen linje färg när ett ämne
     kläms bort eller datat växer. Serierna sorteras efter senaste värdet,
     så att teckenförklaringen står i samma ordning som linjerna ligger i
     diagrammets högerkant. */
  function allaSerier(amnen, ar) {
    return amnen.map(function (a, i) {
      return {
        namn: a.namn,
        stil: i,
        varden: ar.map(function (y) { return cell(a, y, "betygspoang"); }),
        sist: a.sista === null ? -1 : a.sista
      };
    }).sort(function (x, y) { return y.sist - x.sist; });
  }

  function allaDataset(s) {
    var stil = K.serieStil(s.stil);
    return {
      label: s.namn,
      data: s.varden,
      borderColor: stil.farg,
      backgroundColor: stil.farg,
      borderDash: stil.streck,
      pointStyle: stil.punkt,
      borderWidth: 2,
      pointRadius: 3,
      pointHoverRadius: 7,
      pointBorderColor: FARG.surface,
      pointBorderWidth: 1,
      spanGaps: false,
      tension: 0.1
    };
  }

  var allaEtikett = function (it) {
    return it.dataset.label + ": " + talSv(it.parsed.y, 1);
  };

  function allaOptions() {
    var opt = basOptions("Betygspoäng (max " + L.data.maxPoang + ")", allaEtikett);
    /* "nearest" i stället för "index": med tjugo linjer skulle en
       samlad ruta bli en vägg av text. */
    opt.interaction = { mode: "nearest", intersect: false };
    opt.plugins.tooltip.callbacks.title = function (it) {
      return "Läsåret " + lasar(Number(it[0].label));
    };
    opt.plugins.legend = {
      display: true,
      position: "bottom",
      labels: { boxWidth: 40, padding: 10 }
    };
    opt.scales.y.beginAtZero = false;
    opt.scales.x.ticks.autoSkip = true;
    return opt;
  }

  function ritaAlla() {
    var ar = L.data.ar;
    var amnen = redovisade();
    var serier = allaSerier(amnen, ar);
    var ctx = el("diagram-alla");
    ctx.parentElement.style.height = "560px";
    if (L.allaChart) L.allaChart.destroy();
    L.allaChart = new Chart(ctx, {
      type: "line",
      plugins: [K.regimmarkering(LGR22)],
      data: { labels: ar.map(String), datasets: serier.map(allaDataset) },
      options: allaOptions()
    });
    K.aktiveraToning(L.allaChart);
    el("kalla-alla").textContent =
      "Källa: Skolverket, " + amnen.length + " ämnen, läsåren " +
      lasar(ar[0]) + "–" + lasar(ar[ar.length - 1]) + ". Alla elever.";
    tabellAlla(serier);
  }

  /* Visa eller dölj samtliga linjer på en gång. Chart.js håller reda på
     vilka som är bortklickade; här sätts allihop i ett svep. */
  function sattAllaSynliga(synliga) {
    if (!L.allaChart) return;
    L.allaChart.data.datasets.forEach(function (_, i) {
      L.allaChart.setDatasetVisibility(i, synliga);
    });
    L.allaChart.update();
  }

  function tabellAlla(serier) {
    var ar = L.data.ar;
    var rubriker = serier.map(function (s) {
      return "<th scope=\"col\">" + esc(s.namn) + "</th>";
    }).join("");
    var rader = ar.map(function (y, i) {
      return "<tr><th scope=\"row\">" + esc(lasar(y)) + "</th>" +
        serier.map(function (s) {
          var v = s.varden[i];
          return "<td>" + (v === null ? ".." : talSv(v, 1)) + "</td>";
        }).join("") + "</tr>";
    }).join("");
    el("tabell-alla").innerHTML =
      "<thead><tr><th scope=\"col\">Läsår</th>" + rubriker + "</tr></thead>" +
      "<tbody>" + rader + "</tbody>";
  }

  S.ritaAlla = ritaAlla;
  S.allaSerier = allaSerier;
  S.sattAllaSynliga = sattAllaSynliga;
})();
