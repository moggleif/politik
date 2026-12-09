/* Elevenkäter i Kungsbackas skolor — diagrammens serier och
   inställningar. Alla enkater-filer delar läget och hjälparna genom
   window.ENKATSIDA. */
(function () {
  "use strict";

  var K = window.KIS;
  var FARG = K.FARG;
  var talSv = K.talSv;
  var S = window.ENKATSIDA;
  var L = S.lage;
  var BROTT_TEXT = S.BROTT_TEXT;

  /* ---------- Diagramhjälpare ---------- */

  function stilar() {
    return {
      skola: { farg: FARG.blaMork, punkt: "circle", streck: [], bredd: 3, radie: 5 },
      kommunSI: { farg: FARG.ink2, punkt: "rect", streck: [7, 4], bredd: 2, radie: 4 },
      riket: { farg: FARG.muted, punkt: "crossRot", streck: [2, 3], bredd: 1.5, radie: 5 },
      kommunGR: { farg: FARG.orange, punkt: "triangle", streck: [], bredd: 2, radie: 5 },
      gr: { farg: FARG.orangeMork, punkt: "star", streck: [2, 3], bredd: 1.5, radie: 5 }
    };
  }

  /* Seriens punkter grupperade per segment, i segmentens ordning.
     Byggskriptet numrerar segmenten (punktens fjärde fält) och börjar
     ett nytt vid byte av skala eller frågor, vid ett dolt värde och när
     mer än två år saknas. */
  function segmenten(serie) {
    var segment = {};
    serie.punkter.forEach(function (p) {
      (segment[p[3]] = segment[p[3]] || []).push(p);
    });
    return Object.keys(segment).map(function (k) { return segment[k]; });
  }

  /* Fältet `falt` (1 = värdet, 2 = antalet svar) för varje år på skalan;
     null de år segmentet saknar. */
  function paSkalan(pt, falt) {
    return L.ar.map(function (a) {
      for (var i = 0; i < pt.length; i++) if (pt[i][0] === a) return pt[i][falt];
      return null;
    });
  }

  function segmentSerie(pt, etikett, stil) {
    return {
      label: etikett,
      data: paSkalan(pt, 1),
      antal: paSkalan(pt, 2),
      borderColor: stil.farg,
      backgroundColor: stil.farg,
      borderDash: stil.streck,
      borderWidth: stil.bredd,
      pointStyle: stil.punkt,
      pointRadius: stil.radie,
      pointHoverRadius: stil.radie + 3,
      pointBorderColor: stil.farg,
      pointBorderWidth: 1,
      spanGaps: true,
      tension: 0
    };
  }

  /* En dataserie per segment. Datamängden har ett värde per år i skalan,
     null utanför segmentet; spanGaps binder ihop punkterna inom det. Ett
     segment där alla värden är dolda ritas inte. Bara seriens första
     segment står i teckenförklaringen. */
  function segmentSerier(serie, etikett, stil) {
    return segmenten(serie).filter(function (pt) {
      return pt.some(function (p) { return p[1] !== null; });
    }).map(function (pt, i) {
      var ds = segmentSerie(pt, etikett, stil);
      ds.forstaISerie = i === 0;
      return ds;
    });
  }

  var enkatEtikett = function (it) {
    var n = it.dataset.antal[it.dataIndex];
    var rad = it.dataset.label + ": " + talSv(it.parsed.y, 1);
    return n ? rad + " (" + n + " svar)" : rad;
  };

  /* Teckenförklaringen har en post per serie, inte per segment, och ett
     klick döljer eller visar alla seriens segment. */
  function forklaring() {
    return {
      display: true,
      position: "bottom",
      labels: {
        usePointStyle: true,
        filter: function (item, data) {
          return data.datasets[item.datasetIndex].forstaISerie;
        }
      },
      onClick: function (e, item, legend) {
        var c = legend.chart;
        var etikett = c.data.datasets[item.datasetIndex].label;
        var synlig = c.isDatasetVisible(item.datasetIndex);
        c.data.datasets.forEach(function (ds, i) {
          if (ds.label === etikett) c.setDatasetVisibility(i, !synlig);
        });
        c.update();
      }
    };
  }

  function diagramOptions(ytitel) {
    var opt = K.arsOptions({ ytitel: ytitel, etikett: enkatEtikett });
    opt.scales.y.min = 0;
    opt.scales.y.max = 10;
    opt.plugins.legend = forklaring();
    return opt;
  }

  function brottText(lista) {
    var delar = [];
    lista.forEach(function (s) {
      (s.brott || []).forEach(function (b) {
        delar.push(s.etikett + " " + b[0] + " (" + BROTT_TEXT[b[1]] + ")");
      });
    });
    return delar.length ? "Linjen bryts: " + delar.join("; ") + "." : "";
  }

  S.stilar = stilar;
  S.segmenten = segmenten;
  S.segmentSerier = segmentSerier;
  S.diagramOptions = diagramOptions;
  S.brottText = brottText;
})();
