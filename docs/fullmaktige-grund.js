/* Kommunfullmäktiges möten — det delade: sidans data, tid och datum och
   länkar. Läggs på window.FMSIDA och används av fullmaktige-moten.js,
   -langd.js, -visningar.js, -partier.js, -text.js och fullmaktige.js. */
(function () {
  "use strict";

  var K = window.KIS;
  var esc = K.esc;
  var sakerUrl = K.sakerUrl;

  var S = { data: null };

  /* Längd som "3 h 55 min", avrundad till hel minut. */
  function langd(sek) {
    if (sek === null || sek === undefined) return "&ndash;";
    var min = Math.round(sek / 60);
    var h = Math.floor(min / 60);
    return (h ? h + "\u00a0h " : "") + (min % 60) + "\u00a0min";
  }

  function tvaSiffror(n) { return (n < 10 ? "0" : "") + n; }

  /* Tidpunkt i inspelningen som "1:02:03". */
  function klocka(sek) {
    var h = Math.floor(sek / 3600), m = Math.floor(sek % 3600 / 60), s = sek % 60;
    return h + ":" + tvaSiffror(m) + ":" + tvaSiffror(s);
  }

  function timmar(sek) { return sek === null ? null : Math.round(sek / 36) / 100; }

  function lank(url, text) {
    var u = sakerUrl(url);
    return u ? '<a href="' + u + '">' + esc(text) + "</a>" : esc(text);
  }

  function inspelade() {
    return S.data.moten.filter(function (m) { return m.sekunder !== null; });
  }

  function motenMedArenden() {
    return S.data.moten.filter(function (m) {
      return m.screen9 && m.screen9.arenden;
    }).reverse();
  }

  function paYoutube() {
    return S.data.moten.filter(function (m) { return m.youtube; });
  }

  /* Kolumnrubrikerna som en thead-rad. */
  function huvud(rubriker) {
    return "<thead><tr>" + rubriker.map(function (r) {
      return "<th scope=\"col\">" + r + "</th>";
    }).join("") + "</tr></thead>";
  }

  /* Diagrammets axlar: kategorier på x, ett mått från noll på y. */
  function axlar(ytitel) {
    return {
      x: K.kategoriAxel({ ticks: { maxRotation: 0, autoSkipPadding: 16 } }),
      y: K.mattAxel({ titel: ytitel, franNoll: true })
    };
  }

  S.langd = langd;
  S.klocka = klocka;
  S.timmar = timmar;
  S.lank = lank;
  S.inspelade = inspelade;
  S.motenMedArenden = motenMedArenden;
  S.paYoutube = paYoutube;
  S.huvud = huvud;
  S.axlar = axlar;
  window.FMSIDA = S;
})();
