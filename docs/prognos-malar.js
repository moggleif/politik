/* Prognoskollen — sektion 1, vad prognoserna sa om ett år. Alla prognos-
   filer delar läget och hjälparna genom window.PROGNOSSIDA. */
(function () {
  "use strict";

  var K = window.KIS;
  var FARG = K.FARG;
  var el = K.el;
  var esc = K.esc;
  var talSv = K.talSv;
  var S = window.PROGNOSSIDA;
  var L = S.lage;
  var ENHET = S.ENHET;

  /* ---------- Sektion 1: Vad sa prognoserna om år X? ---------- */

  /* Prognoserna som har ett utfall att jämföras med år `malAr`, äldst
     först. */
  function malarPunkter(data, malAr) {
    var punkter = [];
    data.prognoser.forEach(function (p) {
      var a = p.avvikelser[String(malAr)];
      if (a) punkter.push({ prognosAr: p.prognosAr, avv: a });
    });
    punkter.sort(function (x, y) { return x.prognosAr - y.prognosAr; });
    return punkter;
  }

  function malarPekruta(punkter) {
    return {
      callbacks: {
        title: function (it) { return "Prognosen gjord " + it[0].label; },
        label: function (it) {
          var a = punkter[it.dataIndex].avv;
          return [
            "Prognosen sa: " + talSv(a.prognos) + " " + ENHET,
            "Det blev: " + talSv(a.utfall) + " " + ENHET,
            K.riktning(a.diff, 0,
              { upp: "För högt: ", ner: "För lågt: ", noll: "Avvikelse: " }) +
              talSv(Math.abs(a.diff)) +
              " personer (" + talSv(Math.abs(a.pct), 1) + " %)"
          ];
        }
      }
    };
  }

  function malarSkalor() {
    return {
      x: {
        title: { display: true, text: "Avvikelse mot utfallet, antal personer", color: FARG.muted },
        grid: { color: FARG.grid },
        border: { color: FARG.baseline },
        ticks: { callback: function (v) { return talSv(v); } }
      },
      y: {
        title: { display: true, text: "Prognos gjord år", color: FARG.muted },
        grid: { display: false },
        border: { color: FARG.baseline }
      }
    };
  }

  /* Liggande staplar som K.liggandeStaplar ritar, men medvetet inte via
     den (#88): diagrammet har rubrik på årsaxeln, året i tooltipens
     titel och tjockare, glesare staplar (24 px, 44 px per rad). Att gå
     via den delade formen hade ändrat hur det ser ut. */
  function ritaMalardiagram(punkter) {
    var ctx = el("diagram-malar");
    if (L.malarChart) L.malarChart.destroy();
    ctx.parentElement.style.height = Math.max(220, punkter.length * 44 + 80) + "px";
    L.malarChart = new Chart(ctx, {
      type: "bar",
      data: {
        labels: punkter.map(function (p) { return String(p.prognosAr); }),
        datasets: [{
          data: punkter.map(function (p) { return p.avv.diff; }),
          backgroundColor: punkter.map(function (p) { return p.avv.diff >= 0 ? FARG.rod : FARG.bla; }),
          borderRadius: 4,
          borderSkipped: "start",
          maxBarThickness: 24
        }]
      },
      options: {
        indexAxis: "y",
        maintainAspectRatio: false,
        responsive: true,
        plugins: { legend: { display: false }, tooltip: malarPekruta(punkter) },
        scales: malarSkalor()
      }
    });
  }

  var FEL_ORD = { upp: "för högt", ner: "för lågt", noll: "från utfallet" };

  function hurFel(avv) {
    return talSv(Math.abs(avv.diff)) + " personer " + K.riktning(avv.diff, 0, FEL_ORD) +
      " (" + talSv(Math.abs(avv.pct), 1) + " %).</p>";
  }

  /* Klarspråkssammanfattning */
  function malarSlutsats(punkter, malAr) {
    var forsta = punkter[0], sista = punkter[punkter.length - 1];
    var html = "<p><strong>Tidigaste prognosen</strong> (gjord " + esc(forsta.prognosAr) + ", " +
      esc(forsta.avv.avstand) + " år i förväg) trodde på " + talSv(forsta.avv.prognos) +
      " " + ENHET + " år " + malAr + ". Det blev " + talSv(forsta.avv.utfall) +
      " – prognosen låg " + hurFel(forsta.avv);
    if (sista === forsta) return html;
    return html + "<p><strong>Senaste prognosen</strong> (gjord " + esc(sista.prognosAr) + ", " +
      (sista.avv.avstand === 0 ? "samma år" : esc(sista.avv.avstand) + " år i förväg") +
      ") trodde på " + talSv(sista.avv.prognos) + ". Den låg " + hurFel(sista.avv);
  }

  function malarTabell(punkter, malAr) {
    return "<caption>Prognoser för år " + malAr + " jämfört med utfallet " +
      talSv(punkter[0].avv.utfall) + " " + ENHET + ".</caption>" +
      "<thead><tr><th scope=\"col\">Prognos gjord år</th><th scope=\"col\">Prognosen sa</th>" +
      "<th scope=\"col\">Skillnad (personer)</th><th scope=\"col\">Fel i procent</th></tr></thead><tbody>" +
      punkter.map(function (p) {
        return "<tr><td>" + esc(p.prognosAr) + "</td><td>" + talSv(p.avv.prognos) + "</td><td>" +
          K.medTecken(p.avv.diff) + "</td><td>" +
          talSv(p.avv.pct, 1) + " %</td></tr>";
      }).join("") + "</tbody>";
  }

  function ritaMalar(data, malAr) {
    var punkter = malarPunkter(data, malAr);
    if (!punkter.length) return;
    ritaMalardiagram(punkter);
    el("kalla-malar").innerHTML =
      "Utfall " + malAr + ": " + talSv(punkter[0].avv.utfall) + " " + ENHET + " (SCB). " +
      "Röd stapel = prognosen för hög, blå = för låg. Källor: se längst ned.";
    el("slutsats-malar").innerHTML = malarSlutsats(punkter, malAr);
    el("tabell-malar").innerHTML = malarTabell(punkter, malAr);
  }

  /* Åren som någon prognos kan jämföras med, senast först. */
  function jamforbaraAr(data) {
    var ar = {};
    data.prognoser.forEach(function (p) {
      Object.keys(p.avvikelser).forEach(function (a) { ar[a] = true; });
    });
    return Object.keys(ar).map(Number).sort(function (a, b) { return b - a; });
  }

  function initMalar(data) {
    var lista = jamforbaraAr(data);
    if (!lista.length) return false;

    var valjare = el("ar-valjare");
    lista.forEach(function (a) {
      var o = document.createElement("option");
      o.value = a; o.textContent = a;
      valjare.appendChild(o);
    });
    /* Valt år speglas i adressraden (?year=) så att vyn går att länka */
    K.kopplaValjare(valjare, "year", function () {
      ritaMalar(data, Number(valjare.value));
    });
    ritaMalar(data, Number(valjare.value) || lista[0]);
    el("sektion-malar").hidden = false;
    return true;
  }

  S.malarPunkter = malarPunkter;
  S.jamforbaraAr = jamforbaraAr;
  S.initMalar = initMalar;
})();
