/* Grundskolans resurser — avsnitt 5, val eller demografi. Alla resurser-
   filer delar läget och hjälparna genom window.RESURSSIDA. */
(function () {
  "use strict";

  var K = window.KIS;
  var FARG = K.FARG;
  var el = K.el;
  var talSv = K.talSv;
  var esc = K.esc;
  var visa = K.visaTal;
  var linjeSerie = K.linjeSerie;
  var S = window.RESURSSIDA;
  var L = S.lage;
  var KUNGSBACKA = S.KUNGSBACKA;
  var FARG_OMRADE = S.FARG_OMRADE;
  var arstabell = K.arstabell;
  var ritaArslinjer = K.ritaArslinjer;

  /* ---------- 5. Val eller demografi ---------- */

  var indexEtikett = function (it) {
    return it.dataset.label + ": " + talSv(it.parsed.y, 1);
  };

  function ritaIndexdiagram(j) {
    var opt = K.arsOptions({ ytitel: "Index, " + j.basAr + " = 100", etikett: indexEtikett });
    opt.scales.y.beginAtZero = false;
    opt.scales.y.ticks.callback = function (v) { return talSv(v, 0); };
    ritaArslinjer("diagram-demografi", { ar: j.ar, opt: opt, hojd: 360, serier: [
      linjeSerie("Skolans andel av budgeten", FARG_OMRADE[KUNGSBACKA],
        j.ar.map(function (a) { return j.budgetandel[String(a)]; })),
      linjeSerie("Skolålderns andel av befolkningen", FARG.orange,
        j.ar.map(function (a) { return j.barnandel[String(a)]; }), [7, 4])
    ] });
  }

  /* Två ändpunkter som råkar mötas säger ingenting om vägen dit. Det
     största avståndet under perioden räknas därför fram och skrivs ut
     bredvid – annars kan en text kalla två linjer "samstämmiga" när de
     gått isär i tio år och råkat mötas igen på slutet. Ett år som saknar
     det ena indexet räknas inte. */
  function storstaGap(j) {
    var storst = { gap: 0, ar: null };
    j.ar.forEach(function (a) {
      var bu = j.budgetandel[String(a)], ba = j.barnandel[String(a)];
      if (bu === undefined || ba === undefined) return;
      if (Math.abs(bu - ba) > Math.abs(storst.gap)) {
        storst = { gap: bu - ba, ar: a };
      }
    });
    return storst;
  }

  function demografislutsats(j) {
    var sista = j.ar[j.ar.length - 1];
    var b = j.budgetandel[String(sista)], n = j.barnandel[String(sista)];
    var storst = storstaGap(j);
    return "<p>Sedan " + esc(j.basAr) + " har skolans andel av budgeten rört sig " +
      "till index <strong>" + talSv(b, 1) + "</strong> och skolålderns andel " +
      "av befolkningen till <strong>" + talSv(n, 1) + "</strong> (" +
      esc(sista) + ") &ndash; " + talSv(Math.abs(b - n), 1) +
      " indexenheter isär. Vägen dit var inte rak: som mest skilde de " +
      "<strong>" + talSv(Math.abs(storst.gap), 1) + "</strong> indexenheter " +
      "(" + esc(storst.ar) + "), då budgetandelen låg " +
      K.riktning(storst.gap, 1, { upp: "över", ner: "under", noll: "från" }) +
      " barnandelen.</p>";
  }

  function ritaDemografi() {
    var j = L.data.jamforelse;
    if (!j) { el("sektion-demografi").hidden = true; return; }
    ritaIndexdiagram(j);
    el("kalla-demografi").textContent =
      "Källor: " + L.data.kalla + " (budgetandel) och " +
      L.data.befolkningKalla + " (6–15-åringar). Båda satta till 100 år " +
      j.basAr + ". Y-axeln börjar inte vid noll.";
    el("slutsats-demografi").innerHTML = demografislutsats(j);
    arstabell("tabell-demografi", ["Skolans andel av budgeten (index)",
      "Skolålderns andel av befolkningen (index)", "Antal 6–15-åringar"], j.ar,
    function (a) {
      var bef = L.data.befolkning[String(a)];
      return [visa(j.budgetandel[String(a)], 1), visa(j.barnandel[String(a)], 1),
        visa(bef ? bef.antal : null)];
    });
  }

  S.storstaGap = storstaGap;
  S.ritaDemografi = ritaDemografi;
})();
