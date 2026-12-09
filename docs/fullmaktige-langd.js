/* Kommunfullmäktiges möten — mötenas längd i diagram, längsta och
   kortaste mötet och tabellen år för år. */
(function () {
  "use strict";

  var K = window.KIS;
  var S = window.FMSIDA;
  var FARG = K.FARG;
  var el = K.el;
  var esc = K.esc;
  var visa = K.visaTal;
  var datumSv = K.datumSv;
  var langd = S.langd;
  var timmar = S.timmar;

  /* Punkter, inte en sammanhängande linje: varje möte är ett eget mått,
     och de två inspelningarna skiljs med både färg och punktform. 2024
     finns båda och är nästan lika långa, så den ena ritas som en ihålig
     ring – annars döljer den den andra helt. */
  function punktserie(etikett, i, varden, ihalig) {
    var stil = K.serieStil(i);
    var s = K.linjeSerie(etikett, stil.farg, varden);
    s.showLine = false;
    s.pointStyle = stil.punkt;
    s.pointRadius = ihalig ? 6 : 4;
    s.pointHoverRadius = ihalig ? 8 : 6;
    s.pointBorderColor = stil.farg;
    s.pointBorderWidth = ihalig ? 2 : 1;
    s.pointBackgroundColor = ihalig ? FARG.surface : stil.farg;
    return s;
  }

  function langdOptions() {
    var opt = K.diagramStomme({
      legend: { display: true, labels: { usePointStyle: true } },
      tooltip: {
        title: function (it) { return "Mötet " + it[0].label; },
        label: function (it) {
          return it.dataset.label + ": " + langd(Math.round(it.parsed.y * 3600));
        }
      }
    });
    opt.scales = S.axlar("Timmar");
    return opt;
  }

  function ritaLangdDiagram(moten) {
    K.rita("diagram-langd", {
      type: "line",
      data: {
        labels: moten.map(function (m) { return datumSv(m.datum); }),
        datasets: [
          punktserie("Screen9", 0, moten.map(function (m) {
            return m.screen9 ? timmar(m.screen9.sekunder) : null;
          }), true),
          punktserie("YouTube", 1, moten.map(function (m) {
            return m.youtube ? timmar(m.youtube.sekunder) : null;
          }))
        ]
      },
      options: langdOptions()
    }, 380);
    el("kalla-langd").textContent = "Källa: inspelningarnas längd på Screen9 och YouTube.";
  }

  /* Det längsta och det kortaste mötet; vid lika längd det första. */
  function ytterlagen(moten) {
    var langst = moten[0], kortast = moten[0];
    moten.forEach(function (m) {
      if (m.sekunder > langst.sekunder) langst = m;
      if (m.sekunder < kortast.sekunder) kortast = m;
    });
    return { langst: langst, kortast: kortast };
  }

  function arsrad(a) {
    return "<tr><th scope=\"row\">" + esc(a.ar) + "</th><td>" + visa(a.moten) +
      "</td><td>" + visa(a.inspelade) + "</td><td>" + langd(a.sekunder) +
      "</td><td>" + langd(a.snittSekunder) + "</td><td>" +
      (a.langst ? esc(datumSv(a.langst.datum)) + ", " + langd(a.langst.sekunder) : "&ndash;") +
      "</td><td>" + visa(a.visningar) + "</td><td>" + visa(a.arenden) +
      "</td><td>" + visa(a.inlagg) + "</td></tr>";
  }

  function ritaLangd() {
    var moten = S.inspelade();
    ritaLangdDiagram(moten);
    var y = ytterlagen(moten);
    el("slutsats-langd").innerHTML =
      "<p>Det längsta inspelade mötet är <strong>" + esc(datumSv(y.langst.datum)) +
      "</strong>, " + langd(y.langst.sekunder) + ". Det kortaste är <strong>" +
      esc(datumSv(y.kortast.datum)) + "</strong>, " + langd(y.kortast.sekunder) + ".</p>";
    el("tabell-ar").innerHTML =
      S.huvud(["År", "Möten", "Varav inspelade", "Sammanlagd längd", "Snittlängd",
        "Längsta mötet", "Visningar på YouTube", "Ärenden", "Inlägg"]) +
      "<tbody>" + S.data.ar.map(arsrad).join("") + "</tbody>";
  }

  S.ytterlagen = ytterlagen;
  S.ritaLangd = ritaLangd;
})();
