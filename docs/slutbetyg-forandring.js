/* Slutbetyg från Kungsbackas gymnasieskolor — avsnitt 3, förändringen
   över mätperioden. Alla slutbetyg-filer delar läget och hjälparna genom
   window.SLUTBETYGSIDA. */
(function () {
  "use strict";

  var K = window.KIS;
  var FARG = K.FARG;
  var el = K.el;
  var talSv = K.talSv;
  var esc = K.esc;
  var rita = K.rita;
  var S = window.SLUTBETYGSIDA;
  var synligaProgram = S.synligaProgram;
  var kort = S.kort;
  var skolText = S.skolText;
  var harFlyttat = S.harFlyttat;

  /* ---------- Avsnitt 3: förändring över mätperioden ---------- */

  /* Utbildningarna med minst två mätår, störst ökning först. */
  function forandringsRader(lista) {
    var rader = lista.filter(function (u) {
      return u.forandring !== null && u.antalArMedPoang >= 2;
    });
    rader.sort(function (a, b) { return b.forandring - a.forandring; });
    return rader;
  }

  function forandringsEtikett(rader) {
    return function (it) {
      var u = rader[it.dataIndex];
      var flyttat = harFlyttat(u);
      return [
        u.forstaAr + ": " + talSv(u.forsta, 1) +
          (flyttat ? " (" + kort(u.forstaSkola) + ")" : ""),
        u.sistaAr + ": " + talSv(u.sista, 1) +
          (flyttat ? " (" + kort(u.sistaSkola) + ")" : ""),
        K.riktning(u.forandring, 1, { upp: "Upp ", ner: "Ner ", noll: "Oförändrat, " }) +
          talSv(Math.abs(u.forandring), 1) + " betygspoäng"
      ];
    };
  }

  function ritaForandringsdiagram(rader) {
    rita("diagram-forandring", K.liggandeStaplar({
      etiketter: rader.map(function (u) { return u.namn; }),
      varden: rader.map(function (u) { return u.forandring; }),
      farger: rader.map(function (u) {
        return u.forandring >= 0 ? FARG.bla : FARG.rod;
      }),
      titel: "Förändring i betygspoäng, första till sista mätår",
      tick: function (v) { return K.medTecken(v, 1); },
      etikett: forandringsEtikett(rader)
    }), K.stapelhojd(rader.length, 100));
  }

  function forandringsSlutsats(rader) {
    var upp = rader.filter(function (u) { return u.forandring > 0; }).length;
    var ner = rader.filter(function (u) { return u.forandring < 0; }).length;
    var html = "<p><strong>" + upp + " av " + rader.length +
      "</strong> utbildningar i Kungsbacka har högre betygspoäng vid sitt " +
      "sista mätår än vid sitt första, " + ner + " har lägre.</p>";
    var flyttade = rader.filter(harFlyttat).length;
    if (flyttade) {
      html += "<p>" + flyttade + " av dem har bytt skola under perioden. " +
        "Jämförelsen gäller programmet, inte skolan &ndash; peka på stapeln " +
        "för att se var respektive mätår ligger.</p>";
    }
    var kortaste = rader.filter(function (u) { return u.antalArMedPoang === 2; }).length;
    if (kortaste) {
      html += "<p>" + kortaste + " av utbildningarna har två mätår. " +
        "Förändringen är för dem skillnaden mellan de två redovisade " +
        "årskullarna.</p>";
    }
    return html;
  }

  function forandringsTabell(rader) {
    var t = "<caption>Förändring i genomsnittlig betygspoäng per utbildning, " +
      "Kungsbacka.</caption>";
    t += "<thead><tr><th scope=\"col\">Utbildning</th><th scope=\"col\">Skola</th>" +
      "<th scope=\"col\">Första mätåret</th>" +
      "<th scope=\"col\">Sista mätåret</th><th scope=\"col\">Förändring</th>" +
      "<th scope=\"col\">Antal mätår</th></tr></thead><tbody>";
    rader.forEach(function (u) {
      t += "<tr><td>" + esc(u.namn) + "</td><td>" + esc(skolText(u)) + "</td><td>" +
        esc(u.forstaAr) + ": " + talSv(u.forsta, 1) +
        "</td><td>" + esc(u.sistaAr) + ": " + talSv(u.sista, 1) + "</td><td>" +
        K.medTecken(u.forandring, 1) +
        "</td><td>" + esc(u.antalArMedPoang) + "</td></tr>";
    });
    return t + "</tbody>";
  }

  function ritaForandring() {
    var rader = forandringsRader(synligaProgram());
    el("sektion-forandring").hidden = !rader.length;
    if (!rader.length) return;
    ritaForandringsdiagram(rader);
    el("kalla-forandring").textContent =
      "Blå stapel = högre betygspoäng vid sista mätåret än vid det första, " +
      "röd = lägre.";
    el("slutsats-forandring").innerHTML = forandringsSlutsats(rader);
    el("tabell-forandring").innerHTML = forandringsTabell(rader);
  }

  S.forandringsRader = forandringsRader;
  S.ritaForandring = ritaForandring;
})();
