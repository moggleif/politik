/* Elevenkäter i Kungsbackas skolor — översikten. Alla enkater-filer delar
   läget och hjälparna genom window.ENKATSIDA. */
(function () {
  "use strict";

  var K = window.KIS;
  var el = K.el;
  var esc = K.esc;
  var S = window.ENKATSIDA;
  var L = S.lage;
  var OVERSIKT = S.OVERSIKT;
  var serierFor = S.serierFor;
  var punktI = S.punktI;
  var senasteAr = S.senasteAr;
  var valjSerie = S.valjSerie;
  var vard = S.vard;
  var svagNot = S.svagNot;

  /* ---------- Översikten ---------- */

  function oversiktRubrik() {
    return "<thead><tr><th scope=\"col\">Skola</th><th scope=\"col\">Huvudman</th>" +
      "<th scope=\"col\">Mätår</th><th scope=\"col\">Antal svar</th>" +
      OVERSIKT.map(function (o) {
        return "<th scope=\"col\">" + esc(L.omrade[o]) + "</th>";
      }).join("") + "</tr></thead>";
  }

  /* En rad i översikten: det senaste mätåret, antalet svar (det största
     i något område det året) och ett värde per område. Null när serierna
     saknar värden. */
  function oversiktRad(namnHtml, huvudman, serier) {
    var ar = senasteAr(serier);
    if (ar === null) return null;
    var n = 0;
    var celler = OVERSIKT.map(function (o) {
      var s = valjSerie(serier, o, ar);
      if (!s) return "<td>&ndash;</td>";
      var p = punktI(s, ar);
      if (p[2]) n = Math.max(n, p[2]);
      return "<td>" + esc(vard(p[1])) + "</td>";
    }).join("");
    return "<tr><th scope=\"row\">" + namnHtml + "</th><td>" + esc(huvudman) +
      "</td><td>" + esc(ar) + "</td><td>" + (n ? esc(n) : "&ndash;") + "</td>" +
      celler + "</tr>";
  }

  /* Skolorna som filtren för huvudman och skolform släpper igenom. */
  function filtreradeSkolor(hm, sf) {
    return L.data.skolor.filter(function (s) {
      return (hm === "alla" || s.huvudman.toLowerCase() === hm) &&
        (sf === "alla" || s.skolform.indexOf(sf) !== -1);
    });
  }

  function jamforelseRader(g) {
    return [["kungsbacka", "Kungsbacka kommun (Skolenkäten)"], ["riket", "Riket (Skolenkäten)"]]
      .map(function (par) {
        return oversiktRad(esc(par[1]), "Jämförelse", serierFor(par[0], g, "SI"));
      }).filter(Boolean);
  }

  function skolRader(g, skolor) {
    return skolor.map(function (s) {
      return oversiktRad("<a href=\"enkater.html?skola=" + encodeURIComponent(s.id) +
        "&amp;sgrupp=" + encodeURIComponent(g) + "#sektion-skola\">" +
        esc(s.namn) + "</a>", s.huvudman, serierFor(s.id, g, "SI"));
    }).filter(Boolean);
  }

  function ritaOversikt() {
    var g = el("grupp-valjare").value;
    var skolrader = skolRader(g, filtreradeSkolor(el("huvudman-valjare").value,
      el("skolform-valjare").value));
    var antalSkolor = skolrader.length;
    el("tabell-oversikt").innerHTML = oversiktRubrik() + "<tbody>" +
      jamforelseRader(g).concat(skolrader).join("") + "</tbody>";
    K.sattDataNot("not-oversikt", svagNot(g) || (antalSkolor === 0
      ? "Inga skolor har svar i Skolenkäten för den här gruppen med de valda filtren." : ""));
    el("kalla-oversikt").textContent = "Källa: Skolinspektionens Skolenkät. " +
      antalSkolor + " skolor. Index 0–10; \"..\" betyder att Skolinspektionen inte " +
      "redovisar värdet (färre än fem svar), \"–\" att området inte finns det året.";
  }

  S.filtreradeSkolor = filtreradeSkolor;
  S.ritaOversikt = ritaOversikt;
})();
