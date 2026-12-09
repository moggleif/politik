/* Barn och unga 0–15 år — det delade: serierna, deras färger och
   tabellernas och diagrammens stomme. Läggs på window.BEFSIDA och
   används av befolkning-antal.js, befolkning-jamfor.js och
   befolkning.js. */
(function () {
  "use strict";

  var K = window.KIS;
  var PALETT = K.PALETT;
  var esc = K.esc;

  var S = {
    HUVUD: "0-15",      // sidans huvudgrupp
    JAMFOR: null        // gymnasieåldern, som jämförelse – sätts ur datat
  };

  /* Fast färg per serie — färgen följer gruppen, aldrig dess ordning
     i ett filtrerat urval. Gymnasiegruppen heter 16-19 i Kungsbacka och
     16-18 i Varberg; den får PALETT[1] oavsett namn (sattJamfor). */
  S.SERIEFARG = {
    "0-15": PALETT[0],
    "total": PALETT[2]
  };

  S.hittaSerie = function (data, nyckel) {
    return data.serier.filter(function (s) { return s.nyckel === nyckel; })[0] || null;
  };

  /* Jämförelsegruppen är den serie som varken är huvudgruppen eller
     hela folkmängden. */
  S.jamforNyckel = function (data) {
    var andra = data.serier.filter(function (s) { return s.nyckel !== S.HUVUD && s.nyckel !== "total"; });
    return andra.length ? andra[0].nyckel : null;
  };

  S.sattJamfor = function (data) {
    S.JAMFOR = S.jamforNyckel(data);
    S.SERIEFARG[S.JAMFOR] = PALETT[1];
  };

  /* "16–19 år" -> "16–19-åringarna" */
  S.aringar = function (serie) {
    return serie.etikett.replace(/\s*år$/, "") + "-åringarna";
  };

  S.cell = function (serie, ar, falt) {
    var r = serie.varden[String(ar)];
    return r ? r[falt] : null;
  };

  /* Ett diagram över åren: D = { typ, ar, serier, opt, hojd, toning }.
     Axel- och rutinställningarna kommer ur K.arsOptions, så att de fyra
     diagrammen ser ut som ett system – och samma system som kostnads- och
     resurssidorna. */
  S.ritaDiagram = function (id, D) {
    var chart = K.rita(id, {
      type: D.typ || "line",
      data: { labels: D.ar.map(String), datasets: D.serier },
      options: D.opt
    }, D.hojd);
    if (D.toning) K.aktiveraToning(chart);
  };

  /* En tabell år för år: rubriker är kolumnernas HTML, rad(ar) ger
     radens celler efter årets rubrikcell. */
  S.tabell = function (id, rubriker, ar, rad) {
    K.el(id).innerHTML =
      "<thead><tr>" + ["År"].concat(rubriker).map(function (r) {
        return "<th scope=\"col\">" + r + "</th>";
      }).join("") + "</tr></thead><tbody>" + ar.map(function (a, i) {
        return "<tr><th scope=\"row\">" + esc(a) + "</th>" + rad(a, i) + "</tr>";
      }).join("") + "</tbody>";
  };

  window.BEFSIDA = S;
})();
