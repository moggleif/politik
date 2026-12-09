/* Kostnad per elev i grundskolan — avsnitt 5, kostnadsslagen. Alla
   kostnader-filer delar läget och hjälparna genom window.KOSTNADSSIDA. */
(function () {
  "use strict";

  var K = window.KIS;
  var PALETT = K.PALETT;
  var el = K.el;
  var talSv = K.talSv;
  var esc = K.esc;
  var visa = K.visaTal;
  var S = window.KOSTNADSSIDA;
  var L = S.lage;
  var KUNGSBACKA = S.KUNGSBACKA;
  var cell = S.cell;
  var aren = S.aren;
  var kronor = S.kronor;

  /* ---------- 5. Kostnadsslagen ---------- */

  /* Alla år som något kostnadsslag har, inte bara det första slagets. */
  function slagensAr(slag) {
    var arMed = {};
    slag.forEach(function (s) {
      aren(s.omraden[KUNGSBACKA]).forEach(function (a) { arMed[a] = true; });
    });
    return Object.keys(arMed).map(Number).sort(function (a, b) {
      return a - b;
    });
  }

  var slagEtikett = function (it) {
    return it.dataset.label + ": " + kronor(it.parsed.y);
  };

  function ritaSlagdiagram(slag, ar) {
    var opt = K.arsOptions({ ytitel: "Kronor per elev, " + L.data.prisniva + " års prisnivå",
      etikett: slagEtikett });
    opt.scales.x.stacked = true;
    opt.scales.y.stacked = true;
    opt.scales.y.beginAtZero = true;
    K.rita("diagram-slag", {
      type: "bar",
      data: { labels: ar.map(String), datasets: slag.map(function (s, i) {
        var o = s.omraden[KUNGSBACKA];
        return {
          label: s.etikett,
          data: ar.map(function (a) { return cell(o, a, "fast"); }),
          backgroundColor: PALETT[i % PALETT.length],
          borderWidth: 0
        };
      }) },
      options: opt
    }, 420);
  }

  /* Slagen med värde det sista året, störst först. */
  function slagSistaAret(slag, sista) {
    return slag.map(function (s) {
      return { etikett: s.etikett, v: cell(s.omraden[KUNGSBACKA], sista, "fast") };
    }).filter(function (x) { return x.v !== null; })
      .sort(function (a, b) { return b.v - a.v; });
  }

  function slagslutsats(andelar, sista) {
    if (!andelar.length) return "";
    var summa = andelar.reduce(function (s, x) { return s + x.v; }, 0);
    var nast = andelar.length > 1
      ? " Näst störst var " + esc(andelar[1].etikett.toLowerCase()) +
        " med " + kronor(andelar[1].v) + "."
      : "";
    return "<p>År " + esc(sista) + " var <strong>" + esc(andelar[0].etikett) +
      "</strong> den största posten med " + kronor(andelar[0].v) + " per " +
      "elev, eller " + talSv(100 * andelar[0].v / summa, 1) + "&nbsp;% av " +
      "kostnaden." + nast + "</p>";
  }

  function ritaSlag() {
    var slag = L.data.kostnadsslag;
    var ar = slagensAr(slag);
    ritaSlagdiagram(slag, ar);
    el("kalla-slag").textContent =
      "Källa: " + L.data.kalla + ". Kommunens egna skolor, Kungsbacka, i " +
      L.data.prisniva + " års prisnivå. Skolskjuts ingår inte i de här posterna.";
    el("slutsats-slag").innerHTML = slagslutsats(slagSistaAret(slag, ar[ar.length - 1]),
      ar[ar.length - 1]);
    K.arstabell("tabell-slag", slag.map(function (s) { return esc(s.etikett); }), ar,
      function (a) {
        return slag.map(function (s) { return visa(cell(s.omraden[KUNGSBACKA], a, "fast")); });
      });
  }

  S.ritaSlag = ritaSlag;
  S.slagensAr = slagensAr;
  S.slagSistaAret = slagSistaAret;
})();
