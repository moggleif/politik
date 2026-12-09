/* Kohortframskrivningen på 16–19-årssidan — framskrivningens fel mot
   kommunens prognos vid samma horisont. Alla kohort-filer delar
   hjälparna genom window.KOHORTSIDA. */
(function () {
  "use strict";

  var K = window.KIS;
  var FARG = K.FARG;
  var el = K.el;
  var talSv = K.talSv;
  var esc = K.esc;
  var S = window.KOHORTSIDA;

  /* ---------- Kvoterna: vad deltat mellan årgångarna består av ----------
     r(a) = N(a+1, T+1) / N(a, T) — hur mycket en åldersklass växer på ett
     år. Det är hela skillnaden mellan två framskrivningsårgångar, och den
     är ett procenttal per ålder, inte ett enda tal. */

  function felstapel(label, data, farg) {
    return { label: label, data: data, backgroundColor: farg,
      borderWidth: 0, borderRadius: 4 };
  }

  function felPekruta(rader) {
    return {
      callbacks: {
        title: function (it) {
          var r = rader[it[0].dataIndex];
          return (r.avstand === 0 ? "Samma år" : r.avstand + " år i förväg") +
            " (" + r.antal + " jämförelser)";
        },
        label: function (it) {
          return it.dataset.label + ": " + talSv(it.parsed.y, 1) + " % fel";
        }
      }
    };
  }

  function felSkalor() {
    return {
      x: { grid: { display: false }, border: { color: FARG.baseline },
           title: { display: true, text: "Antal år i förväg", color: FARG.muted } },
      y: { beginAtZero: true,
           title: { display: true, text: "Genomsnittligt absolut fel (%)", color: FARG.muted },
           grid: { color: FARG.grid }, border: { display: false },
           ticks: { callback: function (v) { return talSv(v, 1) + " %"; } } }
    };
  }

  function ritaKohortfel(rader) {
    var ctx = el("diagram-kohortfel");
    ctx.parentElement.style.height = "380px";
    new Chart(ctx, {
      type: "bar",
      data: {
        labels: rader.map(function (r) {
          return r.avstand === 0 ? "Samma år" : r.avstand + " år";
        }),
        datasets: [
          felstapel("Kommunens prognos",
            rader.map(function (r) { return r.kommunAbsPct; }), FARG.bla),
          felstapel("Enkel framskrivning",
            rader.map(function (r) { return r.kohortAbsPct; }), FARG.orange)
        ]
      },
      options: {
        maintainAspectRatio: false,
        responsive: true,
        interaction: { mode: "index", intersect: false },
        plugins: {
          legend: { display: true, position: "bottom",
                    labels: { boxWidth: 22 } },
          tooltip: felPekruta(rader)
        },
        scales: felSkalor()
      }
    });
  }

  function kohortfelTabell(rader) {
    return "<caption>Genomsnittligt fel utan tecken, per antal år i " +
      "förväg.</caption><thead><tr><th scope=\"col\">År i förväg</th>" +
      "<th scope=\"col\">Jämförelser</th>" +
      "<th scope=\"col\">Kommunens prognos</th>" +
      "<th scope=\"col\">Framskrivning</th></tr></thead><tbody>" +
      rader.map(function (r) {
        return "<tr><th scope=\"row\">" + esc(r.avstand) + "</th><td>" + esc(r.antal) +
          "</td><td>" + talSv(r.kommunAbsPct, 1) + " %</td><td>" +
          talSv(r.kohortAbsPct, 1) + " %</td></tr>";
      }).join("") + "</tbody>";
  }

  function initKohortfel(data) {
    if (!data.kohort || !el("diagram-kohortfel")) return;
    var rader = data.kohort.jamforelse;
    if (rader.length < 2) return;
    ritaKohortfel(rader);
    el("kalla-kohortfel").textContent =
      "Genomsnittligt fel utan tecken, i procent av det faktiska antalet. " +
      "Bara målår där båda har ett värde och facit finns; antalet " +
      "jämförelser per stapel står i tooltipen.";
    /* Beskrivning av vad staplarna visar – vilken modell som ligger lägst
       vid vilken horisont läser var och en ur diagrammet och tabellen. */
    el("slutsats-kohortfel").innerHTML =
      "<p>Diagrammet ställer kommunens prognos mot framskrivningen vid " +
      "samma horisont: båda utgår från samma basår, och bara målår där " +
      "båda har ett värde och facit finns räknas. Staplarna vid de " +
      "längsta horisonterna bygger på färre jämförelser än de korta &ndash; " +
      "antalet står i tabellen nedan.</p>";
    el("tabell-kohortfel").innerHTML = kohortfelTabell(rader);
    el("sektion-kohortfel").hidden = false;
  }

  S.initKohortfel = initKohortfel;
})();
