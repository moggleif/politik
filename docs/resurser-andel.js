/* Grundskolans resurser — avsnitt 4, skolans andel av driftkostnaden.
   Alla resurser-filer delar läget och hjälparna genom window.RESURSSIDA. */
(function () {
  "use strict";

  var K = window.KIS;
  var el = K.el;
  var talSv = K.talSv;
  var esc = K.esc;
  var visa = K.visaTal;
  var linjeSerie = K.linjeSerie;
  var S = window.RESURSSIDA;
  var L = S.lage;
  var KUNGSBACKA = S.KUNGSBACKA;
  var RIKET = S.RIKET;
  var FARG_OMRADE = S.FARG_OMRADE;
  var omrade = S.omrade;
  var omradesnamn = S.omradesnamn;
  var aren = S.aren;
  var cell = S.cell;
  var arstabell = S.arstabell;
  var ritaArslinjer = S.ritaArslinjer;

  /* ---------- 4. Skolans andel av driftkostnaden ---------- */

  var andelEtikett = function (it) {
    return it.dataset.label + ": " + talSv(it.parsed.y, 1) + " %";
  };

  /* Kungsbacka, och riket streckat när det finns. */
  function andelsserier(ar, kb, ri) {
    var serier = [linjeSerie(omradesnamn(KUNGSBACKA), FARG_OMRADE[KUNGSBACKA],
      ar.map(function (a) { return cell(kb, a); }))];
    if (ri) {
      serier.push(linjeSerie(omradesnamn(RIKET), FARG_OMRADE[RIKET],
        ar.map(function (a) { return cell(ri, a); }), [7, 4]));
    }
    return serier;
  }

  function ritaAndelsdiagram(ar, kb, ri) {
    var opt = K.arsOptions({ ytitel: "Andel av kommunens driftkostnad (%)",
      etikett: andelEtikett });
    opt.scales.y.beginAtZero = false;
    opt.scales.y.ticks.callback = function (v) { return talSv(v, 0) + " %"; };
    ritaArslinjer("diagram-andel",
      { ar: ar, serier: andelsserier(ar, kb, ri), opt: opt, hojd: 360 });
  }

  /* ", mot X % i riket" för Kungsbackas senaste år, eller tomt när riket
     saknar värde det året. */
  function motRiket(kb, ri) {
    if (!ri || cell(ri, kb.sistaAr) === null) return "";
    return ", mot " + talSv(cell(ri, kb.sistaAr), 1) + "&nbsp;% i riket";
  }

  function andelsslutsats(kb, ri) {
    return "<p>År " + esc(kb.sistaAr) + " gick <strong>" +
      talSv(kb.sista, 1) + "&nbsp;%</strong> av Kungsbackas driftkostnad " +
      "till grundskolan" + motRiket(kb, ri) +
      ". Andelen var som högst " + esc(kb.hogstaAr) + " (" +
      talSv(kb.hogsta, 1) + "&nbsp;%) och som lägst " + esc(kb.lagstaAr) +
      " (" + talSv(kb.lagsta, 1) + "&nbsp;%).</p>";
  }

  function ritaAndel() {
    var kb = omrade("andelDrift", KUNGSBACKA);
    var ri = omrade("andelDrift", RIKET);
    if (!kb) { el("sektion-andel").hidden = true; return; }
    var ar = aren(kb);
    ritaAndelsdiagram(ar, kb, ri);
    el("kalla-andel").textContent =
      "Källa: " + L.data.kalla + ". Grundskolans kostnad delad med kommunens " +
      "hela driftkostnad samma år. Y-axeln börjar inte vid noll.";
    el("slutsats-andel").innerHTML = andelsslutsats(kb, ri);
    arstabell("tabell-andel", ["Kungsbacka", "Riket"], ar, function (a) {
      return [visa(cell(kb, a), 1) + "&nbsp;%",
        ri ? visa(cell(ri, a), 1) + "&nbsp;%" : "&ndash;"];
    });
  }

  S.ritaAndel = ritaAndel;
  S.motRiket = motRiket;
})();
