/* Startsidan — korten om vad grundskolan kostar och resurserna till
   skolan. Alla index-filer delar funktionerna genom window.STARTSIDA. */
(function () {
  "use strict";

  var K = window.KIS;
  var talSv = K.talSv;
  var esc = K.esc;
  var S = window.STARTSIDA;
  var rad = S.rad;

  /* Den reala förändringen sedan rikets första år, så att kommunens och
     rikets förändring avser samma period; null utan värden det året. */
  function realForandring(kb, ri) {
    var from = String(ri.forstaAr);
    var kbFran = kb.varden[from] && kb.varden[from].fast;
    var riFran = ri.varden[from] && ri.varden[from].fast;
    if (!kbFran || !riFran) return null;
    return rad("Real förändring sedan " + esc(from) + ", Kungsbacka mot riket",
      talSv(100 * (kb.sistaFast / kbFran - 1), 1) + " % mot " +
      talSv(100 * (ri.sistaFast / riFran - 1), 1) + " %");
  }

  function motRiket(kb) {
    var post = kb.varden[String(kb.sistaAr)];
    var diff = post ? post.motRiket : null;
    if (diff === null || diff === undefined) return null;
    return rad("Kungsbacka mot riket " + esc(kb.sistaAr), K.medTecken(diff, 1) + " %");
  }

  function kostnadsKort(data) {
    var matt = data && data.kostnadPerElev ? data.kostnadPerElev.filter(function (m) {
      return m.nyckel === "kommunal";
    }).pop() : null;
    var kb = matt ? matt.omraden["1384"] : null;
    if (!kb) return null;
    var ri = matt.omraden["0000"];
    var rader = [rad("Kostnad per elev " + esc(kb.sistaAr) +
      ", kommunens egna skolor", talSv(kb.sista) + " kr")];
    if (ri) rader = rader.concat([realForandring(kb, ri), motRiket(kb)]);
    return { rader: rader.filter(function (r) { return r !== null; }),
      texter: { "undertext-kostnader": "Kungsbacka " + kb.forstaAr + "–" + kb.sistaAr +
        " och riket, omräknat till " + data.prisniva + " års prisnivå." } };
  }

  function kungsbackasSerie(data, nyckel) {
    var s = data.serier.filter(function (x) { return x.nyckel === nyckel; }).pop();
    return s ? s.omraden["1384"] : null;
  }

  function resursKort(data) {
    var avv = data && data.serier ? kungsbackasSerie(data, "avvikelseProcent") : null;
    if (!avv) return null;
    var andel = kungsbackasSerie(data, "andelDrift");
    var rader = [rad("Avvikelse från referenskostnaden " + esc(avv.sistaAr),
      K.medTecken(avv.sista, 1) + " %")];
    if (andel) {
      rader.push(rad("Grundskolans andel av kommunens driftkostnad",
        talSv(andel.sista, 1) + " %"));
    }
    return { rader: rader, texter: { "undertext-resurser":
      "Avvikelse och budgetandel " + avv.forstaAr + "–" + avv.sistaAr +
      "; inga belopp inflationsjusteras." } };
  }

  S.kostnadsKort = kostnadsKort;
  S.resursKort = resursKort;
})();
