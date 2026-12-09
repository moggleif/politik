/* Prognoskollen — sektion 3, alla prognoser och utfallet. Alla prognos-
   filer delar läget och hjälparna genom window.PROGNOSSIDA. */
(function () {
  "use strict";

  var K = window.KIS;
  var FARG = K.FARG;
  var rampFarg = K.rampFarg;
  var el = K.el;
  var esc = K.esc;
  var talSv = K.talSv;
  var S = window.PROGNOSSIDA;
  var ENHET = S.ENHET;
  var ENHET_LANG = S.ENHET_LANG;
  var harLuckor = S.harLuckor;
  var glesStil = S.glesStil;

  /* ---------- Sektion 3: Spagettidiagram ---------- */

  /* Årsfönstret som diagrammet och dess tabeller visar: börja vid den
     tidigaste prognosen, men visa alltid minst tio års faktisk utveckling
     som bakgrund. Delas av spagettidiagrammet och utfallstabellen så att
     de visar samma period. */
  function arsfonster(data) {
    var utfallAr = Object.keys(data.utfall).map(Number);
    var allaAr = {};
    utfallAr.forEach(function (a) { allaAr[a] = true; });
    data.prognoser.forEach(function (p) {
      Object.keys(p.prognos).forEach(function (a) { allaAr[a] = true; });
    });
    /* Kohortframskrivningen räcker längre fram än prognoserna. Klipps
       fönstret vid sista prognosåret ser den orange linjen ut att ta slut
       där, som om datat vore slut. */
    if (data.kohort) {
      Object.keys(data.kohort.framskrivning).forEach(function (a) { allaAr[a] = true; });
    }
    var ar = Object.keys(allaAr).map(Number).sort(function (a, b) { return a - b; });
    var forstaPrognosAr = data.prognoser.length
      ? Math.min.apply(null, data.prognoser.map(function (p) { return p.prognosAr; }))
      : ar[0];
    var start = Math.min(forstaPrognosAr, Math.max.apply(null, utfallAr) - 10);
    return ar.filter(function (a) { return a >= start; });
  }

  /* En prognos värden på årsskalan; ett år prognosen inte redovisar
     blir null, en lucka, aldrig en nolla. */
  function prognosvarden(p, ar) {
    return ar.map(function (a) {
      return p.prognos[String(a)] !== undefined ? p.prognos[String(a)] : null;
    });
  }

  /* En prognoslinje. Samma form i spagettidiagrammet och i den
     inzoomade bilden. */
  function prognosSerie(p, farg, varden) {
    var stil = glesStil(p);
    return {
      label: "Prognos " + p.prognosAr,
      data: varden,
      borderColor: farg,
      backgroundColor: farg,
      borderWidth: 2,
      borderDash: stil.borderDash || [],
      pointRadius: stil.pointRadius,
      pointHoverRadius: 5,
      spanGaps: stil.spanGaps,
      tension: 0.1
    };
  }

  function linjePekruta() {
    return {
      callbacks: {
        title: function (it) { return "År " + it[0].label; },
        label: function (it) {
          return it.dataset.label + ": " + talSv(it.parsed.y) + " " + ENHET;
        }
      }
    };
  }

  function arsaxel() {
    return {
      grid: { display: false },
      border: { color: FARG.baseline },
      ticks: { maxRotation: 0, autoSkipPadding: 12 }
    };
  }

  function spagettiSerier(data, ar) {
    var n = data.prognoser.length;
    var dataset = data.prognoser.map(function (p, i) {
      return prognosSerie(p, rampFarg(i, n), prognosvarden(p, ar));
    });
    /* Kohortlinjen ritas bara när 16–19-sidans kohort.js är inläst */
    if (data.kohort && K.kohortDataset) dataset.push(K.kohortDataset(data, ar, 2));
    dataset.push(K.utfallDataset(data, ar));
    return dataset;
  }

  /* Sammanfatta: utfallet plus rampens ändpunkter */
  function spagettiForklaring(data) {
    return {
      display: true,
      labels: {
        generateLabels: function () {
          var n = data.prognoser.length;
          var poster = [{ text: "Faktiskt utfall (SCB)", strokeStyle: FARG.ink, fillStyle: FARG.ink, lineWidth: 3 }];
          if (data.kohort) {
            poster.push({ text: "Kohortframskrivning (SCB " + data.kohort.basAr + ")",
              strokeStyle: FARG.orange, fillStyle: FARG.orange, lineWidth: 2 });
          }
          if (n > 1) {
            poster.push({ text: "Äldsta prognosen (" + data.prognoser[0].prognosAr + ")",
              strokeStyle: rampFarg(0, n), fillStyle: rampFarg(0, n), lineWidth: 2 });
            poster.push({ text: "Senaste prognosen (" + data.prognoser[n - 1].prognosAr + ")",
              strokeStyle: rampFarg(n - 1, n), fillStyle: rampFarg(n - 1, n), lineWidth: 2 });
          } else if (n === 1) {
            poster.push({ text: "Prognos " + data.prognoser[0].prognosAr,
              strokeStyle: rampFarg(0, 1), fillStyle: rampFarg(0, 1), lineWidth: 2 });
          }
          return poster;
        }
      }
    };
  }

  function ritaSpagetti(data, ar) {
    var ctx = el("diagram-spagetti");
    ctx.parentElement.style.height = "420px";
    var chart = new Chart(ctx, {
      type: "line",
      data: { labels: ar.map(String), datasets: spagettiSerier(data, ar) },
      options: {
        maintainAspectRatio: false,
        responsive: true,
        interaction: { mode: "nearest", intersect: false },
        plugins: { legend: spagettiForklaring(data), tooltip: linjePekruta() },
        scales: {
          x: arsaxel(),
          y: {
            title: { display: true, text: ENHET_LANG, color: FARG.muted },
            grid: { color: FARG.grid },
            border: { color: FARG.baseline },
            ticks: { callback: function (v) { return talSv(v); } }
          }
        }
      }
    });
    /* Peka på en linje så tonas de andra ned – teckenförklaringen är
       sammanfattad, så toningen styrs bara från själva diagrammet. */
    K.aktiveraToning(chart, false);
  }

  function glesaText(data) {
    var glesa = data.prognoser.filter(harLuckor);
    if (!glesa.length) return "";
    return glesa.length === data.prognoser.length
      ? " Prognoslinjerna är streckade med punkter, eftersom rapporterna " +
        "bara redovisar vissa år: punkterna är rapportens värden, linjen " +
        "däremellan är dragen rakt och är inte prognosvärden."
      : " Streckade linjer med punkter är prognoser som bara redovisar " +
        "vissa år (" + glesa.map(function (p) { return p.prognosAr; }).join(", ") +
        "): punkterna är rapportens värden, linjen däremellan är dragen rakt " +
        "och är inte prognosvärden.";
  }

  function spagettiKalla(data) {
    return (data.prognoser.length > 1
      ? "Svart linje: SCB:s faktiska siffror 31 december. Blå linjer: kommunens " +
        "prognoser – ju mörkare linje, desto senare är prognosen gjord. " +
        "Peka på en linje så tonas de övriga ned."
      : "Svart linje: SCB:s faktiska siffror 31 december. Blå linje: kommunens prognos.") +
      (data.kohort ? " Orange linje: kohortframskrivningen ur åldersklasserna "
        + data.kohort.basAr + "." : "") +
      glesaText(data);
  }

  function cell(v) {
    return "<td>" + (v !== undefined ? talSv(v) : "–") + "</td>";
  }

  function spagettiRad(data, a) {
    return "<tr><td>" + a + "</td>" + cell(data.utfall[String(a)]) +
      (data.kohort ? cell(data.kohort.framskrivning[String(a)]) : "") +
      data.prognoser.map(function (p) { return cell(p.prognos[String(a)]); }).join("") +
      "</tr>";
  }

  /* Tabell: matris år × prognos */
  function spagettiTabell(data, ar) {
    return "<caption>Faktiskt utfall och samtliga prognoser, antal " + ENHET + ".</caption>" +
      "<thead><tr><th scope=\"col\">År</th><th scope=\"col\">Utfall (SCB)</th>" +
      (data.kohort ? "<th scope=\"col\">Kohortframskrivning</th>" : "") +
      data.prognoser.map(function (p) {
        return "<th scope=\"col\">Prognos " + esc(p.prognosAr) + "</th>";
      }).join("") + "</tr></thead><tbody>" +
      ar.map(function (a) { return spagettiRad(data, a); }).join("") + "</tbody>";
  }

  function initSpagetti(data) {
    var ar = arsfonster(data);
    ritaSpagetti(data, ar);
    el("kalla-spagetti").textContent = spagettiKalla(data);
    el("tabell-spagetti").innerHTML = spagettiTabell(data, ar);
    el("sektion-spagetti").hidden = false;
  }

  S.prognosvarden = prognosvarden;
  S.prognosSerie = prognosSerie;
  S.linjePekruta = linjePekruta;
  S.arsaxel = arsaxel;
  S.arsfonster = arsfonster;
  S.initSpagetti = initSpagetti;
})();
