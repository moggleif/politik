/* Meritvärden på Kungsbackas gymnasieskolor — avsnitt 4, översökta
   utbildningar. Alla merit-filer delar läget och hjälparna genom
   window.MERITSIDA. */
(function () {
  "use strict";

  var K = window.KIS;
  var FARG = K.FARG;
  var el = K.el;
  var esc = K.esc;
  var rita = K.rita;
  var S = window.MERITSIDA;
  var L = S.lage;

  /* ---------- Avsnitt 4: översökta utbildningar ---------- */

  function stapel(etikett, data, farg) {
    return { label: etikett, data: data, backgroundColor: farg, maxBarThickness: 44 };
  }

  function konkurrensData(rader) {
    return {
      labels: rader.map(function (r) { return String(r.ar); }),
      datasets: [
        stapel("Översökta: fler behöriga sökande än platser",
          rader.map(function (r) { return r.medGrans; }), FARG.blaMork),
        stapel("Alla behöriga sökande fick plats",
          rader.map(function (r) { return r.allaAntagna; }), FARG.blaLjus),
        stapel("Ingen antagning på betyg",
          rader.map(function (r) { return r.ovrigt; }), FARG.baseline)
      ]
    };
  }

  function konkurrensTooltip(rader) {
    return {
      callbacks: {
        title: function (it) { return "Slutantagningen " + it[0].label; },
        label: function (it) {
          return it.dataset.label + ": " + it.parsed.y + " av " +
            rader[it.dataIndex].antalUtbildningar + " utbildningar";
        }
      }
    };
  }

  var KONKURRENSAXLAR = {
    x: { stacked: true, grid: { display: false }, border: { color: FARG.baseline } },
    y: {
      stacked: true,
      title: { display: true, text: "Antal utbildningar", color: FARG.muted },
      grid: { color: FARG.grid },
      border: { color: FARG.baseline },
      beginAtZero: true,
      ticks: { precision: 0 }
    }
  };

  function ritaKonkurrensdiagram(rader) {
    rita("diagram-konkurrens", {
      type: "bar",
      data: konkurrensData(rader),
      options: {
        maintainAspectRatio: false,
        responsive: true,
        plugins: {
          legend: { display: true, position: "bottom", labels: { boxWidth: 18 } },
          tooltip: konkurrensTooltip(rader)
        },
        scales: KONKURRENSAXLAR
      }
    }, 380);
  }

  function andelOversokta(r) { return Math.round(100 * r.medGrans / r.antalUtbildningar); }

  /* Två rapportformer bakom samma stapel – det måste läsaren veta om. */
  function tvaRedovisningssatt(rader) {
    var bytesAr = rader.filter(function (r) { return r.markor === "fetstil"; });
    if (!bytesAr.length || bytesAr.length >= rader.length) return "";
    return "<p><strong>Två redovisningssätt:</strong> rapporterna anger " +
      "detta på två olika sätt. Till och med " +
      esc(rader[rader.length - bytesAr.length - 1].ar) + " skrevs fotnoten " +
      "&rdquo;alla behöriga sökande är antagna&rdquo; i stället för en " +
      "antagningspoäng. Från " + esc(bytesAr[0].ar) + " skrivs poängen alltid ut, " +
      "och de utbildningar som saknade lediga platser markeras i stället med " +
      "fet stil. Definitionerna sammanfaller inte helt: en utbildning där " +
      "de behöriga sökande precis fyllde platserna räknas åt olika håll " +
      "före och efter bytet.</p>";
  }

  function konkurrensSlutsats(rader) {
    var forsta = rader[0], sista = rader[rader.length - 1];
    return "<p>" + esc(sista.ar) + " var <strong>" + esc(sista.medGrans) + " av " +
      esc(sista.antalUtbildningar) + "</strong> utbildningar översökta, alltså " +
      "hade fler behöriga sökande än platser (" + andelOversokta(sista) + " procent). " +
      esc(forsta.ar) + " var det " + esc(forsta.medGrans) + " av " +
      esc(forsta.antalUtbildningar) + " (" + andelOversokta(forsta) + " procent). " +
      "Andelen räknar utbildningar, inte sökande: en utbildning med några få " +
      "behöriga sökande över platserna räknas lika mycket som en med många.</p>" +
      tvaRedovisningssatt(rader);
  }

  function konkurrensTabell(rader) {
    var t = "<caption>Antal utbildningar per antagningsläge och år, båda " +
      "gymnasieskolorna. Varje utbildning räknas som en, oavsett hur många " +
      "platser och sökande den hade.</caption>";
    t += "<thead><tr><th scope=\"col\">År</th>" +
      "<th scope=\"col\">Översökta (fler sökande än platser)</th>" +
      "<th scope=\"col\">Alla behöriga fick plats</th>" +
      "<th scope=\"col\">Ingen antagning på betyg</th>" +
      "<th scope=\"col\">Totalt</th></tr></thead><tbody>";
    rader.forEach(function (r) {
      t += "<tr><td>" + esc(r.ar) + "</td><td>" + esc(r.medGrans) + "</td><td>" +
        esc(r.allaAntagna) + "</td><td>" + esc(r.ovrigt) + "</td><td>" +
        esc(r.antalUtbildningar) + "</td></tr>";
    });
    return t + "</tbody>";
  }

  function ritaKonkurrens() {
    var rader = L.data.sammanfattning;
    el("sektion-konkurrens").hidden = !rader.length;
    if (!rader.length) return;
    ritaKonkurrensdiagram(rader);
    el("kalla-konkurrens").textContent =
      "Båda gymnasieskolornas utbildningar tillsammans. Staplarna räknar " +
      "utbildningar, inte sökande eller platser. Grå del: utbildningar " +
      "som antog på färdighetsprov, saknade behöriga sökande eller placerades " +
      "manuellt.";
    el("slutsats-konkurrens").innerHTML = konkurrensSlutsats(rader);
    el("tabell-konkurrens").innerHTML = konkurrensTabell(rader);
  }

  S.ritaKonkurrens = ritaKonkurrens;
})();
