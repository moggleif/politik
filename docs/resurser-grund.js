/* Grundskolans resurser — sidans läge, uppslagen och de delade
   diagraminställningarna. Alla resurser-filer delar läget och hjälparna
   genom window.RESURSSIDA. */
(function () {
  "use strict";

  var K = window.KIS;
  var FARG = K.FARG;
  var el = K.el;
  var esc = K.esc;

  /* Sidans läge, som alla resurser-filer delar: datafilen när den är
     inläst. */
  var S = window.RESURSSIDA = {
    lage: {
      data: null
    }
  };
  var L = S.lage;

  var DATAFIL = "data-resurser.json";
  var KUNGSBACKA = "1384";
  var RIKET = "0000";

  /* Fast färg per roll: blå är Kungsbacka, orange riket — samma
     färgspråk som kostnadssidan, så att en läsare som rör sig mellan dem
     inte behöver lära om. */
  var FARG_OMRADE = {};
  FARG_OMRADE[KUNGSBACKA] = FARG.bla;
  FARG_OMRADE[RIKET] = FARG.orange;

  /* ---------- Uppslag ---------- */

  function serien(nyckel) {
    for (var i = 0; i < L.data.serier.length; i++) {
      if (L.data.serier[i].nyckel === nyckel) return L.data.serier[i];
    }
    return null;
  }

  function omrade(nyckel, kod) {
    var s = serien(nyckel);
    return s && s.omraden[kod] ? s.omraden[kod] : null;
  }

  function omradesnamn(kod) { return K.namnet(L.data.omraden, kod); }

  function aren(o) { return K.arenI(o && o.varden); }

  function cell(o, ar) {
    if (!o) return null;
    var v = o.varden[String(ar)];
    return v === undefined ? null : v;
  }

  function medTecken(v, dec) {
    if (v === null || v === undefined) return "&ndash;";
    return K.medTecken(v, dec);
  }

  /* Reformåren som markeringar i de diagram som avvikelsen ritas i. */
  function reformer() {
    return (L.data.reformer || []).map(function (r) {
      return { vid: r.ar, text: r.text };
    });
  }

  /* ---------- Gemensamma diagraminställningar ----------
     Axlar, rutor och linjer delas med kostnads- och befolkningssidorna;
     de bor i gemensam-*.js, så att de tre sidorna inte kan glida isär. */

  /* Staplar kring en nollinje. Medvetet **en** färg: en tvåpolig
     färgskala skulle säga att den ena sidan av noll är bättre än den
     andra, och det är ett omdöme sidan inte fäller. Nollinjen markeras i
     stället tydligt. */
  function stapelSerie(etikett, varden) {
    return {
      label: etikett,
      data: varden,
      backgroundColor: FARG.bla,
      borderWidth: 0,
      borderRadius: 4,
      borderSkipped: false
    };
  }

  function nollinje(opt) {
    opt.scales.y.grid.color = function (c) {
      return c.tick.value === 0 ? FARG.baseline : FARG.grid;
    };
    opt.scales.y.grid.lineWidth = function (c) {
      return c.tick.value === 0 ? 2 : 1;
    };
    opt.plugins.legend.display = false;
    return opt;
  }

  /* Ett linjediagram över år med tonade linjer. D har åren (ar),
     serierna, inställningarna (opt) och höjden i bildpunkter. */
  function ritaArslinjer(id, D) {
    var chart = K.rita(id, {
      type: "line",
      data: { labels: D.ar.map(String), datasets: D.serier },
      options: D.opt
    }, D.hojd);
    K.aktiveraToning(chart, true);
  }

  /* En tabell med ett år per rad: kolumnrubrikerna efter "År" och en
     funktion som ger radens celler för ett år. */
  function arstabell(id, rubriker, ar, celler) {
    el(id).innerHTML = "<thead><tr><th scope=\"col\">År</th>" +
      rubriker.map(function (r) { return "<th scope=\"col\">" + r + "</th>"; }).join("") +
      "</tr></thead><tbody>" + ar.map(function (a) {
        return "<tr><th scope=\"row\">" + esc(a) + "</th>" +
          celler(a).map(function (c) { return "<td>" + c + "</td>"; }).join("") +
          "</tr>";
      }).join("") + "</tbody>";
  }

  S.DATAFIL = DATAFIL;
  S.KUNGSBACKA = KUNGSBACKA;
  S.RIKET = RIKET;
  S.FARG_OMRADE = FARG_OMRADE;
  S.omrade = omrade;
  S.omradesnamn = omradesnamn;
  S.aren = aren;
  S.cell = cell;
  S.medTecken = medTecken;
  S.reformer = reformer;
  S.stapelSerie = stapelSerie;
  S.nollinje = nollinje;
  S.arstabell = arstabell;
  S.ritaArslinjer = ritaArslinjer;
})();
