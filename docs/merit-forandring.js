/* Meritvärden på Kungsbackas gymnasieskolor — avsnitt 3, förändringen
   över mätperioden. Alla merit-filer delar läget och hjälparna genom
   window.MERITSIDA. */
(function () {
  "use strict";

  var K = window.KIS;
  var FARG = K.FARG;
  var el = K.el;
  var talSv = K.talSv;
  var esc = K.esc;
  var rita = K.rita;
  var S = window.MERITSIDA;
  var L = S.lage;

  /* ---------- Avsnitt 3: förändring över mätperioden ---------- */

  /* Programmen med minst två mätår, störst ökning först. */
  function forandringsRader(program) {
    var rader = program.filter(function (p) {
      return p.forandring !== null && p.antalArMedMedel >= 2;
    });
    rader.sort(function (a, b) { return b.forandring - a.forandring; });
    return rader;
  }

  function forandringsEtikett(rader) {
    return function (it) {
      var p = rader[it.dataIndex];
      return [
        p.forstaAr + ": " + talSv(p.forsta, 1),
        p.sistaAr + ": " + talSv(p.sista, 1),
        K.riktning(p.forandring, 1, { upp: "Upp ", ner: "Ner ", noll: "Oförändrat, " }) +
          talSv(Math.abs(p.forandring), 1) + " meritpoäng"
      ];
    };
  }

  function ritaForandringsdiagram(rader) {
    rita("diagram-forandring", K.liggandeStaplar({
      etiketter: rader.map(function (p) {
        return [p.etikett, p.forstaAr + "–" + p.sistaAr];
      }),
      varden: rader.map(function (p) { return p.forandring; }),
      farger: rader.map(function (p) {
        return p.forandring >= 0 ? FARG.bla : FARG.rod;
      }),
      titel: "Förändring i ovägt inriktningssnitt, första till sista mätår",
      tick: function (v) { return K.medTecken(v); },
      etikett: forandringsEtikett(rader)
    }), K.stapelhojd(rader.length, 100));
  }

  function forandringsSlutsats(rader) {
    var upp = rader.filter(function (p) { return p.forandring > 0; }).length;
    var ner = rader.filter(function (p) { return p.forandring < 0; }).length;
    var html = "<p><strong>" + upp + " av " + rader.length +
      "</strong> program har ett högre ovägt inriktningssnitt vid sitt sista " +
      "mätår än vid sitt första, " + ner + " har lägre.</p>";
    var spann = rader.map(function (p) { return p.sistaAr - p.forstaAr; });
    var minSpann = Math.min.apply(null, spann), maxSpann = Math.max.apply(null, spann);
    if (minSpann !== maxSpann) {
      html += "<p>Mätperioderna är olika långa: från " + minSpann +
        " till " + maxSpann + " år mellan första och sista mätåret. " +
        "Staplarna är därför inte jämförbara som förändringstakt &ndash; " +
        "varje stapel är skillnaden mellan två enskilda årskullar, oavsett " +
        "hur många år som ligger emellan.</p>";
    }
    var kortaste = rader.filter(function (p) { return p.antalArMedMedel === 2; }).length;
    if (kortaste) {
      html += "<p>" + kortaste + " av programmen har bara två mätår.</p>";
    }
    return html;
  }

  function forandringsTabell(rader) {
    var t = "<caption>Förändring i programmens ovägda genomsnitt av " +
      "inriktningarnas medelmeritvärden.</caption>";
    t += "<thead><tr><th scope=\"col\">Program</th><th scope=\"col\">Första mätåret</th>" +
      "<th scope=\"col\">Sista mätåret</th><th scope=\"col\">Förändring</th>" +
      "<th scope=\"col\">År mellan mätåren</th>" +
      "<th scope=\"col\">Antal mätår</th></tr></thead><tbody>";
    rader.forEach(function (p) {
      t += "<tr><td>" + esc(p.etikett) + "</td><td>" + esc(p.forstaAr) + ": " +
        talSv(p.forsta, 1) + "</td><td>" + esc(p.sistaAr) + ": " + talSv(p.sista, 1) +
        "</td><td>" + K.medTecken(p.forandring, 1) + "</td><td>" +
        esc(p.sistaAr - p.forstaAr) + "</td><td>" + esc(p.antalArMedMedel) +
        "</td></tr>";
    });
    return t + "</tbody>";
  }

  function ritaForandring() {
    var rader = forandringsRader(L.data.program);
    el("sektion-forandring").hidden = !rader.length;
    if (!rader.length) return;
    ritaForandringsdiagram(rader);
    el("kalla-forandring").textContent =
      "Blå stapel = högre värde vid sista mätåret än vid det första, " +
      "röd = lägre. Programmets värde är ett ovägt genomsnitt av dess " +
      "inriktningars medelmeritvärden. Mätperioden står under varje namn " +
      "och skiljer sig mellan programmen: staplarna är lika långa vid lika " +
      "stor förändring, oavsett om den skett över två år eller nio.";
    el("slutsats-forandring").innerHTML = forandringsSlutsats(rader);
    el("tabell-forandring").innerHTML = forandringsTabell(rader);
  }

  S.forandringsRader = forandringsRader;
  S.ritaForandring = ritaForandring;
})();
