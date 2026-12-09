/* Feriejobb — tabellerna: per år, enkäten, förvaltningarna och de
   övriga sommarjobben. */
(function () {
  "use strict";

  var K = window.KIS;
  var S = window.FERIESIDA;
  var el = K.el;
  var esc = K.esc;
  var talSv = K.talSv;
  var datumSv = K.datumSv;
  var varde = S.varde;
  var fotnoter = S.fotnoter;
  var talMedKallor = S.talMedKallor;
  var arskullCell = S.arskullCell;

  function kolumner(ar) {
    return ar.map(function (a) { return '<th scope="col">' + esc(a) + "</th>"; }).join("");
  }

  /* Årets noter i en egen kolumn, med måttet först. */
  function noter(ar) {
    var delar = [];
    S.data.matt.forEach(function (m) {
      (S.data.noter[m.id][String(ar)] || []).forEach(function (n) {
        delar.push("<strong>" + esc(m.namn) + ":</strong> " + esc(n.text) + " " +
          fotnoter([n.kalla]));
      });
    });
    return '<td class="text">' + (delar.join("<br>") || "&ndash;") + "</td>";
  }

  function arsrad(a) {
    var data = S.data;
    return '<tr><th scope="row">' + esc(a) + "</th>" + data.matt.map(function (m) {
      return "<td>" + talMedKallor(varde(m.id, a)) + "</td>";
    }).join("") + arskullCell(data.arskullar.varden.feriejobb[String(a)]) +
      noter(a) + "</tr>";
  }

  function arskullensKalla() {
    var ak = S.data.arskullar;
    var url = K.sakerUrl(ak.kallaUrl);
    return "Siffrorna inom hakparentes är källor, se listan längre ned. " +
      "Årskullen: " + (url ? '<a href="' + url + '">' + esc(ak.kalla) + "</a>" : esc(ak.kalla)) +
      ", nyckeltal N01832, hämtat " + esc(datumSv(ak.hamtad)) + ".";
  }

  /* Tabellen per år, senaste året först. Varje ruta har sina tal med
     källor och det handlingarna säger runt omkring. Årskullen ur Kolada
     står som sista talkolumn: 15-åringarna den 31 december året före
     sommaren, de som går första året när sommaren kommer. Sidan räknar
     ingen andel – årskullen är en uppskattning av vilka som fick söka,
     inte en räkning av dem. */
  function ritaTabell() {
    var data = S.data;
    el("forklaring-matt").innerHTML = data.matt.map(function (m) {
      return "<strong>" + esc(m.namn) + ":</strong> " + esc(m.forklaring);
    }).join("<br>");
    var huvud = data.matt.map(function (m) {
      return '<th scope="col">' + esc(m.namn) + "</th>";
    }).join("");
    el("tabell-ar").innerHTML =
      '<thead><tr><th scope="col">År</th>' + huvud +
      '<th scope="col">Årskullen<br><small>15 år vid årsskiftet före</small></th>' +
      '<th scope="col" class="text">Det handlingarna säger runt omkring</th>' +
      "</tr></thead><tbody>" + data.ar.slice().reverse().map(arsrad).join("") + "</tbody>";
    el("kalla-tabell").innerHTML = arskullensKalla();
  }

  function enkatensNoter(e) {
    return e.ar.map(function (a) {
      return (S.data.noter.enkat[String(a.ar)] || []).map(function (n) {
        return "<br>" + esc(a.ar) + ": " + esc(n.text) + " " + fotnoter([n.kalla]);
      }).join("");
    }).join("");
  }

  function ritaEnkat() {
    var e = S.data.enkat;
    var huvud = e.ar.map(function (a) {
      return '<th scope="col">' + esc(a.ar) + " " + fotnoter([a.kalla]) + "</th>";
    }).join("");
    var rader = e.fragor.map(function (f) {
      return '<tr><th scope="row">' + esc(f.fraga) + "</th>" + e.ar.map(function (a) {
        return "<td>" + S.medel(a.medel[f.id]) + "</td>";
      }).join("") + "</tr>";
    }).join("");
    el("tabell-enkat").innerHTML =
      '<thead><tr><th scope="col">Fråga</th>' + huvud + "</tr></thead><tbody>" +
      rader + "</tbody>";
    el("kalla-enkat").innerHTML =
      "Medelvärden på skalan 1–5. Siffrorna inom hakparentes är källor." + enkatensNoter(e);
  }

  /* ---------- Var feriearbetarna jobbade ----------
     Förvaltningarnas egna tal, inte en fördelning av feriejobben: de
     flesta förvaltningar anger inget, och talen räknas inte ihop. */

  function forvaltningsCell(v) {
    if (!v) return "<td>&ndash;</td>";
    return "<td>" + (v.ungefar ? "omkring " : "") + talSv(v.varde) + " " +
      fotnoter([v.kalla]) + "</td>";
  }

  function ritaForvaltningar() {
    var f = S.data.forvaltningar;
    var rader = f.rader.map(function (r) {
      return '<tr><th scope="row">' + esc(r.namn) + "</th>" + f.ar.map(function (a) {
        return forvaltningsCell(r.varden[String(a)]);
      }).join("") + "</tr>";
    }).join("");
    el("tabell-forvaltningar").innerHTML =
      '<thead><tr><th scope="col">Förvaltning</th>' + kolumner(f.ar) + "</tr></thead><tbody>" +
      rader + "</tbody>";
  }

  S.ritaTabell = ritaTabell;
  S.ritaEnkat = ritaEnkat;
  S.ritaForvaltningar = ritaForvaltningar;
  S.kolumner = kolumner;
})();
