/* Slutbetyg från Kungsbackas gymnasieskolor — avsnitt 1:s slutsatstext
   och tabell. Alla slutbetyg-filer delar läget och hjälparna genom
   window.SLUTBETYGSIDA. */
(function () {
  "use strict";

  var K = window.KIS;
  var el = K.el;
  var talSv = K.talSv;
  var esc = K.esc;
  var S = window.SLUTBETYGSIDA;
  var L = S.lage;
  var visaTal = S.visaTal;
  var visaTalMedOrsak = S.visaTalMedOrsak;
  var TECKENFORKLARING = S.TECKENFORKLARING;
  var arsskala = S.arsskala;
  var synligaProgram = S.synligaProgram;
  var skolText = S.skolText;

  /* Bara serier som finns både första och sista året går att jämföra
     över hela perioden. Övriga har startat, lagts ned eller varit för små
     däremellan. Störst ökning först. */
  function helaPerioden(serier, ar) {
    var forsta = L.data.ar[0], sista = L.data.ar[L.data.ar.length - 1];
    var rader = serier.map(function (s) {
      var a = s.varden[ar.indexOf(forsta)], b = s.varden[ar.indexOf(sista)];
      return (a !== null && b !== null)
        ? { etikett: s.etikett, forsta: a, sista: b, diff: b - a } : null;
    }).filter(Boolean);
    rader.sort(function (a, b) { return b.diff - a.diff; });
    return rader;
  }

  function hogstOchLagst(serier, ar, matt) {
    var sista = L.data.ar[L.data.ar.length - 1];
    var senast = serier.map(function (s) {
      var v = s.varden[ar.indexOf(sista)];
      return v === null ? null : { etikett: s.etikett, v: v };
    }).filter(Boolean);
    if (!senast.length) return "";
    var hogst = senast[0], lagst = senast[senast.length - 1];
    return "<p>Av de utbildningar som redovisas <strong>" + esc(sista) +
      "</strong> hade " + esc(hogst.etikett) + " högst " +
      matt.namn.toLowerCase() + " (" + visaTal(hogst.v, matt) + ")" +
      (senast.length > 1
        ? " och " + esc(lagst.etikett) + " lägst (" + visaTal(lagst.v, matt) + ")."
        : ".") + "</p>";
  }

  function okningOchMinskning(rader, matt) {
    var forsta = L.data.ar[0], sista = L.data.ar[L.data.ar.length - 1];
    var upp = rader[0], ner = rader[rader.length - 1];
    var stigande = rader.filter(function (r) { return r.diff > 0; }).length;
    var html = "<p>Av de " + rader.length + " utbildningar som redovisas både " +
      esc(forsta) + " och " + esc(sista) + " har <strong>" + stigande +
      "</strong> högre värde " + esc(sista) + " än " + esc(forsta) + ".";
    if (upp.diff > 0) {
      html += " Störst ökning har " + esc(upp.etikett) + ": " +
        visaTal(upp.forsta, matt) + " till " + visaTal(upp.sista, matt) + " (+" +
        talSv(upp.diff, matt.dec) + ").";
    }
    if (ner.diff < 0) {
      html += " Störst minskning har " + esc(ner.etikett) + ": " +
        visaTal(ner.forsta, matt) + " till " + visaTal(ner.sista, matt) + " (−" +
        talSv(Math.abs(ner.diff), matt.dec) + ").";
    }
    return html + "</p>";
  }

  function ritaSlutsatsUtveckling(serier, matt) {
    var ar = arsskala();
    var rader = helaPerioden(serier, ar);
    el("slutsats-utveckling").innerHTML = hogstOchLagst(serier, ar, matt) +
      (rader.length ? okningOchMinskning(rader, matt) : "") +
      "<p>En utbildning redovisas de år den hade minst tio " +
      "avgångselever. Antalet avgångselever bakom varje punkt står i " +
      "rutan som visas när du pekar på punkten.</p>";
  }

  function ritaTabellUtveckling(matt) {
    var ar = L.data.ar;
    var lista = synligaProgram();
    var t = "<caption>" + matt.namn + " per utbildning och år, Kungsbacka. " +
      "Teckenförklaring under tabellen.</caption>";
    t += "<thead><tr><th scope=\"col\">Utbildning</th><th scope=\"col\">Skola</th>";
    ar.forEach(function (a) { t += "<th scope=\"col\">" + esc(a) + "</th>"; });
    t += "</tr></thead><tbody>";
    lista.forEach(function (u) {
      t += "<tr><td>" + esc(u.namn) + "</td><td>" + esc(skolText(u)) + "</td>";
      ar.forEach(function (a) {
        t += "<td>" + visaTalMedOrsak(u, a, matt) + "</td>";
      });
      t += "</tr>";
    });
    t += "</tbody>";
    el("tabell-utveckling").innerHTML = t;
    el("teckenforklaring-utveckling").innerHTML = TECKENFORKLARING;
  }

  S.helaPerioden = helaPerioden;
  S.ritaSlutsatsUtveckling = ritaSlutsatsUtveckling;
  S.ritaTabellUtveckling = ritaTabellUtveckling;
})();
