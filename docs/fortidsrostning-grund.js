/* Förtidsröstningen — färgerna, dagaxeln och diagrammens stomme. Alla
   fortidsrostning-filer delar läget och hjälparna genom
   window.FORTIDSSIDA. */
(function () {
  "use strict";

  var K = window.KIS;
  var FARG = K.FARG;
  var talSv = K.talSv;
  var F = window.FORTIDSLAGE;
  var datumSv = F.datumSv;
  var kvarText = F.kvarText;
  var dagVid = F.dagVid;

  var S = window.FORTIDSSIDA = {};

  var MAPP = "data-fortidsroster/";
  var INDEXFIL = MAPP + "index.json";

  /* Det aktuella valet i webbplatsens mörkblå, det förra i neutral grå
     som referens. Pågående dag: ljusblå med mörkblå kant. Äldre val
     ritas bara i huvudgrafen: tunna, ljusare grå linjer som skiljs åt
     med streckning, inte med färg. */
  var FARG_NU = FARG.blaMork;
  var FARG_DA = FARG.referens;
  var FARG_PAGAR = FARG.blaLjus;
  var FARG_ALDRE = FARG.bakom;
  var STRECK_ALDRE = [[2, 3], [9, 3, 2, 3], [1, 3]];

  /* Framskrivningen i orange, aldrig i sidans blå: på hela webbplatsen
     betyder blått uppmätt utfall och orange något som är räknat fram.
     Prickad linje, inte heldragen, av samma skäl. */
  var FARG_PROGNOS = FARG.orangeMork;
  var FARG_PROGNOS_BAND = FARG.orangeBand;
  var STRECK_PROGNOS = [2, 4];

  /* X-axelns kategorier: dagar kvar, från första dagen till valdagen.
     Etiketten är två rader – dagar kvar och veckodag. */
  function skala(nu, da) {
    var n = Math.max(nu.antalDagar, da ? da.antalDagar : 0);
    var ut = [];
    for (var k = n - 1; k >= 0; k--) ut.push(k);
    return ut;
  }

  function etiketter(kvar, L, da) {
    return kvar.map(function (k) {
      var d = dagVid(L.dagar, k) || (da && dagVid(da.dagar, k));
      return [String(k), d ? d.veckodag : ""];
    });
  }

  function tooltipTitel(kvar, L, nu, da) {
    var delar = [kvarText(kvar).replace(/^./, function (c) { return c.toUpperCase(); })];
    var dn = dagVid(L.dagar, kvar), dd = da && dagVid(da.dagar, kvar);
    if (dn) delar.push(datumSv(dn.datum, dn.veckodag) + " " + nu.ar + (dn.pagar ? " (pågår)" : ""));
    if (dd) delar.push(datumSv(dd.datum, dd.veckodag) + " " + da.ar);
    return delar;
  }

  /* Sidans egen axel är dagarna kvar till valdagen, inte årtal: den
     räknar nedåt mot noll och delas av alla valår i samma bild. Stommen,
     rutnätet och färgerna kommer ur gemensam-*.js. `V` är vyn – läget
     och valen – och `diagram` axelns rubrik, pekrutans text och
     axelns talformat. */
  function basOptions(V, diagram) {
    var L = V.L, nu = V.nu, da = V.da;
    var opt = K.diagramStomme({
      legend: {
        display: true,
        labels: {
          usePointStyle: true, boxWidth: 10,
          /* Bandets båda kanter är en och samma sak – omfånget – och
             står i tooltipen, inte som två poster i förklaringen. */
          filter: function (post, d) { return !d.datasets[post.datasetIndex].$utanLegend; }
        }
      },
      tooltip: {
        title: function (it) { return tooltipTitel(it[0].chart.$kvar[it[0].dataIndex], L, nu, da); },
        label: diagram.etikett
      }
    });
    opt.scales = {
      x: K.kategoriAxel({
        titel: "Dagar kvar till valdagen",
        ticks: { maxRotation: 0, autoSkipPadding: 8 }
      }),
      y: K.mattAxel({
        titel: diagram.ytitel,
        franNoll: true,
        ticks: { callback: diagram.ytick || function (v) { return talSv(v); } }
      })
    };
    return opt;
  }

  S.MAPP = MAPP;
  S.INDEXFIL = INDEXFIL;
  S.FARG_NU = FARG_NU;
  S.FARG_DA = FARG_DA;
  S.FARG_PAGAR = FARG_PAGAR;
  S.FARG_ALDRE = FARG_ALDRE;
  S.STRECK_ALDRE = STRECK_ALDRE;
  S.FARG_PROGNOS = FARG_PROGNOS;
  S.FARG_PROGNOS_BAND = FARG_PROGNOS_BAND;
  S.STRECK_PROGNOS = STRECK_PROGNOS;
  S.skala = skala;
  S.etiketter = etiketter;
  S.basOptions = basOptions;
})();
