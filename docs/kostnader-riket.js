/* Kostnad per elev i grundskolan — avsnitt 2 och 3, Kungsbacka mot riket
   och utvecklingen från ett gemensamt basår. Alla kostnader-filer delar
   läget och hjälparna genom window.KOSTNADSSIDA. */
(function () {
  "use strict";

  var K = window.KIS;
  var el = K.el;
  var talSv = K.talSv;
  var esc = K.esc;
  var visa = K.visaTal;
  var S = window.KOSTNADSSIDA;
  var L = S.lage;
  var KUNGSBACKA = S.KUNGSBACKA;
  var RIKET = S.RIKET;
  var mattet = S.mattet;
  var omrade = S.omrade;
  var cell = S.cell;
  var aren = S.aren;
  var kronor = S.kronor;
  var kbRiSerier = S.kbRiSerier;
  var procentEllerStreck = S.procentEllerStreck;

  /* ---------- 2. Kungsbacka mot riket ---------- */

  var riketEtikett = function (it) {
    return it.dataset.label + ": " + kronor(it.parsed.y);
  };

  function ritaRiketdiagram(ar, kb, ri) {
    var opt = K.arsOptions({ ytitel: "Kronor per elev, " + L.data.prisniva + " års prisnivå",
      etikett: riketEtikett });
    opt.scales.y.beginAtZero = true;
    K.ritaArslinjer("diagram-riket",
      { ar: ar, serier: kbRiSerier(ar, kb, ri, "fast"), opt: opt, hojd: 380 });
  }

  /* Åren där Kungsbacka går att jämföra med riket. */
  function jamforbaraAr(ar, kb) {
    return ar.filter(function (a) { return cell(kb, a, "motRiket") !== null; });
  }

  function riketslutsats(ar, kb, ri) {
    var jamfor = jamforbaraAr(ar, kb);
    var sistaJamfor = jamfor[jamfor.length - 1];
    var diff = cell(kb, sistaJamfor, "motRiket");
    var under = jamfor.filter(function (a) {
      return cell(kb, a, "motRiket") < 0;
    }).length;
    return "<p>År " + esc(sistaJamfor) + " låg Kungsbacka <strong>" +
      talSv(Math.abs(diff), 1) + "&nbsp;%</strong> " +
      K.riktning(diff, 1, { upp: "över", ner: "under", noll: "från" }) + " riket: " +
      kronor(cell(kb, sistaJamfor, "fast")) + " mot " +
      kronor(cell(ri, sistaJamfor, "fast")) + " per elev. Av de " +
      jamfor.length + " år som går att jämföra låg Kungsbacka under " +
      "riket under <strong>" + under + "</strong> av dem.</p>";
  }

  function ritaRiket() {
    var post = mattet();
    var kb = omrade(post, KUNGSBACKA), ri = omrade(post, RIKET);
    var ar = aren(kb);
    ritaRiketdiagram(ar, kb, ri);
    el("kalla-riket").textContent = ri
      ? "Källa: " + L.data.kalla + ". Rikets serie börjar " + ri.forstaAr +
        "; Kungsbackas " + kb.forstaAr + "."
      : "Källa: " + L.data.kalla + ". Riket saknas för det här måttet.";
    el("slutsats-riket").innerHTML = ri ? riketslutsats(ar, kb, ri) : "";
    K.arstabell("tabell-riket",
      ["Kungsbacka (kr)", "Riket (kr)", "Kungsbacka mot riket"], ar, function (a) {
        return [visa(cell(kb, a, "fast")), ri ? visa(cell(ri, a, "fast")) : "&ndash;",
          procentEllerStreck(cell(kb, a, "motRiket"))];
      });
  }

  /* ---------- 3. Utvecklingen, gemensamt basår ---------- */

  var indexEtikett = function (it) {
    return it.dataset.label + ": " + talSv(it.parsed.y, 1);
  };

  function ritaIndexdiagram(ar, kb, ri, bas) {
    var opt = K.arsOptions({ ytitel: "Index, " + bas + " = 100", etikett: indexEtikett });
    /* Skalan börjar inte vid noll: rörelsen ligger i ett smalt band
       kring 100, och en nollskalad axel trycker ihop den till en rak
       linje. Att skalan är beskuren står i bildtexten. */
    opt.scales.y.beginAtZero = false;
    opt.scales.y.ticks.callback = function (v) { return talSv(v, 0); };
    K.ritaArslinjer("diagram-index",
      { ar: ar, serier: kbRiSerier(ar, kb, ri, "index"), opt: opt, hojd: 380 });
  }

  function jamfordOkning(kbSist, riSist) {
    if (kbSist > riSist) return "mer";
    return kbSist < riSist ? "mindre" : "lika mycket";
  }

  function indexslutsats(kb, ri, bas) {
    var kbSist = cell(kb, kb.sistaAr, "index");
    var riSist = ri ? cell(ri, ri.sistaAr, "index") : null;
    var borjan = "<p>Med år " + esc(bas) + " satt till 100 låg Kungsbacka på index " +
      "<strong>" + talSv(kbSist, 1) + "</strong> år " + esc(kb.sistaAr);
    if (riSist === null) return borjan + ".</p>";
    return borjan + " och riket på <strong>" + talSv(riSist, 1) + "</strong>. Kostnaden " +
      "per elev har alltså stigit " + jamfordOkning(kbSist, riSist) +
      " i Kungsbacka än i riket sedan " + esc(bas) +
      ", räknat i fasta priser.</p>";
  }

  function ritaIndex() {
    var post = mattet();
    var kb = omrade(post, KUNGSBACKA), ri = omrade(post, RIKET);
    var bas = post.indexBasAr;
    var ar = aren(kb);
    ritaIndexdiagram(ar, kb, ri, bas);
    el("kalla-index").textContent =
      "Källa: " + L.data.kalla + ". Båda serierna satta till 100 år " + bas +
      ", räknat på fasta priser. Y-axeln börjar inte vid noll.";
    el("slutsats-index").innerHTML = indexslutsats(kb, ri, bas);
    K.arstabell("tabell-index", ["Kungsbacka", "Riket"], ar, function (a) {
      return [visa(cell(kb, a, "index"), 1), ri ? visa(cell(ri, a, "index"), 1) : "&ndash;"];
    });
  }

  S.ritaRiket = ritaRiket;
  S.ritaIndex = ritaIndex;
  S.jamforbaraAr = jamforbaraAr;
})();
