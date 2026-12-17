/* Kursbetygen i gymnasiet — avsnitt 4, samma årskull i nian: kursens
   resultat bredvid andelen A–E i motsvarande ämne tre läsår tidigare. */
(function () {
  "use strict";

  var K = window.KIS;
  var el = K.el;
  var esc = K.esc;
  var S = window.KURSSIDA;
  var L = S.lage;

  function nianAr(a) { return a - L.data.forskjutning; }

  function nianLasar(a) {
    var n = nianAr(a);
    return L.data.lasarNian[String(n)] || (n - 1) + "/" + String(n).slice(2);
  }

  function nianVarde(amne, a) {
    var v = (L.data.nian[amne] || {})[String(nianAr(a))];
    return v === undefined ? null : v;
  }

  function lank(k) {
    if (!k.nian) {
      return K.esc(k.namn) + " har inget motsvarande ämne i nian, så tabellen visar " +
        "bara gymnasiets tal.";
    }
    return "Ämnet i nian är " + esc(k.nian) + ". Hela serien finns på sidan " +
      "<a href=\"amnesbetyg.html?amne=" + encodeURIComponent(K.slug(k.nian)) +
      "\">Betyg per ämne i nian</a>.";
  }

  function ritaNian() {
    var k = S.kurs(el("kurs-valjare").value);
    var yrkes = S.program("Yrkesprogram");
    var hogsk = S.program("Högskoleförberedande program");
    var lasar = L.data.ar.map(S.lasar);
    el("nian-lank").innerHTML = lank(k);
    K.arstabell("tabell-nian", ["Gick ut nian", "Nian: andel A–E i " + esc(k.nian || "–"),
      esc(k.namn) + ", yrkesprogram", esc(k.namn) + ", högskoleförberedande"], lasar, function (t) {
      var a = L.data.ar[lasar.indexOf(t)];
      return [esc(nianLasar(a)), K.visaTal(k.nian ? nianVarde(k.nian, a) : null, 1),
        S.andelCell(yrkes, a, k.id), S.andelCell(hogsk, a, k.id)];
    });
    el("kalla-nian").textContent = "Källa: Skolverket. Nian: alla skolor i Kungsbacka, " +
      "andel med betyget A–E i ämnet. Gymnasiet: kommunens egna skolor, andel med minst E.";
  }

  S.ritaNian = ritaNian;
})();
