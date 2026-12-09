/* Grundskolans resurser — avsnitt 1 och 2, avvikelsen i procent och i
   kronor. Alla resurser-filer delar läget och hjälparna genom
   window.RESURSSIDA. */
(function () {
  "use strict";

  var K = window.KIS;
  var el = K.el;
  var talSv = K.talSv;
  var esc = K.esc;
  var S = window.RESURSSIDA;
  var L = S.lage;
  var KUNGSBACKA = S.KUNGSBACKA;
  var omrade = S.omrade;
  var aren = S.aren;
  var cell = S.cell;
  var medTecken = S.medTecken;
  var reformer = S.reformer;
  var stapelSerie = S.stapelSerie;
  var nollinje = S.nollinje;
  var arstabell = K.arstabell;

  /* Avvikelsen som staplar kring nollinjen, med reformåren markerade. */
  function avvikelsestaplar(ar, varden, opt) {
    return {
      type: "bar",
      data: { labels: ar.map(String), datasets: [stapelSerie("Avvikelse", varden)] },
      options: opt,
      plugins: [K.regimmarkering(reformer())]
    };
  }

  /* ---------- 1. Avvikelsen i procent ---------- */

  var procentEtikett = function (it) {
    var v = it.parsed.y;
    return K.medTecken(v, 1) + " % mot referenskostnaden";
  };

  function ritaProcentdiagram(ar, varden) {
    var opt = nollinje(K.arsOptions({ ytitel: "Avvikelse från referenskostnaden (%)",
      etikett: procentEtikett }));
    opt.scales.y.ticks.callback = function (v) { return talSv(v, 0) + " %"; };
    K.rita("diagram-avvikelse", avvikelsestaplar(ar, varden, opt), 380);
  }

  /* Räknat ur serien, aldrig påstått: hur många år låg över respektive
     under noll. En text som säger "varje år" måste hålla för varje år. */
  function procentslutsats(o, varden) {
    var under = varden.filter(function (v) { return v < 0; }).length;
    var over = varden.filter(function (v) { return v > 0; }).length;
    return "<p>Av " + varden.length + " redovisade år låg Kungsbacka under sin " +
      "referenskostnad <strong>" + under + "</strong> år och över den " +
      over + " år. Avvikelsen har rört sig mellan " + talSv(o.lagsta, 1) +
      "&nbsp;% (" + esc(o.lagstaAr) + ") och " + medTecken(o.hogsta, 1) +
      "&nbsp;% (" + esc(o.hogstaAr) + "). Senast, " + esc(o.sistaAr) +
      ", låg den på <strong>" + talSv(o.sista, 1) + "&nbsp;%</strong>.</p>";
  }

  function ritaAvvikelse() {
    var o = omrade("avvikelseProcent", KUNGSBACKA);
    var ar = aren(o);
    var varden = ar.map(function (a) { return cell(o, a); });
    ritaProcentdiagram(ar, varden);
    el("kalla-avvikelse").textContent =
      "Källa: " + L.data.kalla + ". Noll = kommunen lägger vad strukturen " +
      "motiverar, vilket också är rikets värde. Streckade linjer: år då " +
      "kostnadsutjämningen ändrades.";
    K.sattDataNot("not-avvikelse",
      "Ett negativt tal betyder att kommunen lägger <em>mindre</em> än " +
      "referenskostnaden, inte att den lägger för lite. Referenskostnaden " +
      "är vad en kommun med den här strukturen typiskt lägger &ndash; ingen norm.");
    el("slutsats-avvikelse").innerHTML = procentslutsats(o, varden);
    arstabell("tabell-avvikelse", ["Avvikelse från referenskostnaden"], ar,
      function (a) { return [medTecken(cell(o, a), 1) + "&nbsp;%"]; });
  }

  /* ---------- 2. Avvikelsen i kronor ---------- */

  var kronorEtikett = function (it) {
    var v = it.parsed.y;
    return K.medTecken(v, 1) + " miljoner kronor";
  };

  function kronorslutsats(o) {
    return "<p>År " + esc(o.sistaAr) + " motsvarade avvikelsen <strong>" +
      talSv(Math.abs(o.sista), 1) + " miljoner kronor</strong> " +
      K.riktning(o.sista, 1, { upp: "över", ner: "under", noll: "från" }) +
      " referenskostnaden. Störst var " +
      "den " + esc(o.lagstaAr) + " (" + talSv(Math.abs(o.lagsta), 1) +
      " miljoner).</p>";
  }

  function ritaKronor() {
    var o = omrade("avvikelseMkr", KUNGSBACKA);
    if (!o) { el("sektion-kronor").hidden = true; return; }
    var ar = aren(o);
    var varden = ar.map(function (a) { return cell(o, a); });
    var opt = nollinje(K.arsOptions({ ytitel: "Avvikelse (miljoner kronor)",
      etikett: kronorEtikett }));
    K.rita("diagram-kronor", avvikelsestaplar(ar, varden, opt), 340);
    el("kalla-kronor").textContent =
      "Källa: " + L.data.kalla + ". Samma avvikelse som ovan, i pengar.";
    el("slutsats-kronor").innerHTML = kronorslutsats(o);
    arstabell("tabell-kronor", ["Avvikelse (mkr)"], ar,
      function (a) { return [medTecken(cell(o, a), 1)]; });
  }

  S.ritaAvvikelse = ritaAvvikelse;
  S.ritaKronor = ritaKronor;
  S.procentslutsats = procentslutsats;
})();
