/* Elevenkäter i Kungsbackas skolor — en skola över tid. Alla enkater-
   filer delar läget och hjälparna genom window.ENKATSIDA. */
(function () {
  "use strict";

  var K = window.KIS;
  var el = K.el;
  var esc = K.esc;
  var S = window.ENKATSIDA;
  var L = S.lage;
  var serierFor = S.serierFor;
  var punktI = S.punktI;
  var vard = S.vard;
  var svagNot = S.svagNot;
  var stilar = S.stilar;
  var segmentSerier = S.segmentSerier;
  var diagramOptions = S.diagramOptions;
  var brottText = S.brottText;

  /* ---------- En skola över tid ---------- */

  /* Linjerna i varje panel: skolan, kommunen och riket i Skolenkäten,
     kommunen och regionen i den regiongemensamma enkäten. */
  function linjekallor(skolId) {
    var st = stilar();
    return [
      { enhet: skolId, kalla: "SI", stil: st.skola, namn: L.skola[skolId].namn + " (Skolenkäten)" },
      { enhet: "kungsbacka", kalla: "SI", stil: st.kommunSI, namn: "Kungsbacka kommun (Skolenkäten)" },
      { enhet: "riket", kalla: "SI", stil: st.riket, namn: "Riket (Skolenkäten)" },
      { enhet: "kungsbacka", kalla: "GR", stil: st.kommunGR, namn: "Kungsbacka kommun (regiongemensam enkät)" },
      { enhet: "gr", kalla: "GR", stil: st.gr, namn: "Göteborgsregionen (regiongemensam enkät)" }
    ];
  }

  /* Panelerna i områdenas ordning, och inom ett område i bokstavsordning. */
  function sorteradePaneler(paneler) {
    var omradeOrdning = L.data.omraden.map(function (o) { return o.id; });
    return Object.keys(paneler).map(function (n) { return paneler[n]; }).sort(function (pa, pb) {
      return omradeOrdning.indexOf(pa.omrade) - omradeOrdning.indexOf(pb.omrade) ||
        pa.serie.localeCompare(pb.serie, "sv");
    });
  }

  /* En panel per frågeområde och serie, med en linje per källa. Har
     skolan data visas bara skolans egna serier; annars kommunens. */
  function skolansPaneler(skolId, grupp) {
    var egna = serierFor(skolId, grupp, "SI");
    var skolHarData = egna.length > 0;
    var paneler = {};
    linjekallor(skolId).forEach(function (k) {
      serierFor(k.enhet, grupp, k.kalla).forEach(function (s) {
        if (skolHarData && !egna.some(function (t) { return t.serie === s.serie; })) return;
        var nyckel = s.omrade + "|" + s.serie;
        paneler[nyckel] = paneler[nyckel] || { omrade: s.omrade, serie: s.serie, linjer: [] };
        paneler[nyckel].linjer.push({ serie: s, stil: k.stil, etikett: k.namn, kalla: k.kalla, enhet: k.enhet });
      });
    });
    return { paneler: sorteradePaneler(paneler), skolHarData: skolHarData };
  }

  function panelHtml(p, i) {
    var undertitel = p.omrade === "ovrigt" ? "Område som inte harmoniserats"
      : L.omrade[p.omrade] !== p.serie ? "Område: " + L.omrade[p.omrade] : "";
    return "<div class=\"kort diagramkort\"><h3>" + esc(p.serie) + "</h3>" +
      (undertitel ? "<p class=\"kalla-rad\">" + esc(undertitel) + "</p>" : "") +
      "<div class=\"diagram-wrap\"><canvas id=\"diagram-omrade-" + i +
      "\" role=\"img\" aria-label=\"Diagram: " + esc(p.serie) + " över tid\"></canvas></div>" +
      "<p class=\"kalla-rad\" id=\"brott-omrade-" + i + "\"></p></div>";
  }

  function skolnot(skolHarData, grupp) {
    var noter = [];
    if (!skolHarData) {
      noter.push("<strong>Skolan har inga värden i Skolenkäten för den här gruppen.</strong> " +
        "Bara jämförelserna för Kungsbacka kommun visas.");
    }
    var sv = svagNot(grupp);
    if (sv) noter.push(sv);
    return noter.join(" ");
  }

  function ritaPanel(p, i) {
    var id = "diagram-omrade-" + i;
    var dataset = [];
    p.linjer.forEach(function (l) {
      dataset = dataset.concat(segmentSerier(l.serie, l.etikett, l.stil));
    });
    var chart = K.rita(id, {
      type: "line",
      data: { labels: L.ar.map(String), datasets: dataset },
      options: diagramOptions("Index 0–10")
    }, 340);
    K.aktiveraToning(chart, true);
    L.skolPaneler.push(id);
    el("brott-omrade-" + i).textContent = brottText(p.linjer.map(function (l) {
      return { etikett: l.etikett, brott: l.serie.brott };
    }));
  }

  function ritaSkola() {
    var skolId = el("skola-valjare").value;
    var grupp = el("skolgrupp-valjare").value;
    L.skolPaneler.forEach(K.taBortDiagram);
    L.skolPaneler = [];
    var res = skolansPaneler(skolId, grupp);
    el("diagram-rutnat").innerHTML = res.paneler.map(panelHtml).join("");
    K.sattDataNot("not-skola", skolnot(res.skolHarData, grupp));
    res.paneler.forEach(ritaPanel);
    tabellSkola(res.paneler);
    el("kalla-skola").textContent = "Källa: Skolinspektionens Skolenkät och Göteborgsregionens " +
      "regiongemensamma elevenkät. \"..\" betyder att värdet inte redovisas, \"–\" att " +
      "området inte mättes det året.";
  }

  function tabellSkola(paneler) {
    var rubrik = "<thead><tr><th scope=\"col\">Frågeområde och källa</th>" +
      L.ar.map(function (a) { return "<th scope=\"col\">" + esc(a) + "</th>"; }).join("") +
      "</tr></thead>";
    var rader = [];
    paneler.forEach(function (p) {
      p.linjer.forEach(function (l) {
        rader.push("<tr><th scope=\"row\">" + esc(p.serie + " – " + l.etikett) + "</th>" +
          L.ar.map(function (a) {
            var pt = punktI(l.serie, a);
            return "<td>" + (pt ? esc(vard(pt[1])) : "&ndash;") + "</td>";
          }).join("") + "</tr>");
      });
    });
    el("tabell-skola").innerHTML = rubrik + "<tbody>" + rader.join("") + "</tbody>";
  }

  S.skolansPaneler = skolansPaneler;
  S.ritaSkola = ritaSkola;
})();
