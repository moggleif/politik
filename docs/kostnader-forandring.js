/* Kostnad per elev i grundskolan — avsnitt 4, förändringen år för år.
   Alla kostnader-filer delar läget och hjälparna genom
   window.KOSTNADSSIDA. */
(function () {
  "use strict";

  var K = window.KIS;
  var FARG = K.FARG;
  var el = K.el;
  var talSv = K.talSv;
  var esc = K.esc;
  var S = window.KOSTNADSSIDA;
  var L = S.lage;
  var KUNGSBACKA = S.KUNGSBACKA;
  var RIKET = S.RIKET;
  var FARG_OMRADE = S.FARG_OMRADE;
  var mattet = S.mattet;
  var omradesnamn = S.omradesnamn;
  var omrade = S.omrade;
  var cell = S.cell;
  var aren = S.aren;
  var procentEllerStreck = S.procentEllerStreck;

  /* ---------- 4. Förändring år för år ---------- */

  /* Första året i varje serie saknar föregående år att jämföras med. */
  function forandringsar(kb) {
    return aren(kb).filter(function (a) {
      return cell(kb, a, "forandring") !== null;
    });
  }

  var forandringEtikett = function (it) {
    var v = it.parsed.y;
    return it.dataset.label + ": " + K.medTecken(v, 1) + " %";
  };

  function forandringOptions() {
    var opt = K.arsOptions({ ytitel: "Förändring mot föregående år (%)",
      etikett: forandringEtikett });
    opt.scales.y.grid.color = function (c) {
      return c.tick.value === 0 ? FARG.baseline : FARG.grid;
    };
    opt.scales.y.ticks.callback = function (v) { return talSv(v, 1) + " %"; };
    return opt;
  }

  function kommunstaplar(varden) {
    return {
      label: omradesnamn(KUNGSBACKA),
      data: varden,
      /* Tvåpolig skala: dyrare och billigare är motsatta tillstånd, inte
         två kategorier. Neutral nollinje däremellan. */
      backgroundColor: varden.map(function (v) {
        return v >= 0 ? FARG.bla : FARG.rod;
      }),
      borderWidth: 0,
      borderRadius: 4,
      borderSkipped: false,
      order: 2
    };
  }

  function riketslinje(ar, ri) {
    return {
      label: omradesnamn(RIKET),
      type: "line",
      data: ar.map(function (a) { return cell(ri, a, "forandring"); }),
      borderColor: FARG_OMRADE[RIKET],
      backgroundColor: FARG_OMRADE[RIKET],
      borderWidth: 2,
      borderDash: [7, 4],
      pointRadius: 0,
      pointHoverRadius: 5,
      spanGaps: false,
      order: 1
    };
  }

  function ritaForandringsdiagram(ar, varden, ri) {
    var dataset = [kommunstaplar(varden)];
    if (ri) dataset.push(riketslinje(ar, ri));
    K.rita("diagram-forandring", {
      type: "bar",
      data: { labels: ar.map(String), datasets: dataset },
      options: forandringOptions()
    }, 360);
  }

  function forandringsslutsats(ar, varden) {
    var lagre = varden.filter(function (v) { return v < 0; }).length;
    var storst = varden.indexOf(Math.max.apply(null, varden));
    return "<p>Av " + varden.length + " år med ett föregående år att jämföra " +
      "med var kostnaden per elev lägre än året innan under <strong>" +
      lagre + "</strong> av dem, räknat i fasta priser. Den största " +
      "ökningen kom " + esc(ar[storst]) + " (<strong>" +
      K.medTecken(varden[storst], 1) + "&nbsp;%</strong>).</p>";
  }

  function ritaForandring() {
    var post = mattet();
    var kb = omrade(post, KUNGSBACKA), ri = omrade(post, RIKET);
    var ar = forandringsar(kb);
    var varden = ar.map(function (a) { return cell(kb, a, "forandring"); });
    ritaForandringsdiagram(ar, varden, ri);
    el("kalla-forandring").textContent =
      "Källa: " + L.data.kalla + ". Blå stapel = dyrare per elev än året " +
      "innan i fasta priser, röd = billigare.";
    el("slutsats-forandring").innerHTML = forandringsslutsats(ar, varden);
    K.arstabell("tabell-forandring", ["Kungsbacka", "Riket"], ar, function (a) {
      return [K.medTecken(cell(kb, a, "forandring"), 1) + "&nbsp;%",
        procentEllerStreck(ri ? cell(ri, a, "forandring") : null)];
    });
  }

  S.ritaForandring = ritaForandring;
  S.forandringsar = forandringsar;
  S.forandringsslutsats = forandringsslutsats;
})();
