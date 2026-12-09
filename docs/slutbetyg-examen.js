/* Slutbetyg från Kungsbackas gymnasieskolor — avsnitt 4, examen eller
   studiebevis. Alla slutbetyg-filer delar läget och hjälparna genom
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
  var L = S.lage;
  var MATT = S.MATT;
  var HUVUDMATT = S.HUVUDMATT;
  var visaTal = S.visaTal;

  /* ---------- Avsnitt 4: examen eller studiebevis ----------
     Båda skolorna, oberoende av programfiltret: siffrorna kommer ur
     rapportens egen summeringsrad "Nationella program" för deras
     skolenheter, som också räknar med de utbildningar som är för små för
     att redovisas var för sig. Introduktionsprogrammen ingår inte. */

  function examensData(rader) {
    return {
      labels: rader.map(function (r) { return String(r.ar); }),
      datasets: [
        {
          label: "Gymnasieexamen",
          data: rader.map(function (r) { return r.medExamen; }),
          backgroundColor: FARG.blaMork,
          maxBarThickness: 44
        },
        {
          label: "Studiebevis, ingen examen",
          data: rader.map(function (r) { return r.utanExamen; }),
          backgroundColor: FARG.blaLjus,
          maxBarThickness: 44
        }
      ]
    };
  }

  function examensTooltip(rader) {
    return {
      callbacks: {
        title: function (it) { return "Avgångna " + it[0].label; },
        label: function (it) {
          var r = rader[it.dataIndex];
          return it.dataset.label + ": " + it.parsed.y + " av " +
            r.antal + " elever";
        },
        footer: function (it) {
          var r = rader[it[0].dataIndex];
          return r.andelExamen === null ? "" :
            talSv(r.andelExamen, 1) + " % med examen";
        }
      }
    };
  }

  var EXAMENSAXLAR = {
    x: { stacked: true, grid: { display: false }, border: { color: FARG.baseline } },
    y: {
      stacked: true,
      title: { display: true, text: "Antal avgångselever", color: FARG.muted },
      grid: { color: FARG.grid },
      border: { color: FARG.baseline },
      beginAtZero: true,
      ticks: { precision: 0 }
    }
  };

  function ritaExamensdiagram(rader) {
    rita("diagram-examen", {
      type: "bar",
      data: examensData(rader),
      options: {
        maintainAspectRatio: false,
        responsive: true,
        plugins: {
          legend: { display: true, position: "bottom", labels: { boxWidth: 18 } },
          tooltip: examensTooltip(rader)
        },
        scales: EXAMENSAXLAR
      }
    }, 380);
  }

  function examensSlutsats(rader) {
    var forsta = rader[0], sista = rader[rader.length - 1];
    var html = "<p>" + esc(sista.ar) + " gick <strong>" + esc(sista.medExamen) + " av " +
      esc(sista.antal) + "</strong> avgångselever på de nationella programmen " +
      "ut Aranäs och Elof Lindälv " +
      "med en gymnasieexamen (" + talSv(sista.andelExamen, 1) + " procent). " +
      esc(forsta.ar) + " var det " + esc(forsta.medExamen) + " av " + esc(forsta.antal) +
      " (" + talSv(forsta.andelExamen, 1) + " procent).</p>";
    if (sista.andelGrundlBehorighet !== null) {
      html += "<p>" + talSv(sista.andelGrundlBehorighet, 1) + " procent av " +
        esc(sista.ar) + " års avgångselever på de nationella programmen " +
        "hade grundläggande " +
        "högskolebehörighet. Det är ett annat krav än examen: en elev kan " +
        "ha examen från ett yrkesprogram utan att ha läst till behörigheten.</p>";
    }
    return html;
  }

  function examensTabell(rader) {
    var t = "<caption>Avgångselever på de nationella programmen med och utan " +
      "gymnasieexamen per år, Aranäsgymnasiet och Elof Lindälvs " +
      "gymnasium.</caption>";
    t += "<thead><tr><th scope=\"col\">År</th>" +
      "<th scope=\"col\">Avgångselever</th>" +
      "<th scope=\"col\">Med examen</th>" +
      "<th scope=\"col\">Andel med examen</th>" +
      "<th scope=\"col\">Andel med högskolebehörighet</th>" +
      "<th scope=\"col\">Betygspoäng</th></tr></thead><tbody>";
    rader.forEach(function (r) {
      t += "<tr><td>" + esc(r.ar) + "</td><td>" + esc(r.antal) + "</td><td>" +
        esc(r.medExamen) + "</td><td>" + visaTal(r.andelExamen, MATT[2]) +
        "</td><td>" + visaTal(r.andelGrundlBehorighet, MATT[3]) +
        "</td><td>" + visaTal(r.betygspoang, HUVUDMATT) + "</td></tr>";
    });
    return t + "</tbody>";
  }

  function ritaExamen() {
    var rader = L.data.sammanfattning.filter(function (r) {
      return r.medExamen !== null;
    });
    el("sektion-examen").hidden = !rader.length;
    if (!rader.length) return;
    ritaExamensdiagram(rader);
    el("kalla-examen").textContent =
      "Antalet elever är framräknat ur andelen med examen och avrundat till " +
      "hela elever. Staplarna omfattar samtliga nationella program på de " +
      "två skolorna, även de för små för att redovisas var för sig.";
    el("slutsats-examen").innerHTML = examensSlutsats(rader);
    el("tabell-examen").innerHTML = examensTabell(rader);
  }

  S.ritaExamen = ritaExamen;
})();
