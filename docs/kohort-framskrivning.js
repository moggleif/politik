/* Kohortframskrivningen på 16–19-årssidan — framskrivningen mot
   kommunens senaste prognos. Alla kohort-filer delar hjälparna genom
   window.KOHORTSIDA. */
(function () {
  "use strict";

  var K = window.KIS;
  var FARG = K.FARG;
  var el = K.el;
  var talSv = K.talSv;
  var esc = K.esc;
  var S = window.KOHORTSIDA;
  var ENHET = S.ENHET;
  var arsserie = S.arsserie;
  var kohortDataset = S.kohortDataset;
  var linjeSkalor = S.linjeSkalor;

  function senastePrognos(data) {
    return data.prognoser.filter(function (p) {
      return p.prognosAr === data.kohort.senastePrognosAr;
    })[0];
  }

  function kohortSerier(data, ar, senaste) {
    var dataset = [K.utfallDataset(data, ar)];
    if (senaste) {
      dataset.push({
        label: "Kommunens prognos " + senaste.prognosAr,
        data: arsserie(senaste.prognos, ar),
        borderColor: FARG.bla,
        backgroundColor: FARG.bla,
        borderWidth: 2,
        borderDash: [7, 4],
        pointStyle: "rect",
        pointRadius: 3,
        pointHoverRadius: 6,
        spanGaps: false,
        tension: 0.1
      });
    }
    dataset.push(kohortDataset(data, ar, 3));
    return dataset;
  }

  function kohortPekruta() {
    return {
      callbacks: {
        title: function (it) { return "År " + it[0].label; },
        label: function (it) {
          return it.dataset.label + ": " +
            (it.parsed.y === null ? "–"
              : talSv(it.parsed.y) + " " + ENHET);
        }
      }
    };
  }

  function ritaKohort(data, ar, senaste) {
    var ctx = el("diagram-kohort");
    ctx.parentElement.style.height = "420px";
    new Chart(ctx, {
      type: "line",
      data: { labels: ar.map(String), datasets: kohortSerier(data, ar, senaste) },
      options: {
        maintainAspectRatio: false,
        responsive: true,
        interaction: { mode: "index", intersect: false },
        plugins: {
          legend: { display: true, position: "bottom",
                    labels: { boxWidth: 22, usePointStyle: true } },
          tooltip: kohortPekruta()
        },
        scales: linjeSkalor()
      }
    });
  }

  function kohortKalla(k) {
    return "Orange linje: SCB:s folkmängd per enskild ålder den 31 december " +
      k.basAr + ", framskriven ett år i taget. Sista året som går att " +
      "skriva fram är " + k.sistaAr + " – då är det " + k.basAr +
      " års nyfödda som fyller " + k.aldrar[1] + ".";
  }

  /* Riktningen på felet kan skifta med horisonten (så i Kungsbacka) och
     får därför inte sammanfattas till ett håll. Båda tecknen läses ur
     datat, och om de är lika sägs det i stället. Varför de
     skiftar går inte att läsa ur samma tal: felet är nettoförändringen
     i kohorterna, och datat delar inte upp den i flyttning, dödlighet
     och folkbokföringsändringar. */
  function riktning(r) {
    return K.riktning(r.medelPct, 1, {
      upp: "för högt", ner: "för lågt", noll: "varken för högt eller för lågt"
    }) + " (" +
      K.medTecken(r.medelPct, 1) + " %)";
  }

  function riktningarna(kort, langt) {
    return ((kort.medelPct > 0) !== (langt.medelPct > 0)
      ? "Riktningen skiftar: ett år framåt har den legat "
      : "Riktningen är densamma på båda sikterna: ett år framåt har den legat ") +
      riktning(kort) + ", " + esc(langt.avstand) + " år framåt " + riktning(langt) +
      (langt.medelPct < 0
        ? " – på den sikten har nettoförändringen i kohorterna varit " +
          "positiv, alltså lagt till fler än framskrivningen räknar med, " +
          "så den har <em>historiskt tenderat att underskatta</em> " +
          "utfallet. Det är ingen undre gräns för framtiden: blir " +
          "nettoförändringen negativ kan utfallet lika gärna hamna under."
        : ".");
  }

  /* Vad framskrivningen medvetet utelämnar, med siffror på hur mycket
     det historiskt har betytt. */
  function kohortNot(k) {
    var kort = k.traffsakerhet[0];
    var langt = k.traffsakerhet[k.traffsakerhet.length - 1];
    return "Framskrivningen räknar <strong>varken in- eller utflyttning</strong> " +
      "och ingen dödlighet. Den säger hur många som skulle bli " +
      esc(k.aldrar[0]) + "–" + esc(k.aldrar[1]) + " år om kohorterna vore " +
      "oförändrade. Historiskt " +
      "har den missat med i snitt " + talSv(kort.medelAbsPct, 1) + " % ett år " +
      "framåt och " + talSv(langt.medelAbsPct, 1) + " % " + esc(langt.avstand) +
      " år framåt. " + riktningarna(kort, langt);
  }

  S.senastePrognos = senastePrognos;
  S.ritaKohort = ritaKohort;
  S.kohortKalla = kohortKalla;
  S.kohortNot = kohortNot;
})();
