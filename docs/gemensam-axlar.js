/* Kungsbacka i siffror — delade byggstenar för diagrammens stomme,
   axlar, linjer och liggande staplar. Läses in efter gemensam-farger.js
   och gemensam-tal.js; ger bara inställningsobjekt och ritar inget
   själv. Alla gemensam-*.js lägger till på samma window.KIS. */
(function () {
  "use strict";

  var K = window.KIS = window.KIS || {};
  var FARG = K.FARG;
  var TYPNAMN = K.TYPNAMN;
  var talSv = K.talSv;

  /* ---------- Tidsserier: axlar och linjer ----------
     Sidorna som ritar ett mått år för år (kostnaderna, resurserna,
     befolkningen) ska se ut som ett och samma system: samma axlar, samma
     linjetjocklek, samma rutor. Inställningarna bodde tidigare kopierade
     i varje sidskript och hann glida isär; nu finns de här.

     x är kategorisk (ett år per etikett, aldrig en tidsaxel), y bär
     måttets namn. Talformatet kommer ur Chart.js svenska locale, som
     sätts i installChartDefaults – inga egna tickcallbacks behövs.

       K.arsOptions({ ytitel: "Kronor per elev",
                      etikett: function (it) { … },  // tooltipens rad
                      legend: false })               // förval: true */

  /* Stommen som varje diagram delar, oavsett vad det ritar: proportioner,
     hur pekningen träffar, och var legenden och tooltipen sitter. Sidor med
     en egen axel bygger vidare på den här i stället för att skriva av
     arsOptions – det var avskrifterna som gled isär och gav amerikanska tal
     på två sidor tills locale sattes på ett ställe.

     Det som *inte* ligger här är axlarna. En liggande stapelaxel, en
     dagsaxel och en årsaxel är genuint olika, och att pressa in dem i en
     funktion med lägesflaggor vore sämre än tre ärliga varianter.

     `tooltip` är hela callbacks-objektet och `legend` hela legendobjektet:
     de skiljer sig för mycket mellan sidorna för att beskrivas med flaggor,
     och stommen äger deras plats i strukturen, inte deras innehåll. */
  function diagramStomme(inst) {
    inst = inst || {};
    return {
      maintainAspectRatio: false,
      responsive: true,
      interaction: { mode: inst.pekar || "index", intersect: false },
      plugins: {
        legend: inst.legend || { display: true },
        tooltip: { callbacks: inst.tooltip || {} }
      }
    };
  }

  /* Axeln som bär kategorin – åren, ämnena, dagarna kvar till valet. Utan
     rutnät, med en tunn baslinje. `ticks` skickas in eftersom tätheten hör
     till diagrammet: årtal tål att gallras, ämnesnamn gör det inte. */
  function kategoriAxel(inst) {
    inst = inst || {};
    var axel = {
      grid: { display: false },
      border: { color: FARG.baseline },
      ticks: inst.ticks || {}
    };
    if (inst.titel) axel.title = { display: true, text: inst.titel, color: FARG.muted };
    return axel;
  }

  /* Axeln som bär siffran. Rutnät men ingen ram, och rubriken i den dämpade
     tonen. `ticks` utelämnas när sidan inte har någon åsikt om talformatet;
     skickas ett tomt objekt in finns det kvar att fylla i efteråt. */
  function mattAxel(inst) {
    inst = inst || {};
    var axel = {
      title: { display: true, text: inst.titel, color: FARG.muted },
      grid: { color: FARG.grid },
      border: { display: false }
    };
    if (inst.franNoll) axel.beginAtZero = true;
    if (inst.ticks) axel.ticks = inst.ticks;
    return axel;
  }

  function arsOptions(inst) {
    inst = inst || {};
    var opt = diagramStomme({
      legend: { display: inst.legend !== false },
      tooltip: {
        title: function (it) { return "År " + it[0].label; },
        label: inst.etikett
      }
    });
    opt.scales = {
      x: kategoriAxel({ ticks: { maxRotation: 0, autoSkipPadding: 12 } }),
      /* Tomt tickobjekt men alltid på plats: sidorna sätter en egen
         callback där när talet ska bära en enhet ("2,7 %", "135 993 kr").
         Utan objektet skulle den raden falla. */
      y: mattAxel({ titel: inst.ytitel, ticks: {} })
    };
    return opt;
  }

  /* En linje i ett sådant diagram. Punkterna syns först vid pekning:
     serierna är långa (tjugofem år), och en prick per år gör bilden
     grötig. spanGaps: false – ett år utan mätning ska synas som en lucka. */

  function linjeSerie(etikett, farg, varden, streck) {
    return {
      label: etikett,
      data: varden,
      borderColor: farg,
      backgroundColor: farg,
      borderWidth: 2,
      borderDash: streck || [],
      pointRadius: 0,
      pointHoverRadius: 5,
      pointBorderColor: FARG.surface,
      pointBorderWidth: 2,
      spanGaps: false,
      tension: 0.1
    };
  }

  /* ---------- Liggande staplar, en per utbildning ----------
     Meritvärdes- och slutbetygssidan ritar samma bild två gånger var:
     rangordningen ett år och förändringen över mätperioden (#66). Bilden
     är densamma – det som skiljer är talen, färgerna, axelns rubrik och
     tickformat och vad tooltipen berättar.

     Axlarna är en egen parning och inte kategoriAxel och mattAxel: när
     staplarna ligger ner är det x som bär siffran, och den får baslinjen
     som staplarna växer ut från. Stommen används inte heller: dess
     pekning (`index`, utan träff) gäller tidsserierna, medan en stapel
     här ska träffas för att visa sin tooltip. */
  function stapelAxel(inst) {
    var x = {
      title: { display: true, text: inst.titel, color: FARG.muted },
      grid: { color: FARG.grid },
      border: { color: FARG.baseline },
      ticks: { callback: inst.tick }
    };
    if (inst.franNoll) x.beginAtZero = true;
    if (inst.max !== undefined) x.max = inst.max;
    return x;
  }

  function liggandeStaplar(inst) {
    return {
      type: "bar",
      data: {
        labels: inst.etiketter,
        datasets: [{
          data: inst.varden,
          backgroundColor: inst.farger,
          borderRadius: 4,
          borderSkipped: "start",
          maxBarThickness: 22
        }]
      },
      options: {
        indexAxis: "y",
        maintainAspectRatio: false,
        responsive: true,
        plugins: {
          legend: { display: false },
          tooltip: { callbacks: { label: inst.etikett } }
        },
        scales: {
          x: stapelAxel(inst),
          y: { grid: { display: false }, border: { color: FARG.baseline } }
        }
      }
    };
  }

  /* Höjden växer med antalet staplar. `marginal` är platsen för axeln
     och dess rubrik; rangordningen och förändringen har olika, och de
     skickas därför in i stället för att jämnas ut. */
  function stapelhojd(antal, marginal) {
    return Math.max(260, antal * 30 + marginal);
  }

  /* Linjerna i diagrammet över programgrupperna: en per grupp, den
     första mörk. `falt` är måttet i årsvärdet – meritvärdessidan läser
     "medel", slutbetygssidan "betygspoang". Antalet bakom varje punkt
     följer med för tooltipen. */
  function typserier(grupper, ar, falt) {
    return grupper.map(function (r, i) {
      function ur(nyckel) {
        return ar.map(function (a) {
          var v = r.varden[String(a)];
          return v ? v[nyckel] : null;
        });
      }
      var farg = i === 0 ? FARG.blaMork : FARG.bla;
      return {
        label: TYPNAMN[r.typ] || r.typ,
        data: ur(falt),
        antal: ur("antal"),
        borderColor: farg,
        backgroundColor: farg,
        borderWidth: 3,
        pointRadius: 4,
        pointHoverRadius: 7,
        spanGaps: false,
        tension: 0.1
      };
    });
  }

  /* Diagrammet över programgrupperna, utan sina tooltiptexter: de säger
     vad som räknats ("utbildningar", "avgångselever") och skickas in som
     `tooltip`, callbacks-objektet med title och label. y-axeln har till
     skillnad från mattAxel en baslinje och lämnar luft över och under
     linjerna, eftersom skalan inte börjar vid noll. */
  function typOptions(ytitel, tooltip) {
    var opt = diagramStomme({
      legend: { display: true, position: "bottom", labels: { boxWidth: 40 } },
      tooltip: tooltip
    });
    opt.scales = {
      x: kategoriAxel({ ticks: { maxRotation: 0, autoSkipPadding: 8 } }),
      y: {
        title: { display: true, text: ytitel, color: FARG.muted },
        grid: { color: FARG.grid },
        border: { color: FARG.baseline },
        beginAtZero: false,
        grace: "10%",
        ticks: { callback: function (v) { return talSv(v); } }
      }
    };
    return opt;
  }

  K.diagramStomme = diagramStomme;
  K.kategoriAxel = kategoriAxel;
  K.mattAxel = mattAxel;
  K.arsOptions = arsOptions;
  K.linjeSerie = linjeSerie;
  K.liggandeStaplar = liggandeStaplar;
  K.stapelhojd = stapelhojd;
  K.typserier = typserier;
  K.typOptions = typOptions;
})();
