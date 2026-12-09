/* Kommunfullmäktiges möten — visningarna på YouTube. */
(function () {
  "use strict";

  var K = window.KIS;
  var S = window.FMSIDA;
  var FARG = K.FARG;
  var el = K.el;
  var talSv = K.talSv;
  var esc = K.esc;
  var visa = K.visaTal;
  var datumSv = K.datumSv;

  function visningarOptions() {
    var opt = K.diagramStomme({
      legend: { display: false },
      tooltip: {
        title: function (it) { return "Mötet " + it[0].label; },
        label: function (it) { return talSv(it.parsed.y) + " visningar"; }
      }
    });
    opt.scales = S.axlar("Visningar");
    return opt;
  }

  function ritaVisningarDiagram(moten) {
    K.rita("diagram-visningar", {
      type: "bar",
      data: {
        labels: moten.map(function (m) { return datumSv(m.datum); }),
        datasets: [{
          label: "Visningar på YouTube",
          data: moten.map(function (m) { return m.youtube.visningar; }),
          backgroundColor: FARG.bla,
          borderRadius: 3,
          maxBarThickness: 28
        }]
      },
      options: visningarOptions()
    }, 340);
    el("kalla-visningar").textContent = "Källa: YouTube, antalet visningar " +
      S.data.hamtad.youtube + ".";
  }

  /* Summan och spannet av videornas visningar. */
  function visningarnasSpann(moten) {
    var varden = moten.map(function (m) { return m.youtube.visningar; });
    return {
      summa: varden.reduce(function (a, b) { return a + b; }, 0),
      minst: Math.min.apply(null, varden),
      flest: Math.max.apply(null, varden)
    };
  }

  function visningsrad(m) {
    return "<tr><th scope=\"row\">" + esc(datumSv(m.datum)) + "</th><td>" +
      visa(m.youtube.visningar) + "</td><td>" + S.langd(m.youtube.sekunder) +
      "</td><td>" + (m.youtube.live ? "Ja, " + esc(datumSv(m.youtube.sandningsdatum)) : "Nej") +
      "</td></tr>";
  }

  function ritaVisningar() {
    var moten = S.paYoutube();
    ritaVisningarDiagram(moten);
    var v = visningarnasSpann(moten);
    el("slutsats-visningar").innerHTML =
      "<p>De " + esc(moten.length) + " videorna har sammanlagt <strong>" +
      talSv(v.summa) + "</strong> visningar, från " + talSv(v.minst) +
      " till " + talSv(v.flest) + " per video.</p>";
    el("tabell-visningar").innerHTML =
      S.huvud(["Möte", "Visningar", "Längd", "Sänd direkt"]) +
      "<tbody>" + moten.map(visningsrad).join("") + "</tbody>";
  }

  S.visningarnasSpann = visningarnasSpann;
  S.ritaVisningar = ritaVisningar;
})();
