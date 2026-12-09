/* Grundskolans resurser — avsnitt 3, faktisk kostnad mot referenskostnad.
   Alla resurser-filer delar läget och hjälparna genom window.RESURSSIDA. */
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
  var omrade = S.omrade;
  var cell = S.cell;
  var medTecken = S.medTecken;
  var arstabell = K.arstabell;
  var ritaArslinjer = K.ritaArslinjer;

  /* ---------- 3. Faktisk kostnad mot referenskostnad ---------- */

  /* Bara de år där kvoten mellan linjerna faktiskt ger avvikelsen i
     diagrammet ovanför. Bygget prövar det år för år; källans två serier
     går isär för ett par tidiga år, och att rita dem ändå skulle låta
     läsaren räkna fram ett annat tal ur tabellen än stapeln visar. */
  function referensurval(data) {
    var faktisk = omrade("faktisk", KUNGSBACKA);
    var referens = omrade("referens", KUNGSBACKA);
    var jf = data.referensJamforelse || { ar: [], utelamnade: [] };
    if (!faktisk || !referens || !jf.ar.length) return null;
    return { faktisk: faktisk, referens: referens, ar: jf.ar.slice(),
      utelamnade: jf.utelamnade || [] };
  }

  var referensEtikett = function (it) {
    return it.dataset.label + ": " + talSv(it.parsed.y) + " kr";
  };

  function ritaReferensdiagram(R) {
    var opt = K.arsOptions({ ytitel: "Kronor per elev", etikett: referensEtikett });
    opt.scales.y.beginAtZero = true;
    ritaArslinjer("diagram-referens", { ar: R.ar, opt: opt, hojd: 380, serier: [
      linjeSerie("Kommunens nettokostnad", FARG_OMRADE[KUNGSBACKA],
        R.ar.map(function (a) { return cell(R.faktisk, a); })),
      linjeSerie("Referenskostnad", FARG.gra,
        R.ar.map(function (a) { return cell(R.referens, a); }), [7, 4])
    ] });
  }

  function referensslutsats(R) {
    var sista = R.ar[R.ar.length - 1];
    var diff = cell(R.faktisk, sista) - cell(R.referens, sista);
    return "<p>År " + esc(sista) + " var kommunens nettokostnad <strong>" +
      talSv(cell(R.faktisk, sista)) + " kr</strong> per elev, mot en " +
      "referenskostnad på " + talSv(cell(R.referens, sista)) + " kr &ndash; " +
      talSv(Math.abs(diff)) + " kr per elev " +
      K.riktning(diff, 0, { upp: "över", ner: "under", noll: "från" }) +
      " den. Bilden visar " + R.ar.length +
      " år, " + esc(R.ar[0]) + "&ndash;" + esc(sista) + ".</p>";
  }

  function visaUtelamnade(utelamnade) {
    if (!utelamnade.length) return;
    K.sattDataNot("not-referens",
      "Åren " + utelamnade.map(esc).join(" och ") + " utelämnas här. " +
      "För dem ger källans nettokostnad delad med källans referenskostnad " +
      "inte den avvikelse som redovisas i diagrammet ovanför &ndash; de två " +
      "serierna verkar räknade på olika grund de åren. De ingår i " +
      "avvikelsediagrammet, som bygger på ett publicerat tal.");
  }

  function ritaReferens() {
    var R = referensurval(L.data);
    if (!R) { el("sektion-referens").hidden = true; return; }
    ritaReferensdiagram(R);
    el("kalla-referens").textContent =
      "Källa: " + L.data.kalla + ". Grundskolan F–9. Nettokostnad = efter " +
      "intäkter, avgifter och riktade statsbidrag. Linjerna jämförs år för " +
      "år – aldrig mellan år, och därför behövs ingen prisomräkning.";
    el("slutsats-referens").innerHTML = referensslutsats(R);
    visaUtelamnade(R.utelamnade);
    arstabell("tabell-referens",
      ["Nettokostnad (kr/elev)", "Referenskostnad (kr/elev)", "Skillnad"], R.ar,
      function (a) {
        var f = cell(R.faktisk, a), r = cell(R.referens, a);
        return [visa(f), visa(r), medTecken(f - r, 0)];
      });
  }

  S.ritaReferens = ritaReferens;
  S.referensurval = referensurval;
})();
