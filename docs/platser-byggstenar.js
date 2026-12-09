/* Platser på gymnasieprogrammen — diagrammen och tabellen som båda måtten
   delar. Alla platser-filer delar läget och hjälparna genom
   window.PLATSSIDA. */
(function () {
  "use strict";

  var K = window.KIS;
  var FARG = K.FARG;
  var serieStil = K.serieStil;
  var el = K.el;
  var talSv = K.talSv;
  var esc = K.esc;
  var rita = K.rita;
  var S = window.PLATSSIDA;
  var lasaret = S.lasaret;
  var programmen = S.programmen;

  /* ---------- Delade byggstenar ----------

     Sidan ritar samma två bilder två gånger, en gång per mått. Det som
     skiljer platserna från eleverna är rubriken på axeln och ordet i
     pekrutan – inte strukturen. Den ligger här, så att en ändring av
     bilden slår igenom på båda måtten. */

  /* Seriens sista kända värde, till sorteringen. Teckenförklaringen ska
     stå i samma ordning som linjerna ligger i diagrammets högerkant. */
  function sistaVardet(s) {
    for (var i = s.varden.length - 1; i >= 0; i--) {
      if (s.varden[i] !== null) return s.varden[i];
    }
    return -1;
  }

  /* Serier ur programlistan: `tal` plockar årets värde ur ett program,
     `extra` hänger på det som bara ena måttet har. Serier utan ett enda
     värde tas bort – ett program som aldrig funnits hör inte i bilden. */
  function programSerier(ar, tal, extra) {
    return programmen().map(function (p) {
      var serie = {
        etikett: p.namn,
        varden: ar.map(function (a) { return tal(p, String(a)); })
      };
      if (extra) extra(serie, p, ar);
      return serie;
    }).filter(function (s) {
      return s.varden.some(function (v) { return v !== null; });
    });
  }

  var lasarsrubrik = function (it) { return "Läsår " + lasaret(it[0].label); };

  /* Diagrammens stomme: pekrutans rubrik är läsåret, raderna skickas in. */
  function stomme(inst, extra) {
    var options = K.diagramStomme({
      pekar: extra.pekar,
      legend: extra.legend,
      tooltip: { title: lasarsrubrik, label: inst.etikett }
    });
    options.scales = {
      x: K.kategoriAxel({ ticks: { maxRotation: 0, autoSkipPadding: 8 } }),
      y: K.mattAxel({
        titel: inst.ytitel,
        franNoll: true,
        ticks: { callback: function (v) { return talSv(v); } }
      })
    };
    options.scales.y.border = { color: FARG.baseline };
    return options;
  }

  function programSerie(s, i) {
    var stil = serieStil(i);
    return {
      label: s.etikett,
      data: s.varden,
      skola: s.skola,
      varavIMV: s.varavIMV,
      borderColor: stil.farg,
      backgroundColor: stil.farg,
      borderDash: stil.streck,
      pointStyle: stil.punkt,
      borderWidth: 2.5,
      pointRadius: 3.5,
      pointHoverRadius: 7,
      spanGaps: false,
      tension: 0.1
    };
  }

  /* En linje per program. Axelns baslinje och luften ovanför toppen är
     sidans två avsteg från den gemensamma måttaxeln, och står därför
     utskrivna här i stället för att gömmas i en flagga. */
  function programDiagram(id, inst) {
    var rader = inst.rader.slice().sort(function (a, b) {
      return sistaVardet(b) - sistaVardet(a);
    });
    var options = stomme(inst, { pekar: "nearest",
      legend: { display: true, position: "bottom", labels: { boxWidth: 40 } } });
    options.scales.y.grace = "8%";
    var konf = {
      type: "line",
      data: { labels: inst.ar.map(String), datasets: rader.map(programSerie) },
      options: options
    };
    if (inst.markeringar) konf.plugins = [K.regimmarkering(inst.markeringar)];

    rita(id, konf, Math.max(440, 320 + rader.length * 14));
    if (rader.length >= 3) K.aktiveraToning(K.diagramFor(id));
    return rader;
  }

  /* En stapel per läsår: summan av det måttet. */
  function stapelDiagram(id, inst) {
    rita(id, {
      type: "bar",
      plugins: inst.markeringar ? [K.regimmarkering(inst.markeringar)] : [],
      data: {
        labels: inst.ar.map(String),
        datasets: [{
          label: inst.etikettSerie,
          data: inst.varden,
          backgroundColor: serieStil(0).farg,
          borderColor: serieStil(0).farg,
          borderWidth: 1
        }]
      },
      options: stomme(inst, { legend: { display: false } })
    }, 380);
  }

  /* Tabell med ett läsår per kolumn. `cell` ger textinnehållet, redan
     escapat eller redan ett tal; tomma år blir tankstreck. */
  function arsTabell(id, inst) {
    var t = "<caption>" + inst.rubrik + "</caption><thead><tr>";
    inst.kolumner.forEach(function (k) {
      t += "<th scope=\"col\">" + esc(k) + "</th>";
    });
    inst.ar.forEach(function (a) {
      t += "<th scope=\"col\">" + esc(lasaret(a)) + "</th>";
    });
    t += "</tr></thead><tbody>";
    inst.rader.forEach(function (rad) {
      t += "<tr>";
      rad.celler.forEach(function (c) { t += "<td>" + esc(c) + "</td>"; });
      inst.ar.forEach(function (a) {
        var v = rad.tal(String(a));
        t += "<td>" + (v === null || v === undefined ? "–" : talSv(v)) + "</td>";
      });
      t += "</tr>";
    });
    t += "</tbody>";
    if (inst.summa) {
      t += "<tfoot><tr><th scope=\"row\">Summa</th>";
      for (var i = 1; i < inst.kolumner.length; i++) t += "<td></td>";
      inst.ar.forEach(function (a) {
        var v = inst.summa(String(a));
        t += "<td>" + (v === null ? "–" : talSv(v)) + "</td>";
      });
      t += "</tr></tfoot>";
    }
    el(id).innerHTML = t;
  }

  S.programSerier = programSerier;
  S.programDiagram = programDiagram;
  S.stapelDiagram = stapelDiagram;
  S.arsTabell = arsTabell;
})();
