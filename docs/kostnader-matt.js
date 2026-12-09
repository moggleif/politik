/* Kostnad per elev i grundskolan — måttväljaren. Alla kostnader-filer
   delar läget och hjälparna genom window.KOSTNADSSIDA. */
(function () {
  "use strict";

  var K = window.KIS;
  var el = K.el;
  var esc = K.esc;
  var S = window.KOSTNADSSIDA;
  var L = S.lage;
  var KUNGSBACKA = S.KUNGSBACKA;
  var RIKET = S.RIKET;
  var mattet = S.mattet;
  var omrade = S.omrade;
  var ritaFast = S.ritaFast;
  var ritaRiket = S.ritaRiket;
  var ritaIndex = S.ritaIndex;
  var ritaForandring = S.ritaForandring;

  /* ---------- Måttväljaren ---------- */

  function fyllValjare() {
    var v = el("matt-valjare");
    var etiketter = {};
    L.data.kostnadPerElev.forEach(function (m) { etiketter[m.nyckel] = m.etikett; });
    K.fyllValjare(v, L.data.kostnadPerElev.map(function (m) { return m.nyckel; }),
      function (n) { return etiketter[n]; });
    /* Kommunens egna skolor är förvalt: det är den serie som går längst
       tillbaka för båda områdena och den enda som går att bryta ned. */
    v.value = "kommunal";
  }

  function beskrivMatt() {
    var lista = el("lista-matt");
    lista.innerHTML = L.data.kostnadPerElev.map(function (m) {
      var kb = omrade(m, KUNGSBACKA), ri = omrade(m, RIKET);
      return "<li><strong>" + esc(m.etikett) + "</strong> &ndash; " +
        esc(m.definition) + " Kungsbacka " +
        (kb ? esc(kb.forstaAr) + "&ndash;" + esc(kb.sistaAr) : "saknas") +
        ", riket " + (ri ? esc(ri.forstaAr) + "&ndash;" + esc(ri.sistaAr) : "saknas") +
        ". (Kolada " + esc(m.kolada) + ".)</li>";
    }).join("");
  }

  function ritaOm() {
    ritaFast();
    ritaRiket();
    ritaIndex();
    ritaForandring();
    notOmMattet();
  }

  function notOmMattet() {
    var post = mattet();
    var ri = omrade(post, RIKET);
    var kb = omrade(post, KUNGSBACKA);
    if (!ri || !kb || ri.forstaAr <= kb.forstaAr) {
      K.sattDataNot("not-matt", "");
      return;
    }
    K.sattDataNot("not-matt",
      "Riket redovisas för det här måttet först från " + esc(ri.forstaAr) +
      ", medan Kungsbacka finns från " + esc(kb.forstaAr) +
      ". Åren dessförinnan går alltså inte att jämföra mot riket.");
  }

  S.fyllValjare = fyllValjare;
  S.beskrivMatt = beskrivMatt;
  S.ritaOm = ritaOm;
})();
