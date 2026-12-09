/* Valresultat per valdistrikt — området – kommunen, ett distrikt eller en
   grupp – och dess serier. Alla valresultat-filer delar läget och
   hjälparna genom window.VALSIDA (#123). */
(function () {
  "use strict";

  var K = window.KIS;
  var FARG = K.FARG;
  var V = window.VALUPPSLAG;
  var S = window.VALSIDA;
  var L = S.lage;
  var STRECK_BROTT = S.STRECK_BROTT;
  var arStr = S.arStr;
  var valdaSlugar = S.valdaSlugar;
  var valtMatt = S.valtMatt;

  /* ---------- Området: kommunen, ett distrikt eller en grupp ----------
     Se valresultat-uppslag.js för vad ett område är och hur härkomsten
     räknas in. `kalla` är den inlästa datafilen att läsa ur; utelämnad
     betyder det val sidan visar. Diagrammet över de tre valen skickar med
     de andra två filerna, och kan då bygga sina serier med samma kod. */

  function kommunSerie(kalla) { return V.kommunSerie(kalla || L.data); }

  function gruppSerie(slugar, kalla) { return V.gruppSerie(kalla || L.data, slugar); }

  /* Området som allt på sidan handlar om just nu. */
  function omradet(kalla) {
    var s = valdaSlugar();
    return s.length ? gruppSerie(s, kalla) : kommunSerie(kalla);
  }

  /* Ett parti som inte stod på valsedeln ett år får null, aldrig en
     nolla. Kungsbackaborna ställde upp i regionvalet till och med 2022
     men inte 2026. */
  function partietFanns(parti, a, kalla) {
    return V.partietFanns(kalla || L.data, parti, a);
  }

  function varde(serie, parti, a) {
    return V.varde(L.data, serie, parti, a, valtMatt());
  }

  /* Diagrammet över de tre valen visar alltid andel, aldrig antal: valen
     har inte samma väljarkår, och antalet röster i tre val säger mest om
     hur många som fick rösta i vilket. Se avsnittet i sidans HTML. */
  function andelen(serie, parti, a, kalla) {
    return V.varde(kalla || L.data, serie, parti, a, "andel");
  }

  function serieData(serie, parti, kalla) {
    return arStr().map(function (a) {
      return kalla ? andelen(serie, parti, a, kalla) : varde(serie, parti, a);
    });
  }

  /* Streckad linje betyder en enda sak på den här sidan: talen i var
     sin ände av sträckan är inte samma distrikt mätt två gånger.
     Antingen ritades gränserna om mellan valen, eller så fanns
     distriktet inte och talet är områdets härkomst. Chart.js frågar per
     segment; p0DataIndex är årsindexet till vänster om segmentet. */
  function brottSegment(serie, indikatorer) {
    return {
      borderDash: function (ctx) {
        var i = ctx.p0DataIndex;
        if (indikatorer[i] || indikatorer[i + 1]) return STRECK_BROTT;
        var overgang = L.data.overgangar[i];
        return overgang && !serie.jamforbart(overgang) ? STRECK_BROTT : undefined;
      }
    };
  }

  function indikatorAr(serie) {
    return arStr().map(function (a) {
      return !!(serie.indikator && serie.indikator(a) && serie.komplett(a));
    });
  }

  function linje(serie, parti, stil, tjock, kalla) {
    var indikatorer = indikatorAr(serie);
    var nagon = indikatorer.some(function (v) { return v; });
    return {
      label: serie.namn,
      data: serieData(serie, parti, kalla),
      borderColor: stil.farg,
      backgroundColor: stil.farg,
      /* Indikatorpunkten ritas ihålig: samma form och samma färg, men
         med sidans bakgrund i mitten, så att den syns som ett annat
         slags tal utan att bli en egen serie i teckenförklaringen. */
      pointBackgroundColor: nagon ? indikatorer.map(function (ind) {
        return ind ? FARG.surface : stil.farg;
      }) : stil.farg,
      pointBorderColor: stil.farg,
      pointBorderWidth: nagon ? indikatorer.map(function (ind) {
        return ind ? 2 : 1;
      }) : 1,
      pointStyle: stil.punkt || "circle",
      /* Teckenförklaringen ska visa seriens färg och inget annat: den
         ihåliga indikatorpunkten hör hemma i diagrammet, och den bleka
         linjen i partidiagrammen är en framhävning av det valda partiet,
         inte seriens identitet. */
      legendFarg: stil.farg,
      borderWidth: tjock || 2,
      pointRadius: 3,
      pointHoverRadius: 5,
      borderDash: stil.streck && stil.streck.length ? stil.streck : undefined,
      segment: brottSegment(serie, indikatorer),
      spanGaps: false,
      tension: 0,
      /* Läses av tooltipen; Chart.js rör inte egna fält. */
      indikatorer: indikatorer,
      indikatorText: arStr().map(function (a, i) {
        return indikatorer[i] && serie.indikatorText
          ? serie.indikatorText(a) : null;
      })
    };
  }

  S.kommunSerie = kommunSerie;
  S.gruppSerie = gruppSerie;
  S.omradet = omradet;
  S.partietFanns = partietFanns;
  S.varde = varde;
  S.andelen = andelen;
  S.linje = linje;
})();
