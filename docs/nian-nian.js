/* Från nian till gymnasiet — avsnitt 1, nian. Alla nian-filer delar läget
   och hjälparna genom window.NIANSIDA. */
(function () {
  "use strict";

  var K = window.KIS;
  var el = K.el;
  var talSv = K.talSv;
  var esc = K.esc;
  var rita = K.rita;
  var S = window.NIANSIDA;
  var L = S.lage;
  var pct = S.pct;
  var num = S.num;
  var linjeOptions = S.linjeOptions;
  var linje = S.linje;
  var hojd = S.hojd;

  /* ---------- 1. Nian ---------- */

  /* 16 och 17 ämnen mäter olika saker och får inte bindas ihop av en
     linje. De ritas som två serier över samma x-axel: varje år hamnar i
     serien för sitt antal ämnen, och den andra serien har en lucka där. */
  function meritserier(serie) {
    function del(amnen) {
      return serie.map(function (p) {
        return p.meritamnen === amnen ? p.meritvarde : null;
      });
    }
    var datasets = [];
    var har16 = serie.some(function (p) { return p.meritamnen === 16; });
    if (har16) datasets.push(linje("Meritvärde, 16 ämnen", del(16), 0, 3));
    datasets.push(linje("Meritvärde, 17 ämnen", del(17), 1, 3));
    return datasets;
  }

  function meritnot(brott) {
    if (!brott) return "";
    return "Meritvärdet räknades över <strong>16 ämnen</strong> till och med " +
      "läsåret " + esc(lasarNian(brott - 1)) + " och över <strong>17 ämnen</strong> " +
      "från och med " + esc(lasarNian(brott)) + ". Hoppet mellan de åren är en " +
      "följd av regeländringen, inte av bättre betyg &ndash; därför två linjer.";
  }

  function ritaMerit() {
    var serie = L.data.nian;
    hojd("diagram-merit", 340);
    rita("diagram-merit", {
      type: "line",
      data: {
        labels: serie.map(function (p) { return String(p.ar); }),
        datasets: meritserier(serie)
      },
      options: linjeOptions("Meritvärde (max " + L.data.meritMax + ")", false,
        function (v) { return talSv(v, 1); })
    });
    K.sattDataNot("not-merit", meritnot(L.data.meritamnenBrott));
  }

  function lasarNian(ar) {
    for (var i = 0; i < L.data.nian.length; i++) {
      if (L.data.nian[i].ar === ar) return L.data.nian[i].lasar;
    }
    return String(ar);
  }

  function ritaBehorighetsdiagram(serie) {
    hojd("diagram-behorighet", 340);
    rita("diagram-behorighet", {
      type: "line",
      data: {
        labels: serie.map(function (p) { return String(p.ar); }),
        datasets: [
          linje("Behöriga till yrkesprogram",
            serie.map(function (p) { return p.andelBehorigYrkes; }), 0, 3),
          linje("Godkänt i alla ämnen",
            serie.map(function (p) { return p.andelAllaAmnen; }), 2, 2)
        ]
      },
      options: linjeOptions("Andel av eleverna (%)", false,
        function (v) { return talSv(v, 1) + " %"; })
    });
  }

  function visaNiantext(serie) {
    var f = serie[0], s = serie[serie.length - 1];
    var diff = s.andelBehorigYrkes - f.andelBehorigYrkes;
    el("kalla-nian").textContent =
      "Källa: Skolverket, slutbetyg i årskurs 9, läsåren " + f.lasar + "–" +
      s.lasar + ". Urval: samtliga elever utom nyinvandrade och elever med " +
      "okänd bakgrund.";
    el("slutsats-nian").innerHTML =
      "<p>Andelen niondeklassare i Kungsbacka som var behöriga till " +
      "gymnasiets yrkesprogram har gått från <strong>" +
      pct(f.andelBehorigYrkes) + "</strong> läsåret " + esc(f.lasar) + " till <strong>" +
      pct(s.andelBehorigYrkes) + "</strong> läsåret " + esc(s.lasar) + " &ndash; " +
      K.riktning(diff, 1, { upp: "en ökning", ner: "en minskning", noll: "en förändring" }) +
      " med " +
      talSv(Math.abs(diff), 1) + " procentenheter. Andelen med godkänt i " +
      "samtliga ämnen var " + pct(s.andelAllaAmnen) + " det sista läsåret.</p>";
  }

  function nianrad(p) {
    return "<tr><th scope=\"row\">" + esc(p.lasar) + "</th><td>" +
      (p.antal === null ? ".." : talSv(p.antal)) + "</td><td>" +
      num(p.meritvarde) + "</td><td>" + esc(p.meritamnen) + "</td><td>" +
      pct(p.andelBehorigYrkes) + "</td><td>" + pct(p.andelAllaAmnen) +
      "</td></tr>";
  }

  function visaNiantabell(serie) {
    el("tabell-nian").innerHTML =
      "<thead><tr><th scope=\"col\">Läsår</th><th scope=\"col\">Elever</th>" +
      "<th scope=\"col\">Meritvärde</th><th scope=\"col\">Ämnen i meritvärdet</th>" +
      "<th scope=\"col\">Behöriga till yrkesprogram</th>" +
      "<th scope=\"col\">Godkänt i alla ämnen</th></tr></thead><tbody>" +
      serie.map(nianrad).join("") + "</tbody>";
  }

  function ritaBehorighet() {
    ritaBehorighetsdiagram(L.data.nian);
    visaNiantext(L.data.nian);
    visaNiantabell(L.data.nian);
  }

  S.ritaMerit = ritaMerit;
  S.ritaBehorighet = ritaBehorighet;
  S.meritserier = meritserier;
})();
