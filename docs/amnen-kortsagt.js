/* Slutbetyg per ämne i årskurs 9 — "Kort sagt" och noterna. Alla amnen-
   filer delar läget och hjälparna genom window.AMNESSIDA. */
(function () {
  "use strict";

  var K = window.KIS;
  var talSv = K.talSv;
  var esc = K.esc;
  var S = window.AMNESSIDA;
  var L = S.lage;
  var lasar = S.lasar;

  /* ---------- Kort sagt, noter och metadata ---------- */

  function kortSagt() {
    var f = L.data.sammanfattning[0], s = L.data.sammanfattning[L.data.sammanfattning.length - 1];
    /* Bara ämnen med hela tidsserien — annars jämförs olika långa serier. */
    var med = L.data.amnen.filter(function (a) {
      return L.data.karnamnen.indexOf(a.namn) !== -1 && a.forandring !== null;
    });
    var upp = med.filter(function (a) { return a.forandring > 0; }).length;

    K.visaKortSagt([
      "Läsåret " + esc(lasar(s.ar)) + " låg ämnenas genomsnittliga betygspoäng i " +
        "årskurs 9 på <strong>" + talSv(s.betygspoang, 2) + "</strong> av " +
        esc(L.data.maxPoang) + " i ovägt medel, över de " + L.data.karnamnen.length +
        " ämnen som redovisas samtliga läsår. Varje ämne väger lika tungt: " +
        "det är inte årskullens elevviktade betygssnitt.",
      "Ämnenas andel godkända betyg (A&ndash;E) var i medeltal <strong>" +
        talSv(s.andelAE, 1) + "&nbsp;%</strong>, mot " + talSv(f.andelAE, 1) +
        "&nbsp;% läsåret " + esc(lasar(f.ar)) + ".",
      "Av " + med.length + " ämnen med hela tidsserien har betygspoängen stigit i <strong>" +
        upp + "</strong> sedan " + esc(lasar(f.ar)) + ".",
      "Siffrorna avser <strong>alla skolor i Kungsbacka kommun</strong>, " +
        "kommunala som fristående, sammanräknat."
    ]);
  }

  function noter() {
    var utan = L.data.amnen.filter(function (a) { return !a.redovisas; });
    if (utan.length) {
      K.sattDataNot("not-dolda",
        "Följande ämnen finns i statistiken men redovisas aldrig för Kungsbacka, " +
        "eftersom de bygger på färre än tio elever: <strong>" +
        esc(utan.map(function (a) { return a.namn.toLowerCase(); }).join(", ")) +
        "</strong>. De ingår inte i något diagram.");
    }
  }

  S.kortSagt = kortSagt;
  S.noter = noter;
})();
