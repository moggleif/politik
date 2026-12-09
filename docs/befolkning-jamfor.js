/* Barn och unga 0–15 år — 3. förändringen år för år och 4. jämförelsen
   som index. */
(function () {
  "use strict";

  var K = window.KIS;
  var S = window.BEFSIDA;
  var FARG = K.FARG;
  var el = K.el;
  var talSv = K.talSv;
  var esc = K.esc;
  var cell = S.cell;

  /* ---------- 3. Förändring år för år ---------- */

  function forandringOptions() {
    var opt = K.arsOptions({ ytitel: "Förändring mot föregående år (personer)", etikett: function (it) {
      var v = it.parsed.y;
      return K.medTecken(v) + " personer";
    }, legend: false });
    opt.scales.y.grid.color = function (c) {
      return c.tick.value === 0 ? FARG.baseline : FARG.grid;
    };
    return opt;
  }

  /* Tvåpolig skala: ökning och minskning är motsatta tillstånd, inte
     två kategorier. Neutral nolllinje däremellan. */
  function forandringsStaplar(varden) {
    return {
      label: "Förändring",
      data: varden,
      backgroundColor: varden.map(function (v) {
        return v >= 0 ? FARG.bla : FARG.rod;
      }),
      borderWidth: 0,
      borderRadius: 4,
      borderSkipped: false
    };
  }

  function forandringSlutsats(varden) {
    var minskande = varden.filter(function (v) { return v < 0; }).length;
    return "<p>Av " + varden.length + " år med ett föregående år att jämföra med var " +
      "antalet 0&ndash;15-åringar lägre än året innan under <strong>" +
      minskande + "</strong> av dem.</p>";
  }

  function ritaForandring(data) {
    var s = S.hittaSerie(data, S.HUVUD);
    /* Första året saknar föregående år att jämföras med. */
    var ar = data.ar.slice(1);
    var varden = ar.map(function (a) { return cell(s, a, "forandring"); });
    S.ritaDiagram("diagram-forandring", { typ: "bar", ar: ar, opt: forandringOptions(), hojd: 360,
      serier: [forandringsStaplar(varden)] });
    el("kalla-forandring").textContent =
      "Källa: SCB. Blå stapel = fler barn och unga än året innan, röd = färre.";
    el("slutsats-forandring").innerHTML = forandringSlutsats(varden);
    S.tabell("tabell-forandring", ["Förändring"], ar, function (a, i) {
      return "<td>" + K.medTecken(varden[i]) + "</td>";
    });
  }

  /* ---------- 4. Jämförelse, index ---------- */

  function indexOptions(ar) {
    var opt = K.arsOptions({ ytitel: "Index, " + ar[0] + " = 100", etikett: function (it) {
      return it.dataset.label + ": " + talSv(it.parsed.y, 1);
    }, legend: false });
    opt.plugins.legend.display = true;
    opt.scales.y.beginAtZero = false;
    return opt;
  }

  function indexSerier(data) {
    var streck = { "0-15": [], "total": [2, 3] };
    streck[S.JAMFOR] = [7, 4];
    return data.serier.map(function (s) {
      return K.linjeSerie(s.etikett, S.SERIEFARG[s.nyckel],
        data.ar.map(function (a) { return cell(s, a, "index"); }), streck[s.nyckel]);
    });
  }

  function indexSlutsats(data) {
    var a15 = S.hittaSerie(data, S.HUVUD), tot = S.hittaSerie(data, "total");
    return "<p>Med år " + esc(data.ar[0]) + " satt till 100 låg hela folkmängden på index <strong>" +
      talSv(cell(tot, tot.sistaAr, "index"), 1) + "</strong> (" + esc(tot.sistaAr) +
      ") och 0&ndash;15-åringarna på index <strong>" +
      talSv(cell(a15, a15.sistaAr, "index"), 1) + "</strong> (" +
      esc(a15.sistaAr) + ").</p>";
  }

  function ritaIndex(data) {
    var ar = data.ar;
    S.ritaDiagram("diagram-index", { ar: ar, opt: indexOptions(ar), hojd: 380, toning: true,
      serier: indexSerier(data) });
    el("kalla-index").textContent =
      "Källa: SCB. Varje serie är satt till 100 år " + ar[0] +
      ", så att grupper av olika storlek går att jämföra i samma bild.";
    el("slutsats-index").innerHTML = indexSlutsats(data);
    S.tabell("tabell-index", data.serier.map(function (s) { return esc(s.etikett); }), ar, function (a) {
      return data.serier.map(function (s) {
        return "<td>" + talSv(cell(s, a, "index"), 1) + "</td>";
      }).join("");
    });
  }

  S.forandringSlutsats = forandringSlutsats;
  S.indexSlutsats = indexSlutsats;
  S.ritaForandring = ritaForandring;
  S.ritaIndex = ritaIndex;
})();
