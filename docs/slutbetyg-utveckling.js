/* Slutbetyg från Kungsbackas gymnasieskolor — avsnitt 1, utvecklingen
   program för program. Alla slutbetyg-filer delar läget och hjälparna
   genom window.SLUTBETYGSIDA. */
(function () {
  "use strict";

  var K = window.KIS;
  var FARG = K.FARG;
  var serieStil = K.serieStil;
  var el = K.el;
  var talSv = K.talSv;
  var rita = K.rita;
  var S = window.SLUTBETYGSIDA;
  var ritaSlutsatsUtveckling = S.ritaSlutsatsUtveckling;
  var ritaTabellUtveckling = S.ritaTabellUtveckling;
  var MATT = S.MATT;
  var mattMed = S.mattMed;
  var visaTal = S.visaTal;
  var arsskala = S.arsskala;
  var saknadeArText = S.saknadeArText;
  var synligaProgram = S.synligaProgram;
  var gruppText = S.gruppText;
  var varde = S.varde;
  var antalElever = S.antalElever;
  var skolaAr = S.skolaAr;
  var harFlyttat = S.harFlyttat;

  /* ---------- Avsnitt 1: utvecklingen program för program ---------- */

  /* Syskonsidan merit.js har funktioner med samma namn, och det de delar
     ligger i gemensam-*.js (#66). Utvecklingen program för program, dess
     slutsatstext och dess tabell lämnades medvetet kvar: de ritar olika
     mått på olika skalor, här med sekretessprickning och skolbyten, och
     likheten är formen, inte innehållet. Slå inte ihop dem för likhetens
     skull. */

  /* Finns något att visa för något av måtten? */
  function harNagotMatt(lista, ar) {
    return lista.some(function (u) {
      return MATT.some(function (m) {
        return ar.some(function (a) { return varde(u, a, m) !== null; });
      });
    });
  }

  function sistaKanda(s) {
    for (var i = s.varden.length - 1; i >= 0; i--) {
      if (s.varden[i] !== null) return s.varden[i];
    }
    return -1;
  }

  /* En serie per utbildning med något värde för måttet, sorterade efter
     senaste kända värde, så att teckenförklaringen står i samma ordning
     som linjerna ligger i diagrammets högerkant. */
  function utvecklingsSerier(lista, ar, matt) {
    var serier = lista.map(function (u) {
      return {
        u: u,
        etikett: u.namn,
        varden: ar.map(function (a) { return varde(u, a, matt); }),
        antal: ar.map(function (a) { return antalElever(u, a); }),
        skolor: ar.map(function (a) { return skolaAr(u, a); })
      };
    }).filter(function (s) {
      return s.varden.some(function (v) { return v !== null; });
    });
    serier.sort(function (a, b) { return sistaKanda(b) - sistaKanda(a); });
    return serier;
  }

  function utvecklingsLinje(s, i) {
    var stil = serieStil(i);
    return {
      label: s.etikett,
      data: s.varden,
      antal: s.antal,
      skolor: s.skolor,
      visaSkola: harFlyttat(s.u),
      borderColor: stil.farg,
      backgroundColor: stil.farg,
      borderDash: stil.streck,
      pointStyle: stil.punkt,
      borderWidth: 2.5,
      pointRadius: 3.5,
      pointHoverRadius: 7,
      spanGaps: false,
      tension: 0.1
    };
  }

  function utvecklingsTooltip(matt) {
    return {
      callbacks: {
        title: function (it) { return "Avgångna " + it[0].label; },
        label: function (it) {
          var d = it.dataset;
          var n = d.antal ? d.antal[it.dataIndex] : null;
          return d.label + ": " + visaTal(it.parsed.y, matt) +
            (n ? " (" + n + " avgångselever)" : "");
        },
        afterLabel: function (it) {
          var d = it.dataset;
          var s = d.skolor ? d.skolor[it.dataIndex] : null;
          return (d.visaSkola && s) ? s : "";
        }
      }
    };
  }

  function utvecklingsAxlar(matt) {
    return {
      x: {
        grid: { display: false },
        border: { color: FARG.baseline },
        ticks: { maxRotation: 0, autoSkipPadding: 8 }
      },
      y: {
        title: { display: true, text: matt.axel, color: FARG.muted },
        grid: { color: FARG.grid },
        border: { color: FARG.baseline },
        beginAtZero: false,
        grace: "8%",
        ticks: { callback: function (v) { return talSv(v); } }
      }
    };
  }

  function ritaUtvecklingsdiagram(serier, ar, matt) {
    rita("diagram-utveckling", {
      type: "line",
      plugins: [K.regimmarkering([
        { vid: 2025, text: "Gy21: första kullen ut" }
      ])],
      data: { labels: ar.map(String), datasets: serier.map(utvecklingsLinje) },
      options: {
        maintainAspectRatio: false,
        responsive: true,
        interaction: { mode: "nearest", intersect: false },
        plugins: {
          legend: { display: true, position: "bottom", labels: { boxWidth: 40 } },
          tooltip: utvecklingsTooltip(matt)
        },
        scales: utvecklingsAxlar(matt)
      }
    }, Math.max(420, 300 + serier.length * 14));
    /* Många linjer: peka på en linje eller ett namn i teckenförklaringen
       så tonas de övriga ned. */
    if (serier.length >= 3) K.aktiveraToning(K.diagramFor("diagram-utveckling"));
  }

  function utanUtveckling(matt) {
    K.taBortDiagram("diagram-utveckling");
    el("diagram-utveckling").closest(".kort").hidden = true;
    el("slutsats-utveckling").innerHTML = "<p>Inget av de två skolornas " +
      gruppText() + " har " + matt.namn.toLowerCase() + " redovisad något " +
      "år. Skolverket redovisar inte uppgifter som bygger på färre än tio " +
      "elever.</p>";
    el("tabell-utveckling").innerHTML = "";
  }

  function utvecklingsTexter(serier, matt) {
    el("kalla-utveckling").textContent = matt.forklaring +
      " Året är det år eleverna gick ut, i juni." + saknadeArText() +
      (serier.length > 3
        ? " Peka på ett namn i teckenförklaringen så tonas de andra " +
          "linjerna ned; klicka för att dölja linjen."
        : "");
    K.sattDataNot("not-utveckling",
      "<p>En linje bryts de år utbildningen hade <strong>färre än tio " +
      "avgångselever</strong> – Skolverket redovisar då inte värdet, av " +
      "sekretesskäl. I tabellen visas de åren som &rdquo;..&rdquo;.</p>");
  }

  /* Finns inget att visa för något av måtten göms avsnittet. Finns det
     något, men inte för det valda måttet, står avsnittet kvar med en
     förklaring – annars försvinner måttväljaren och läsaren kommer inte
     tillbaka. */
  function ritaUtveckling() {
    var matt = mattMed(el("matt-valjare").value);
    var ar = arsskala();
    var lista = synligaProgram();
    el("sektion-utveckling").hidden = !harNagotMatt(lista, ar);
    if (el("sektion-utveckling").hidden) return;
    var serier = utvecklingsSerier(lista, ar, matt);
    if (!serier.length) {
      utanUtveckling(matt);
      return;
    }
    el("diagram-utveckling").closest(".kort").hidden = false;
    ritaUtvecklingsdiagram(serier, ar, matt);
    utvecklingsTexter(serier, matt);
    ritaSlutsatsUtveckling(serier, matt);
    ritaTabellUtveckling(matt);
  }

  S.ritaUtveckling = ritaUtveckling;
  S.utvecklingsSerier = utvecklingsSerier;
})();
