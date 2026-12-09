/* Kostnad per elev i grundskolan — sidans läge och uppslagen. Alla
   kostnader-filer delar läget och hjälparna genom window.KOSTNADSSIDA. */
(function () {
  "use strict";

  var K = window.KIS;
  var FARG = K.FARG;
  var el = K.el;
  var talSv = K.talSv;

  /* Sidans läge, som alla kostnader-filer delar: datafilen när den är
     inläst. */
  var S = window.KOSTNADSSIDA = {
    lage: {
      data: null
    }
  };
  var L = S.lage;

  var DATAFIL = "data-kostnader.json";
  var KUNGSBACKA = "1384";
  var RIKET = "0000";

  /* Fast färg per roll: blå är alltid Kungsbacka, orange alltid riket,
     grå alltid löpande priser. Färgen följer serien, inte ordningen. */
  var FARG_OMRADE = {};
  FARG_OMRADE[KUNGSBACKA] = FARG.bla;
  FARG_OMRADE[RIKET] = FARG.orange;

  /* ---------- Uppslag ---------- */

  function mattet() {
    var vald = el("matt-valjare").value;
    for (var i = 0; i < L.data.kostnadPerElev.length; i++) {
      if (L.data.kostnadPerElev[i].nyckel === vald) return L.data.kostnadPerElev[i];
    }
    return L.data.kostnadPerElev[0];
  }

  function omradesnamn(kod) { return K.namnet(L.data.omraden, kod); }

  function omrade(post, kod) { return post.omraden[kod] || null; }

  function cell(o, ar, falt) {
    if (!o) return null;
    var r = o.varden[String(ar)];
    return r ? r[falt] : null;
  }

  /* Serierna är olika långa – riket börjar senare än kommunen, och
     skolskjutsen senare än båda. Åren kommer därför ur serien själv, och
     ett saknat år blir ett tankstreck (K.visaTal) i stället för ett
     undantag mitt i uppritningen. */
  function aren(o) { return K.arenI(o && o.varden); }

  function kronor(v) { return talSv(v) + " kr"; }

  /* ---------- Gemensamma diagraminställningar ----------
     Axlar, rutor och linjer delas med resurs- och befolkningssidorna;
     de bor i gemensam-*.js, så att de tre sidorna inte kan glida isär. */

  /* Kungsbacka, och riket streckat när det finns, för ett fält i
     värdena. Rikets serie börjar senare; x-axeln är ändå kommunens hela
     span, så att det syns var jämförelsen först går att göra. */
  function kbRiSerier(ar, kb, ri, falt) {
    var serier = [K.linjeSerie(omradesnamn(KUNGSBACKA), FARG_OMRADE[KUNGSBACKA],
      ar.map(function (a) { return cell(kb, a, falt); }))];
    if (ri) {
      serier.push(K.linjeSerie(omradesnamn(RIKET), FARG_OMRADE[RIKET],
        ar.map(function (a) { return cell(ri, a, falt); }), [7, 4]));
    }
    return serier;
  }

  /* Ett procenttal med tecken, eller tankstreck när det saknas. */
  function procentEllerStreck(v) {
    return v === null ? "&ndash;" : K.medTecken(v, 1) + "&nbsp;%";
  }

  S.DATAFIL = DATAFIL;
  S.KUNGSBACKA = KUNGSBACKA;
  S.RIKET = RIKET;
  S.FARG_OMRADE = FARG_OMRADE;
  S.mattet = mattet;
  S.omradesnamn = omradesnamn;
  S.omrade = omrade;
  S.cell = cell;
  S.aren = aren;
  S.kronor = kronor;
  S.kbRiSerier = kbRiSerier;
  S.procentEllerStreck = procentEllerStreck;
})();
