/* Kostnad per elev i grundskolan — avsnitt 1, löpande mot fasta priser.
   Alla kostnader-filer delar läget och hjälparna genom
   window.KOSTNADSSIDA. */
(function () {
  "use strict";

  var K = window.KIS;
  var FARG = K.FARG;
  var el = K.el;
  var esc = K.esc;
  var visa = K.visaTal;
  var linjeSerie = K.linjeSerie;
  var S = window.KOSTNADSSIDA;
  var L = S.lage;
  var KUNGSBACKA = S.KUNGSBACKA;
  var FARG_OMRADE = S.FARG_OMRADE;
  var mattet = S.mattet;
  var omrade = S.omrade;
  var cell = S.cell;
  var aren = S.aren;
  var kronor = S.kronor;

  /* ---------- 1. Löpande mot fasta priser ---------- */

  var fastEtikett = function (it) {
    return it.dataset.label + ": " + kronor(it.parsed.y);
  };

  function ritaFastdiagram(o, ar) {
    var opt = K.arsOptions({ ytitel: "Kronor per elev", etikett: fastEtikett });
    opt.scales.y.beginAtZero = true;
    K.ritaArslinjer("diagram-fast", { ar: ar, opt: opt, hojd: 380, serier: [
      linjeSerie("Fasta priser (" + L.data.prisniva + " års prisnivå)",
        FARG_OMRADE[KUNGSBACKA],
        ar.map(function (a) { return cell(o, a, "fast"); })),
      linjeSerie("Löpande priser (som det stod i redovisningen)",
        FARG.gra,
        ar.map(function (a) { return cell(o, a, "nominell"); }), [7, 4])
    ] });
  }

  function fastslutsats(o, prisniva) {
    var forsta = o.forstaAr, sista = o.sistaAr;
    return "<p>I löpande priser gick kostnaden per elev från <strong>" +
      kronor(o.forsta) + "</strong> (" + esc(forsta) + ") till <strong>" +
      kronor(o.sista) + "</strong> (" + esc(sista) + "). Räknat i " +
      esc(prisniva) + " års prisnivå motsvarar " + esc(forsta) +
      " års kostnad <strong>" + kronor(o.forstaFast) + "</strong>, vilket " +
      "gör förändringen fram till " + esc(sista) + " till <strong>" +
      K.medTecken(o.realTotal, 1) +
      "&nbsp;%</strong> i fasta priser.</p>";
  }

  function ritaFast() {
    var o = omrade(mattet(), KUNGSBACKA);
    var ar = aren(o);
    ritaFastdiagram(o, ar);
    el("kalla-fast").textContent =
      "Källa: " + L.data.kalla + ". Omräknat med " + L.data.kpiMatt +
      " till " + L.data.prisniva + " års prisnivå.";
    el("slutsats-fast").innerHTML = fastslutsats(o, L.data.prisniva);
    K.arstabell("tabell-fast",
      ["Löpande priser (kr)", "Fasta priser (kr)", "KPI, 1980=100"], ar,
      function (a) {
        return [visa(cell(o, a, "nominell")), visa(cell(o, a, "fast")),
          visa(L.data.kpi[String(a)], 2)];
      });
  }

  S.ritaFast = ritaFast;
})();
