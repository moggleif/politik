/* Grundskolorna i årskurs 9 — diagrammet över tid, tabellen och noterna.
   Alla grundskolor-filer delar läget och hjälparna genom window.SKOLSIDA. */
(function () {
  "use strict";

  var K = window.KIS;
  var FARG = K.FARG;
  var el = K.el;
  var esc = K.esc;
  var S = window.SKOLSIDA;
  var L = S.lage;
  var sistaAr = S.sistaAr;
  var lasar = S.lasar;
  var punkt = S.punkt;
  var vardet = S.vardet;
  var text = S.text;
  var valdMatt = S.valdMatt;
  var synliga = S.synliga;
  var snittSerie = S.snittSerie;
  var skolserier = S.skolserier;
  var kopplingar = S.kopplingar;
  var ritaSkolval = S.ritaSkolval;

  function trendEtikett(matt) {
    return function (it) {
        var ds = it.dataset;
        var rad = ds.label + ": " + text(ds.punkter[it.dataIndex], matt);
        var p = ds.punkter[it.dataIndex];
        if (p && p.mark === "ca100") rad += " (ritas som 99 %)";
        var n = ds.antal[it.dataIndex];
        return n === null || n === undefined
          ? rad : [rad, "Elever i årskurs 9: " + n];
      };
  }

  function trendOptions(matt) {
    var opt = K.arsOptions({ ytitel: matt.lang, etikett: trendEtikett(matt) });
    opt.interaction = { mode: "nearest", intersect: false };
    opt.plugins.tooltip.callbacks.title = function (it) {
      return "Läsåret " + lasar(Number(it[0].label));
    };
    opt.plugins.tooltip.filter = function (it) { return !it.dataset.koppling; };
    opt.plugins.legend = { display: false };
    opt.scales.x.title = {
      display: true,
      color: FARG.muted,
      text: "Utgångsår (läsåret 2025/26 är 2026)"
    };
    if (matt.andel) opt.scales.y.max = 100;
    return opt;
  }

  function ritaTrend() {
    var matt = valdMatt();
    var skolor = synliga();
    var ar = L.data.ar;
    var snittserier = L.data.snitt.map(function (s, i) { return snittSerie(s, i, matt); });
    var chart = K.rita("diagram-trend", {
      type: "line",
      data: { labels: ar.map(String), datasets: skolserier(skolor, matt)
        .concat(snittserier, kopplingar(skolor, matt)) },
      options: trendOptions(matt)
    }, 560);
    K.aktiveraToning(chart, false);
    ritaSkolval(skolor);
    el("kalla-trend").textContent =
      "Källa: Skolverket, läsåren " + lasar(ar[0]) + "–" + lasar(sistaAr()) +
      ". " + matt.lang + ", alla elever i årskurs 9.";
    tabellTrend(skolor, matt);
    noterTrend(skolor, matt);
    sammanfattaTrend(skolor, matt);
  }

  function tabellTrend(skolor, matt) {
    var ar = L.data.ar;
    el("tabell-trend").innerHTML =
      "<thead><tr><th scope=\"col\">Skola</th>" +
      ar.map(function (a) {
        return "<th scope=\"col\">" + esc(lasar(a)) + "</th>";
      }).join("") + "</tr></thead><tbody>" +
      L.data.snitt.map(function (s) { return [s, s.namn + " (snitt)"]; })
        .concat(skolor.map(function (s) { return [s, s.namn]; }))
        .map(function (par) {
          return "<tr><th scope=\"row\">" + esc(par[1]) + "</th>" +
            ar.map(function (a) {
              return "<td>" + esc(text(punkt(par[0], a, matt.falt), matt)) + "</td>";
            }).join("") + "</tr>";
        }).join("") + "</tbody>";
  }

  function noterTrend(skolor, matt) {
    var dolt = [];
    var cirka = 0;
    skolor.concat(L.data.snitt).forEach(function (s) {
      L.data.ar.forEach(function (a) {
        var p = punkt(s, a, matt.falt);
        if (p && p.mark === "dolt") dolt.push(s.namn + " " + lasar(a));
        if (p && (p.mark === "ca100" || p.mark === "ungefar")) cirka++;
      });
    });
    var delar = [];
    if (dolt.length) {
      delar.push("Följande värden redovisas inte av Skolverket (färre än tio " +
        "elever) och ritas som luckor: " + esc(dolt.join(", ")) + ".");
    }
    if (cirka) {
      delar.push(cirka + " punkter är <strong>≈100 %</strong> eller " +
        "innehåller en sådan enhet. De ritas som 99 % och skrivs med " +
        "≈ i tabellen och pekrutan. Se &rdquo;Om den här sidan&rdquo;.");
    }
    K.sattDataNot("not-trend", delar.join(" "));
  }

  function sammanfattaTrend(skolor, matt) {
    var ar = sistaAr();
    var med = skolor.filter(function (s) { return vardet(s, ar, matt.falt) !== null; })
      .sort(function (x, y) { return vardet(y, ar, matt.falt) - vardet(x, ar, matt.falt); });
    if (!med.length) { el("slutsats-trend").innerHTML = ""; return; }
    var hogst = med[0], lagst = med[med.length - 1];
    el("slutsats-trend").innerHTML =
      "<p>Läsåret " + esc(lasar(ar)) + " hade <strong>" + esc(hogst.namn) +
      "</strong> det högsta värdet (" + esc(text(punkt(hogst, ar, matt.falt), matt)) +
      ") och <strong>" + esc(lagst.namn) + "</strong> det lägsta (" +
      esc(text(punkt(lagst, ar, matt.falt), matt)) + ") av de " + med.length +
      " visade skolor som hade elever i årskurs 9.</p>";
  }

  function sattAllaSynliga(visa) {
    if (visa) L.dolda = {};
    else {
      synliga().concat(L.data.snitt).forEach(function (s) { L.dolda[s.id] = true; });
    }
    ritaTrend();
  }

  S.ritaTrend = ritaTrend;
  S.sattAllaSynliga = sattAllaSynliga;
})();
