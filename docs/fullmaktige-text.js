/* Kommunfullmäktiges möten — Kort sagt och källorna. */
(function () {
  "use strict";

  var K = window.KIS;
  var S = window.FMSIDA;
  var el = K.el;
  var talSv = K.talSv;
  var esc = K.esc;
  var datumSv = K.datumSv;

  function summa(lista, falt) {
    return lista.reduce(function (s, a) { return s + a[falt]; }, 0);
  }

  function inspelat() {
    var moten = S.inspelade();
    return "<strong>" + esc(moten.length) + " möten</strong> från " +
      esc(datumSv(moten[0].datum)) + " till " + esc(datumSv(moten[moten.length - 1].datum)) +
      " har en inspelning som går att se, sammanlagt <strong>" +
      talSv(Math.round(summa(moten, "sekunder") / 3600)) + " timmar</strong>.";
  }

  function visningar() {
    var yt = S.paYoutube();
    if (!yt.length) return [];
    var v = S.visningarnasSpann(yt);
    return ["De " + esc(yt.length) + " mötena på YouTube har mellan <strong>" +
      talSv(v.minst) + " och " + talSv(v.flest) + "</strong> visningar var."];
  }

  function arenden() {
    var med = S.data.ar.filter(function (a) { return a.arenden !== null; });
    if (!med.length) return [];
    return ["Under " + esc(med[0].ar) +
      (med.length > 1 ? "–" + esc(med[med.length - 1].ar) : "") +
      " behandlades <strong>" + talSv(summa(med, "arenden")) +
      " ärenden</strong> med <strong>" + talSv(summa(med, "inlagg")) +
      " inlägg</strong>."];
  }

  function felLankade() {
    return S.data.anmarkningar.filter(function (a) { return a.slag === "kommunlank"; })
      .map(function (a) {
        return "Mötet " + esc(datumSv(a.datum)) + " saknar länkad inspelning: " +
          "kommunens länk leder till mötet " + esc(datumSv(a.lederTill)) + ".";
      });
  }

  function kortSagtPunkter() {
    return [inspelat()].concat(visningar(), arenden(), felLankade());
  }

  function visaKallor() {
    var data = S.data;
    el("lista-kallor").innerHTML = [
      K.kallpost({
        titel: "Kungsbacka kommun: Webbsändningar från kommunfullmäktige",
        detalj: "Länkarna till Screen9, år för år. Hämtat " + data.hamtad.kommunsidan + ".",
        lankar: [[data.kallor.kommunsida, "Kommunens sida"]]
      }),
      K.kallpost({
        titel: "Screen9 (QC Network): sändningarna 2024 och framåt",
        detalj: "Längd och kapitelmarkeringar ur varje sändning. Länk per möte i tabellen ovan.",
        lankar: []
      }),
      K.kallpost({
        titel: "YouTube: spellistan Kungsbacka kommunfullmäktige, 2022–2024",
        detalj: "Längd, visningar och sändningsdatum för varje video. Hämtat " +
          data.hamtad.youtube + ".",
        lankar: [[data.kallor.spellista, "Spellistan på YouTube"]]
      })
    ].join("");
  }

  S.kortSagtPunkter = kortSagtPunkter;
  S.visaKallor = visaKallor;
})();
