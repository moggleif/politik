/* Feriejobb — övriga sommarjobb.

   Grupperna räknas inte ihop med feriejobben eller med varandra: de
   mäts på olika sätt och vid olika tidpunkter. Feriejobben står överst
   för jämförelsens skull, med samma tal som tabellen per år. */
(function () {
  "use strict";

  var K = window.KIS;
  var S = window.FERIESIDA;
  var el = K.el;
  var esc = K.esc;
  var talSv = K.talSv;
  var fotnoter = S.fotnoter;

  function liten(text) {
    return "<br><small>" + text + "</small>";
  }

  function sommarCell(v) {
    if (!v) return "<td>&ndash;</td>";
    var html = talSv(v.varde);
    if (v.behov !== null) html += " av " + talSv(v.behov) + " beställda";
    html += " " + fotnoter([v.kalla]);
    if (v.tillganglighet !== null) {
      html += liten("och omkring " + talSv(v.tillganglighet) + " som bara anmält sig tillgängliga");
    }
    if (v.anmarkning) html += liten(esc(v.anmarkning));
    return "<td>" + html + "</td>";
  }

  function radMed(rubrik, ar, cell) {
    return '<tr><th scope="row">' + rubrik + "</th>" + ar.map(cell).join("") + "</tr>";
  }

  function ferierad(ar) {
    return radMed("Feriejobb, tillsatta i hela kommunen" + liten("Gymnasieettor"), ar, function (a) {
      return "<td>" + S.talMedKallor(S.varde("tillsatta", a)) + "</td>";
    });
  }

  function sjuttonrad(ar) {
    var alla = S.data.arskullar.varden.sjuttonaringar;
    return radMed("Alla 17-åringar i kommunen" + liten("16 år den 31 december året före, enligt Kolada"),
      ar, function (a) { return S.arskullCell(alla[String(a)]); });
  }

  function grupprad(g, sj) {
    var alder = esc(g.alder) + (g.alder_kalla ? " " + fotnoter([g.alder_kalla]) : "");
    return radMed(esc(g.namn) + liten("Ålder: " + alder), sj.ar, function (a) {
      return sommarCell(sj.varden[g.id][String(a)]);
    }) + (g.id === "17-aringar" ? sjuttonrad(sj.ar) : "");
  }

  function ritaSommarjobb() {
    var sj = S.data.sommarjobb;
    var rader = sj.grupper.map(function (g) { return grupprad(g, sj); }).join("");
    el("tabell-sommarjobb").innerHTML =
      '<thead><tr><th scope="col">Grupp och ålder</th>' + S.kolumner(sj.ar) +
      "</tr></thead><tbody>" + ferierad(sj.ar) + rader + "</tbody>";
    el("forklaring-grupper").innerHTML = sj.grupper.map(function (g) {
      return "<dt>" + esc(g.namn) + "</dt><dd>" + esc(g.forklaring) + "</dd>";
    }).join("");
  }

  S.sommarCell = sommarCell;
  S.ritaSommarjobb = ritaSommarjobb;
})();
