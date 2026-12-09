/* Grundskolans resurser — avsnitt 6, rikets nivå som andel av BNP. Alla
   resurser-filer delar läget och hjälparna genom window.RESURSSIDA. */
(function () {
  "use strict";

  var K = window.KIS;
  var FARG = K.FARG;
  var el = K.el;
  var talSv = K.talSv;
  var esc = K.esc;
  var linjeSerie = K.linjeSerie;
  var S = window.RESURSSIDA;
  var L = S.lage;
  var arstabell = S.arstabell;

  /* ---------- 6. Rikets nivå: andel av BNP ---------- */

  /* Åren som har en andel av BNP, i ordning; tom lista utan serien. */
  function bnpAr(b) {
    return Object.keys(b || {}).map(Number).sort(function (x, y) { return x - y; });
  }

  var bnpEtikett = function (it) {
    return talSv(it.parsed.y, 2) + " % av BNP";
  };

  function ritaBnpdiagram(b, ar) {
    var opt = K.arsOptions({ ytitel: "Andel av BNP (%)", etikett: bnpEtikett });
    opt.plugins.legend.display = false;
    /* Rörelsen ligger i ett smalt band; en nollskalad axel skulle trycka
       ihop den till en rak linje. Att skalan är beskuren står i bildtexten. */
    opt.scales.y.beginAtZero = false;
    opt.scales.y.ticks.callback = function (v) { return talSv(v, 2) + " %"; };

    /* Serien har luckor i källan. spanGaps är false i linjeSerie, så de
       syns som avbrott i stället för att överbryggas med en rak linje. */
    var alla = K.arsskala(ar);
    K.rita("diagram-bnp", {
      type: "line",
      data: {
        labels: alla.map(String),
        datasets: [linjeSerie("Grundskolan i riket, andel av BNP", FARG.bla,
          alla.map(function (a) { return b[String(a)] ? b[String(a)].andel : null; }))]
      },
      options: opt
    }, 360);
  }

  /* saknadeArText ger en färdig mening; här behövs bara årtalen, så
     att de kan sättas in i en egen formulering om varför luckan finns. */
  function luckornot(ar) {
    var saknas = K.saknadeAr(ar);
    if (!saknas.length) return "";
    var lista = saknas.length === 1
      ? esc(saknas[0])
      : saknas.slice(0, -1).map(esc).join(", ") + " och " +
        esc(saknas[saknas.length - 1]);
    return "Kolada saknar rikstal för " + lista +
      ". De åren ritas som avbrott i linjen, inte som en rak sträcka " +
      "mellan de år som finns.";
  }

  function bnpslutsats(b, ar) {
    var forsta = ar[0], sista = ar[ar.length - 1];
    var lagst = ar.reduce(function (a, x) {
      return b[String(x)].andel < b[String(a)].andel ? x : a;
    }, forsta);
    var hogst = ar.reduce(function (a, x) {
      return b[String(x)].andel > b[String(a)].andel ? x : a;
    }, forsta);
    return "<p>Grundskolan tog <strong>" + talSv(b[String(sista)].andel, 2) +
      "&nbsp;%</strong> av BNP år " + esc(sista) + ", mot " +
      talSv(b[String(forsta)].andel, 2) + "&nbsp;% år " + esc(forsta) +
      ". Lägst var andelen " + esc(lagst) + " (" +
      talSv(b[String(lagst)].andel, 2) + "&nbsp;%) och högst " + esc(hogst) +
      " (" + talSv(b[String(hogst)].andel, 2) + "&nbsp;%). Den nationella " +
      "nivån har alltså inte legat stilla under perioden.</p>";
  }

  function ritaBnp() {
    var b = L.data.andelAvBnp;
    var ar = bnpAr(b);
    if (!ar.length) { el("sektion-bnp").hidden = true; return; }
    ritaBnpdiagram(b, ar);
    el("kalla-bnp").textContent =
      "Källor: " + L.data.kalla + " (kostnaden) och " + L.data.bnpKalla +
      ". Kostnad per invånare gånger folkmängd, delat med BNP – allt i " +
      "löpande priser, samma år. Y-axeln börjar inte vid noll.";
    K.sattDataNot("not-bnp", luckornot(ar));
    el("slutsats-bnp").innerHTML = bnpslutsats(b, ar);
    arstabell("tabell-bnp", ["Kronor per invånare", "Totalt (mnkr)", "Andel av BNP"], ar,
      function (a) {
        var r = b[String(a)];
        return [talSv(r.perInvanare), talSv(r.totalMnkr), talSv(r.andel, 2) + "&nbsp;%"];
      });
  }

  S.ritaBnp = ritaBnp;
  S.bnpAr = bnpAr;
  S.luckornot = luckornot;
})();
