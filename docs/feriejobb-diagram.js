/* Feriejobb — diagrammet år för år.

   Sökande är den blå linjen, tillsatta jobb en mörkgrå streckad och de
   anmälda platserna ihåliga romber utan linje – färg, streckning och
   punktform skiljer måtten åt var för sig. Varje punkt bär sitt tal,
   så att diagrammet går att läsa utan att peka. */
(function () {
  "use strict";

  var K = window.KIS;
  var S = window.FERIESIDA;
  var el = K.el;
  var talSv = K.talSv;
  var varde = S.varde;
  var talet = S.talet;

  var STIL = {
    sokande: { farg: K.FARG.bla, text: K.FARG.blaMork, streck: [], punkt: "circle", lage: "over" },
    tillsatta: { farg: K.FARG.ink2, text: K.FARG.ink2, streck: [7, 4], punkt: "rect", lage: "under" },
    platser: { farg: K.FARG.muted, text: K.FARG.muted, streck: [], punkt: "rectRot", lage: "hoger", ihalig: true }
  };

  /* Talet bredvid punkten (p = {x, y}): ovanför, under eller till höger. */
  function skrivTal(rit, text, p, lage) {
    if (lage === "hoger") {
      rit.textAlign = "left";
      rit.textBaseline = "middle";
      rit.fillText(text, p.x + 9, p.y);
    } else {
      rit.textAlign = "center";
      rit.textBaseline = lage === "over" ? "bottom" : "top";
      rit.fillText(text, p.x, lage === "over" ? p.y - 8 : p.y + 8);
    }
  }

  /* Ett lodstreck med tvärslåar från det lägsta till det högsta talet. */
  function ritaSpann(rit, x, y1, y2) {
    rit.beginPath();
    rit.moveTo(x, y1);
    rit.lineTo(x, y2);
    rit.moveTo(x - 5, y1);
    rit.lineTo(x + 5, y1);
    rit.moveTo(x - 5, y2);
    rit.lineTo(x + 5, y2);
    rit.stroke();
  }

  /* Ett års tal och spann för ett mått; det ritade sparas i
     chart.$etiketter. */
  function ritaArsTal(chart, stil, matt, j) {
    var a = S.data.ar[j];
    var v = varde(matt, a);
    if (!v) return;
    var rit = chart.ctx;
    var px = chart.scales.x.getPixelForValue(j);
    var text = v.olika ? talSv(v.lag) + "–" + talSv(v.hog) : talSv(v.lag);
    var lag = chart.scales.y.getPixelForValue(v.lag), hog = chart.scales.y.getPixelForValue(v.hog);
    if (v.olika) ritaSpann(rit, px, lag, hog);
    skrivTal(rit, text, { x: px, y: stil.lage === "under" ? lag : hog }, stil.lage);
    chart.$etiketter.push({ matt: matt, ar: a, text: text });
  }

  /* Chart.js-plugin utan externt beroende: talen och spannen ritas ovanpå
     linjerna. Det som ritats sparas i chart.$etiketter, så att det går att
     kontrollera i test – en canvas går annars inte att läsa utifrån. */
  var talEtiketter = {
    id: "talEtiketter",
    afterDatasetsDraw: function (chart) {
      var rit = chart.ctx;
      chart.$etiketter = [];
      rit.save();
      rit.font = "600 " + (chart.width < 500 ? 10 : 12) + "px system-ui, sans-serif";
      rit.lineWidth = 2;
      chart.data.datasets.forEach(function (ds, i) {
        if (!chart.isDatasetVisible(i)) return;
        var stil = STIL[ds.matt];
        rit.fillStyle = stil.text;
        rit.strokeStyle = stil.farg;
        S.data.ar.forEach(function (a, j) { ritaArsTal(chart, stil, ds.matt, j); });
      });
      rit.restore();
    }
  };

  /* Punktens storlek per år: ingen punkt och ingen pekruta i mitten av
     ett spann. */
  function punkter(matt) {
    return S.data.ar.map(function (a) {
      var v = varde(matt, a);
      return v && v.olika ? 0 : 5;
    });
  }

  function ihalig(linje, stil, punkt) {
    linje.showLine = false;
    linje.pointRadius = punkt.map(function (r) { return r && 6; });
    linje.pointBackgroundColor = K.FARG.surface;
    linje.pointBorderColor = stil.farg;
    linje.backgroundColor = K.FARG.surface;
  }

  /* Måttets linje genom mitten av varje års spann. */
  function serie(m) {
    var stil = STIL[m.id];
    var linje = K.linjeSerie(m.namn, stil.farg, S.data.ar.map(function (a) {
      var v = varde(m.id, a);
      return v ? (v.lag + v.hog) / 2 : null;
    }), stil.streck);
    var punkt = punkter(m.id);
    linje.matt = m.id;
    linje.pointStyle = stil.punkt;
    linje.pointRadius = punkt;
    linje.pointHoverRadius = punkt.map(function (r) { return r && 7; });
    linje.pointHitRadius = punkt;
    if (stil.ihalig) ihalig(linje, stil, punkt);
    return linje;
  }

  function hogstaVarde() {
    var hogst = 0;
    S.data.matt.forEach(function (m) {
      S.data.ar.forEach(function (a) {
        var v = varde(m.id, a);
        if (v) hogst = Math.max(hogst, v.hog);
      });
    });
    return hogst;
  }

  function diagramOptions() {
    var data = S.data;
    var opt = K.arsOptions({
      ytitel: "Antal",
      etikett: function (it) {
        return it.dataset.label + ": " + talet(varde(it.dataset.matt, data.ar[it.dataIndex]));
      }
    });
    opt.scales.y.beginAtZero = true;
    /* Första och sista året en bit in från kanten, så att talen inte
       hamnar över axeln. */
    opt.scales.x.offset = true;
    /* Luft ovanför den högsta punkten, så att dess tal får plats. */
    opt.scales.y.suggestedMax = hogstaVarde() * 1.12;
    /* Teckenförklaringen visar punktformen, inte bara färgen. */
    opt.plugins.legend.labels = { usePointStyle: true };
    opt.plugins.legend.align = "start";
    return opt;
  }

  function ritaUtveckling() {
    K.rita("diagram-utveckling", {
      type: "line",
      data: { labels: S.data.ar.map(String), datasets: S.data.matt.map(serie) },
      options: diagramOptions(),
      plugins: [talEtiketter]
    }, 400);

    el("kalla-utveckling").textContent =
      "Källa: nämndernas handlingar, Kungsbacka kommun. " +
      "Varje tal har sin källa i tabellen under diagrammet.";
  }

  S.skrivTal = skrivTal;
  S.ritaUtveckling = ritaUtveckling;
})();
