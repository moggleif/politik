/* Prognoskollen — sektion 2, träffsäkerheten per avstånd. Alla prognos-
   filer delar läget och hjälparna genom window.PROGNOSSIDA. */
(function () {
  "use strict";

  var K = window.KIS;
  var FARG = K.FARG;
  var el = K.el;
  var esc = K.esc;
  var talSv = K.talSv;
  var S = window.PROGNOSSIDA;
  var avstandsetikett = S.avstandsetikett;
  var avstandsaxel = S.avstandsaxel;

  /* ---------- Sektion 2: Träffsäkerhet per avstånd ---------- */

  function avstandPekruta(rader) {
    return {
      callbacks: {
        label: function (it) {
          var r = rader[it.dataIndex];
          var rad = [
            "Genomsnittligt absolut fel: " + talSv(r.medelAbsPct, 1) + " %",
            "Största fel: " + talSv(r.maxAbsPct, 1) + " %",
            "Bygger på " + r.antal + " prognosvärden"
          ];
          if (r.argangar && r.argangar.length) {
            rad.push("Prognosårgångar: " + r.argangar.join(", "));
          }
          return rad;
        }
      }
    };
  }

  function felaxel() {
    return {
      title: { display: true, text: "Genomsnittligt absolut fel i procent", color: FARG.muted },
      grid: { color: FARG.grid },
      border: { color: FARG.baseline },
      beginAtZero: true,
      ticks: { callback: function (v) { return talSv(v, 1) + " %"; } }
    };
  }

  function ritaAvstandsdiagram(rader) {
    var ctx = el("diagram-avstand");
    ctx.parentElement.style.height = "340px";
    new Chart(ctx, {
      type: "bar",
      data: {
        labels: rader.map(avstandsetikett),
        datasets: [{
          data: rader.map(function (r) { return r.medelAbsPct; }),
          backgroundColor: FARG.bla,
          borderRadius: 4,
          borderSkipped: "start",
          maxBarThickness: 24
        }]
      },
      options: {
        maintainAspectRatio: false,
        responsive: true,
        plugins: { legend: { display: false }, tooltip: avstandPekruta(rader) },
        scales: { x: avstandsaxel(), y: felaxel() }
      }
    });
  }

  var AVSTANDSKALLA =
    "Genomsnitt av felet (utan hänsyn till riktning) för alla prognoser och " +
    "år där utfall finns. Avståndet är antalet kalenderår mellan " +
    "prognosårgången och målåret. Rapporterna publiceras vid olika tider " +
    "på året, så ”samma år” betyder en prognos gjord någon gång " +
    "under målåret – inte vid dess slut. Staplarna bygger på olika " +
    "prognosårgångar och beskriver materialet; de mäter inte vad en längre " +
    "prognoshorisont orsakar.";

  /* Vilka årgångar varje stapel vilar på är en uppgift om datat, och
     den avgör vad jämförelsen mellan två staplar kan betyda. */
  function argangstext(r) {
    var a = r.argangar || [];
    if (!a.length) return "";
    return a.length === 1
      ? " (årgången " + esc(a[0]) + ")"
      : " (" + esc(a.length) + " årgångar, " + esc(a[0]) + "–" +
        esc(a[a.length - 1]) + ")";
  }

  function kortOchLangt(rader) {
    var kort = rader[0], langt = rader[rader.length - 1];
    return "<p>I genomsnitt har prognoserna som gjorts <strong>" +
      (langt.avstand === 0 ? "samma år" : esc(langt.avstand) + " år i förväg") +
      "</strong> missat med " + talSv(langt.medelAbsPct, 1) + " %" +
      argangstext(langt) + ", medan de som gjorts " +
      (kort.avstand === 0 ? "<strong>samma år</strong>" : "<strong>" + esc(kort.avstand) + " år i förväg</strong>") +
      " missat med " + talSv(kort.medelAbsPct, 1) + " %" + argangstext(kort) +
      ". Det är olika prognosårgångar bakom de två talen.</p>";
  }

  /* Hur många prognosvärden varje stapel vilar på är en uppgift om
     datat, och står därför utskriven. */
  function tunnaStaplar(rader) {
    var tunna = rader.filter(function (r) { return r.antal < 3; });
    if (!tunna.length) return "";
    return "<p>" +
      (tunna.length === rader.length
        ? "Samtliga staplar bygger på färre än tre prognosvärden"
        : "Staplarna för " + tunna.map(function (r) {
            return r.avstand === 0 ? "samma år" : esc(r.avstand) + " år före";
          }).join(", ") + " bygger på färre än tre prognosvärden") +
      ". Antalet bakom varje stapel syns när du pekar på den, och i " +
      "tabellen nedan.</p>";
  }

  function avstandTabell(rader) {
    return "<caption>Genomsnittligt absolut prognosfel per antal år i " +
      "förväg, med de prognosårgångar varje rad bygger på.</caption>" +
      "<thead><tr><th scope=\"col\">Kalenderår före målåret</th><th scope=\"col\">Genomsnittligt absolut fel</th>" +
      "<th scope=\"col\">Största fel</th><th scope=\"col\">Antal prognosvärden</th>" +
      "<th scope=\"col\">Prognosårgångar</th></tr></thead><tbody>" +
      rader.map(function (r) {
        return "<tr><td>" + avstandsetikett(r) + "</td><td>" +
          talSv(r.medelAbsPct, 1) + " %</td><td>" + talSv(r.maxAbsPct, 1) + " %</td><td>" +
          esc(r.antal) + "</td><td>" + esc((r.argangar || []).join(", ")) + "</td></tr>";
      }).join("") + "</tbody>";
  }

  function initAvstand(data) {
    var rader = data.perAvstand;
    if (!rader || !rader.length) return;
    ritaAvstandsdiagram(rader);
    el("kalla-avstand").textContent = AVSTANDSKALLA;
    el("slutsats-avstand").innerHTML = kortOchLangt(rader) + tunnaStaplar(rader);
    el("tabell-avstand").innerHTML = avstandTabell(rader);
    el("sektion-avstand").hidden = false;
  }

  S.initAvstand = initAvstand;
})();
