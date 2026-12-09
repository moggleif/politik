/* Kungsbacka i siffror — delade byggstenar för diagrammen (Chart.js-
   standarderna, diagramregistret, regimmarkeringen, utfallslinjen och
   tonade linjer). Läses in efter chart.umd.js, gemensam-farger.js och
   gemensam-tal.js och sätter Chart.js-standarderna direkt. Alla
   gemensam-*.js lägger till på samma window.KIS. */
(function () {
  "use strict";

  var K = window.KIS = window.KIS || {};
  var FARG = K.FARG;
  var tema = K.tema;
  var el = K.el;

  function installChartDefaults() {
    /* Respektera systeminställningen om minskad rörelse – Chart.js
       animerar annars varje omritning. */
    if (window.matchMedia &&
        window.matchMedia("(prefers-reduced-motion: reduce)").matches) {
      Chart.defaults.animation = false;
    }
    /* Talen på axlarna formateras av Chart.js själv. Utan den här raden
       blir de amerikanska ("15,000") mitt i en svensk sida; med den
       skriver de sig som sidans övriga tal ("15 000"). */
    Chart.defaults.locale = "sv-SE";
    Chart.defaults.font.family = 'system-ui, -apple-system, "Segoe UI", sans-serif';
    Chart.defaults.font.size = 15;
    Chart.defaults.color = FARG.ink2;
    Chart.defaults.borderColor = FARG.grid;
    Chart.defaults.plugins.tooltip.backgroundColor = FARG.ink;
    Chart.defaults.plugins.tooltip.titleColor = tema("#fff", FARG.surface);
    Chart.defaults.plugins.tooltip.bodyColor = tema("#fff", FARG.surface);
    Chart.defaults.plugins.tooltip.titleFont = { size: 15, weight: "600" };
    Chart.defaults.plugins.tooltip.bodyFont = { size: 15 };
    Chart.defaults.plugins.tooltip.padding = 10;
    Chart.defaults.plugins.tooltip.displayColors = false;
  }

  /* ---------- Diagramregister ----------
     Rita (eller rita om) ett diagram på en canvas. En tidigare instans
     för samma id förstörs först, så att sidorna kan rita om vid omval
     utan att läcka. Ges `hojd` sätts omslagets höjd i pixlar. */
  var diagramRegister = {};

  function rita(id, konf, hojd) {
    var ctx = el(id);
    if (diagramRegister[id]) diagramRegister[id].destroy();
    if (hojd !== undefined) ctx.parentElement.style.height = hojd + "px";
    diagramRegister[id] = new Chart(ctx, konf);
    return diagramRegister[id];
  }

  function diagramFor(id) { return diagramRegister[id]; }

  /* ---------- Regimmarkering ----------
     En lodrät streckad linje vid det år då det som mäts ändrades av en
     reform – inte där sidans eget mått byter definition. Skillnaden är
     avsiktlig: byter måttet definition delas serien i två (så gör
     meritvärdet vid 16 respektive 17 ämnen), medan en reform i det som
     mäts bara markeras. Sidan kan inte skilja reformens effekt från det
     den mäter, och ska därför inte låtsas räkna bort den.

     Chart.js-plugin utan externt beroende: ritas under datat, så att
     linjer och staplar ligger ovanpå. */
  function regimmarkering(markeringar) {
    return {
      id: "regimmarkering",
      beforeDatasetsDraw: function (chart) {
        var x = chart.scales.x, yAxel = chart.scales.y;
        if (!x || !yAxel) return;
        var ritYta = chart.chartArea;
        var rit = chart.ctx;
        /* Positionerna sparas så att de går att kontrollera i test –
           en canvas-ritning går annars inte att komma åt utifrån. */
        chart.$regimmarkeringar = [];
        markeringar.forEach(function (m) {
          var i = x.getLabels().indexOf(String(m.vid));
          if (i < 0) return;
          /* getPixelForValue, inte getPixelForTick: tickarna gallras av
             autoskip vid smal skärm medan etiketterna står kvar, så ett
             etikettindex som skickas till getPixelForTick pekar då på fel
             tick – eller utanför listan, vilket ger pixel 0 och en
             markering klistrad mot vänsterkanten.

             Pixeln läggs mitt emellan året före och året själv:
             markeringen gäller övergången, inte punkten. */
          var px = i > 0
            ? (x.getPixelForValue(i - 1) + x.getPixelForValue(i)) / 2
            : x.getPixelForValue(i);
          /* Hellre ingen markering än en på fel plats */
          if (!isFinite(px)) return;
          chart.$regimmarkeringar.push({ vid: m.vid, px: px });
          rit.save();
          rit.beginPath();
          rit.setLineDash([4, 4]);
          rit.lineWidth = 1;
          rit.strokeStyle = FARG.muted;
          rit.moveTo(px, ritYta.top);
          rit.lineTo(px, ritYta.bottom);
          rit.stroke();
          if (m.text) {
            rit.setLineDash([]);
            rit.font = "12px system-ui, sans-serif";
            rit.fillStyle = FARG.muted;
            rit.textBaseline = "top";
            var bredd = rit.measureText(m.text).width;
            /* Håll etiketten innanför ritytan även vid smal skärm */
            var vanster = Math.min(px + 4, ritYta.right - bredd - 2);
            rit.fillText(m.text, Math.max(ritYta.left + 2, vanster), ritYta.top + 2);
          }
          rit.restore();
        });
      }
    };
  }

  function taBortDiagram(id) {
    if (diagramRegister[id]) {
      diagramRegister[id].destroy();
      delete diagramRegister[id];
    }
  }

  /* ---------- Utfallslinjen ----------
     Den svarta linjen med SCB:s faktiska folkmängd, återanvänd i flera
     diagram på befolknings- och kohortsidorna. */

  function utfallDataset(data, ar) {
    return {
      label: "Faktiskt utfall (SCB)",
      data: ar.map(function (a) {
        return data.utfall[String(a)] === undefined ? null : data.utfall[String(a)];
      }),
      borderColor: FARG.ink,
      backgroundColor: FARG.ink,
      borderWidth: 3,
      pointRadius: 3,
      pointHoverRadius: 6,
      pointBorderColor: FARG.surface,
      pointBorderWidth: 2,
      spanGaps: false,
      tension: 0.1
    };
  }

  /* ---------- Tonade linjer ----------
     När många linjer visas samtidigt tonas de övriga ned så fort
     användaren pekar på en linje eller på ett namn i teckenförklaringen.
     Den valda linjen ritas något bredare. Fungerar även med tangentbord
     och pekskärm via tooltipens "nearest"-läge. */

  function blek(farg) {
    if (typeof farg !== "string" || farg.charAt(0) !== "#") return farg;
    var r = parseInt(farg.slice(1, 3), 16),
        g = parseInt(farg.slice(3, 5), 16),
        b = parseInt(farg.slice(5, 7), 16);
    return "rgba(" + r + "," + g + "," + b + ",0.14)";
  }

  function aktiveraToning(chart, medLegend) {
    var orig = null;
    var fokus = null;

    function sparaOriginal() {
      orig = chart.data.datasets.map(function (ds) {
        return { border: ds.borderColor, bg: ds.backgroundColor,
                 bredd: ds.borderWidth };
      });
    }

    function tona(nyFokus) {
      if (nyFokus === fokus) return;
      if (orig === null) sparaOriginal();
      fokus = nyFokus;
      chart.data.datasets.forEach(function (ds, i) {
        if (fokus === null || i === fokus) {
          ds.borderColor = orig[i].border;
          ds.backgroundColor = orig[i].bg;
          ds.borderWidth = (fokus === i) ? orig[i].bredd + 1 : orig[i].bredd;
        } else {
          ds.borderColor = blek(orig[i].border);
          ds.backgroundColor = blek(orig[i].bg);
          ds.borderWidth = orig[i].bredd;
        }
      });
      chart.update("none");
    }

    chart.options.onHover = function (e) {
      var traffar = chart.getElementsAtEventForMode(e, "nearest", { intersect: false }, true);
      if (!traffar.length) { tona(null); return; }
      var t = traffar[0];
      /* "nearest" träffar alltid något — kräv att pekaren faktiskt är
         nära punkten, annars tonas inget. */
      var dx = (e.x || 0) - t.element.x, dy = (e.y || 0) - t.element.y;
      tona(Math.sqrt(dx * dx + dy * dy) < 40 ? t.datasetIndex : null);
    };
    chart.canvas.addEventListener("mouseleave", function () { tona(null); });

    if (medLegend !== false) {
      chart.options.plugins.legend.onHover = function (e, post) {
        if (post.datasetIndex !== undefined) tona(post.datasetIndex);
      };
      chart.options.plugins.legend.onLeave = function () { tona(null); };
    }
    /* Chart.js läser om plugin-inställningarna först vid en uppdatering */
    chart.update("none");
  }

  installChartDefaults();

  K.rita = rita;
  K.diagramFor = diagramFor;
  K.taBortDiagram = taBortDiagram;
  K.regimmarkering = regimmarkering;
  K.utfallDataset = utfallDataset;
  K.aktiveraToning = aktiveraToning;
})();
