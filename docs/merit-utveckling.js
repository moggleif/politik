/* Meritvärden på Kungsbackas gymnasieskolor — avsnitt 1, utvecklingen
   program för program. Alla merit-filer delar läget och hjälparna genom
   window.MERITSIDA. */
(function () {
  "use strict";

  var K = window.KIS;
  var FARG = K.FARG;
  var serieStil = K.serieStil;
  var el = K.el;
  var talSv = K.talSv;
  var esc = K.esc;
  var rita = K.rita;
  var S = window.MERITSIDA;
  var L = S.lage;
  var GYMNASIEREFORMER = S.GYMNASIEREFORMER;
  var arsskala = S.arsskala;
  var saknadeAr = S.saknadeAr;
  var saknadeArText = S.saknadeArText;
  var ritaSlutsatsUtveckling = S.ritaSlutsatsUtveckling;
  var ritaTabellUtveckling = S.ritaTabellUtveckling;

  /* ---------- Avsnitt 1: utvecklingen program för program ---------- */

  function arsfalt(varden, ar, falt) {
    return ar.map(function (a) {
      var v = varden[String(a)];
      return v ? falt(v) : null;
    });
  }

  function serie(etikett, varden, aretsnamn) {
    var ar = arsskala();
    return {
      etikett: etikett,
      varden: arsfalt(varden, ar, function (v) { return v.medel; }),
      antal: arsfalt(varden, ar, function (v) { return v.antal; }),
      skola: arsfalt(varden, ar, function (v) { return v.skola; }),
      aretsnamn: arsfalt(varden, ar, aretsnamn)
    };
  }

  /* Inriktningar har bytt namn – visa vad den hette just det året */
  function inriktningensNamn(v) {
    return v.daNamn ? v.daNamn.join(" och ") : null;
  }

  function programmetsNamn(v) { return v.namn || null; }

  function serierUtveckling(valdEtikett) {
    if (!valdEtikett) {
      return L.data.program.map(function (p) {
        return serie(p.etikett, p.varden, programmetsNamn);
      });
    }
    var program = L.data.program.filter(function (p) {
      return p.etikett === valdEtikett;
    })[0];
    if (!program) return [];
    return program.inriktningar.map(function (i) {
      return serie(i.namn, i.varden, inriktningensNamn);
    });
  }

  function sist(s) {
    for (var i = s.varden.length - 1; i >= 0; i--) {
      if (s.varden[i] !== null) return s.varden[i];
    }
    return -1;
  }

  /* Sortera efter senaste kända värde, så att teckenförklaringen står i
     samma ordning som linjerna ligger i diagrammets högerkant. */
  function synligaSerier(valt) {
    var serier = serierUtveckling(valt).filter(function (s) {
      return s.varden.some(function (v) { return v !== null; });
    });
    serier.sort(function (a, b) { return sist(b) - sist(a); });
    return serier;
  }

  /* Syskonsidan slutbetyg.js har funktioner med samma namn, och det de
     delar ligger i gemensam-*.js (#66). Utvecklingen program för program,
     dess slutsatstext och dess tabell lämnades medvetet kvar: de ritar
     olika mått på olika skalor, här med namnbyten och sist antagnas poäng,
     och likheten är formen, inte innehållet. Slå inte ihop dem för
     likhetens skull. */

  function utvecklingsSerie(s, i) {
    var stil = serieStil(i);
    return {
      label: s.etikett,
      data: s.varden,
      antal: s.antal,
      skola: s.skola,
      aretsnamn: s.aretsnamn,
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

  function utvecklingsPekruta() {
    return {
      callbacks: {
        title: function (it) { return "År " + it[0].label; },
        label: function (it) {
          var i = it.dataIndex, d = it.dataset;
          var rader = [d.label + ": " + talSv(it.parsed.y, 1)];
          if (d.aretsnamn && d.aretsnamn[i]) {
            rader.push("Hette då " + d.aretsnamn[i]);
          }
          if (d.skola && d.skola[i]) rader.push(d.skola[i]);
          if (d.antal && d.antal[i] > 1) {
            rader.push("Snitt av " + d.antal[i] + " inriktningar");
          }
          return rader;
        }
      }
    };
  }

  function utvecklingsSkalor() {
    return {
      x: {
        grid: { display: false },
        border: { color: FARG.baseline },
        ticks: { maxRotation: 0, autoSkipPadding: 8 }
      },
      y: {
        title: { display: true, text: "Meritvärde (0–340)", color: FARG.muted },
        grid: { color: FARG.grid },
        border: { color: FARG.baseline },
        beginAtZero: false,
        grace: "8%",
        ticks: { callback: function (v) { return talSv(v); } }
      }
    };
  }

  function ritaUtvecklingsdiagram(serier) {
    rita("diagram-utveckling", {
      type: "line",
      plugins: [K.regimmarkering(GYMNASIEREFORMER)],
      data: { labels: arsskala().map(String), datasets: serier.map(utvecklingsSerie) },
      options: {
        maintainAspectRatio: false,
        responsive: true,
        interaction: { mode: "nearest", intersect: false },
        plugins: {
          legend: { display: true, position: "bottom", labels: { boxWidth: 40 } },
          tooltip: utvecklingsPekruta()
        },
        scales: utvecklingsSkalor()
      }
    }, Math.max(440, 320 + serier.length * 14));

    /* Många linjer: peka på en linje eller ett namn i teckenförklaringen
       så tonas de övriga ned. */
    if (serier.length >= 3) K.aktiveraToning(K.diagramFor("diagram-utveckling"));
  }

  function utvecklingsKalla(valt, antal) {
    return (valt
      ? "Medelmeritvärdet för dem som antogs till inriktningen, " +
        "slutantagningen. "
      : "Ovägt genomsnitt av inriktningarnas medelmeritvärden, " +
        "slutantagningen. ") +
      "Högsta möjliga meritvärde är 340." + saknadeArText() +
      (antal > 3
        ? " Peka på ett namn i teckenförklaringen så tonas de andra linjerna " +
          "ned; klicka för att dölja linjen."
        : "");
  }

  function utvecklingsNot() {
    var saknas = saknadeAr();
    return saknas.length
      ? "<p>" + (saknas.length === 1 ? "Året " : "Åren ") +
        "<strong>" + esc(saknas.join(", ")) + "</strong> saknar rapport och " +
        "linjerna bryts där. Varför rapporten inte går att få tag på " +
        "beskrivs under <a href=\"#sektion-om\">Om den här sidan</a>.</p>"
      : "";
  }

  function ritaUtveckling() {
    var valt = el("program-valjare").value;
    var serier = synligaSerier(valt);
    ritaUtvecklingsdiagram(serier);
    el("kalla-utveckling").textContent = utvecklingsKalla(valt, serier.length);
    K.sattDataNot("not-utveckling", utvecklingsNot());
    ritaSlutsatsUtveckling(serier, valt);
    ritaTabellUtveckling(valt);
  }

  S.serierUtveckling = serierUtveckling;
  S.ritaUtveckling = ritaUtveckling;
})();
