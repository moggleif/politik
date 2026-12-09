/* Barn och unga 0–15 år — 1. utvecklingen i antal och 2. andelen av
   folkmängden. */
(function () {
  "use strict";

  var K = window.KIS;
  var S = window.BEFSIDA;
  var el = K.el;
  var talSv = K.talSv;
  var esc = K.esc;
  var linjeSerie = K.linjeSerie;
  var cell = S.cell;

  /* ---------- 1. Utvecklingen i antal ---------- */

  /* Antalet rör sig i ett smalt band högt över noll; en nollskalad
     axel skulle trycka ihop hela rörelsen till en rak linje. Axeln
     börjar därför vid närmaste tusental under lägsta värdet, och det
     står i bildtexten att skalan är beskuren. */
  function antalOptions(s) {
    var opt = K.arsOptions({ ytitel: "Antal barn och unga 0–15 år", etikett: function (it) {
      return talSv(it.parsed.y) + " personer";
    }, legend: false });
    opt.scales.y.beginAtZero = false;
    opt.scales.y.suggestedMin = Math.floor(s.lagsta / 1000) * 1000;
    return opt;
  }

  function antalSlutsats(s) {
    return "<p>Antalet barn och unga 0&ndash;15 år var som störst <strong>" +
      esc(s.hogstaAr) + "</strong> (" + talSv(s.hogsta) + " personer) och har sedan dess " +
      "minskat med <strong>" + talSv(s.hogsta - s.sista) + "</strong> personer, till " +
      talSv(s.sista) + " år " + esc(s.sistaAr) + ".</p>";
  }

  function antalRad(s) {
    return function (a) {
      var f = cell(s, a, "forandring");
      return "<td>" + talSv(cell(s, a, "antal")) +
        "</td><td>" + (f === null ? "&ndash;" : K.medTecken(f)) +
        "</td><td>" + talSv(cell(s, a, "andel"), 1) + "&nbsp;%</td>";
    };
  }

  function ritaAntal(data) {
    var s = S.hittaSerie(data, S.HUVUD);
    S.ritaDiagram("diagram-antal", { ar: data.ar, opt: antalOptions(s), hojd: 380,
      serier: [linjeSerie("0–15 år", S.SERIEFARG[S.HUVUD],
        data.ar.map(function (a) { return cell(s, a, "antal"); }))] });
    el("kalla-antal").textContent =
      "Källa: SCB, folkmängd 31 december. Y-axeln börjar inte vid noll.";
    el("slutsats-antal").innerHTML = antalSlutsats(s);
    S.tabell("tabell-antal", ["Antal 0&ndash;15 år", "Förändring", "Andel av folkmängden"],
      data.ar, antalRad(s));
  }

  /* ---------- 2. Andel av folkmängden ---------- */

  function andelOptions() {
    var opt = K.arsOptions({ ytitel: "Andel av folkmängden (%)", etikett: function (it) {
      return it.dataset.label + ": " + talSv(it.parsed.y, 1) + " %";
    }, legend: false });
    opt.plugins.legend.display = true;
    opt.scales.y.beginAtZero = false;
    return opt;
  }

  function andelSerie(s, ar, streck) {
    return linjeSerie(s.etikett, S.SERIEFARG[s.nyckel],
      ar.map(function (x) { return cell(s, x, "andel"); }), streck);
  }

  function andelSlutsats(data, a15, a19) {
    var forsta = data.ar[0];
    return "<p>Andelen 0&ndash;15-åringar har gått från <strong>" + talSv(cell(a15, forsta, "andel"), 1) +
      "&nbsp;%</strong> år " + esc(forsta) + " till <strong>" + talSv(cell(a15, a15.sistaAr, "andel"), 1) +
      "&nbsp;%</strong> år " + esc(a15.sistaAr) + ". För " + esc(S.aringar(a19)) + " " +
      "gick andelen från " + talSv(cell(a19, forsta, "andel"), 1) +
      "&nbsp;% till " + talSv(cell(a19, a19.sistaAr, "andel"), 1) +
      "&nbsp;% under samma år.</p>";
  }

  function ritaAndel(data) {
    var a15 = S.hittaSerie(data, S.HUVUD), a19 = S.hittaSerie(data, S.JAMFOR);
    S.ritaDiagram("diagram-andel", { ar: data.ar, opt: andelOptions(), hojd: 380, toning: true,
      serier: [andelSerie(a15, data.ar), andelSerie(a19, data.ar, [7, 4])] });
    el("kalla-andel").textContent =
      "Källa: SCB. Andelen är gruppens storlek delad med hela folkmängden samma år.";
    el("slutsats-andel").innerHTML = andelSlutsats(data, a15, a19);
    S.tabell("tabell-andel", [esc(a15.etikett), esc(a19.etikett)], data.ar, function (a) {
      return "<td>" + talSv(cell(a15, a, "andel"), 1) + "&nbsp;%</td><td>" +
        talSv(cell(a19, a, "andel"), 1) + "&nbsp;%</td>";
    });
  }

  S.antalSlutsats = antalSlutsats;
  S.andelSlutsats = andelSlutsats;
  S.ritaAntal = ritaAntal;
  S.ritaAndel = ritaAndel;
})();
