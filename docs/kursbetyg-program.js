/* Kursbetygen i gymnasiet — avsnitt 3, ett litet diagram per program för
   den valda kursen, med rikets värde för samma program. Alla diagram har
   samma skala, så att programmen går att jämföra med ögat. */
(function () {
  "use strict";

  var K = window.KIS;
  var el = K.el;
  var esc = K.esc;
  var talSv = K.talSv;
  var S = window.KURSSIDA;
  var L = S.lage;

  function linje(p, kursId, riket) {
    var s = K.linjeSerie(riket ? "Riket" : "Kungsbacka", riket ? K.FARG.referens : K.PALETT[0],
      L.data.ar.map(function (a) { return S.andel(p, a, kursId, riket); }), riket ? [7, 4] : []);
    s.pointRadius = riket ? 0 : 3;
    s.antal = L.data.ar.map(function (a) { return S.antal(p, a, riket); });
    return s;
  }

  /* Den lägsta andelen i något program, avrundad nedåt till tiotal:
     den gemensamma skalans botten. */
  function skalansBotten(kursId) {
    var min = 100;
    L.data.program.forEach(function (p) {
      L.data.ar.forEach(function (a) {
        var v = S.andel(p, a, kursId, false);
        if (v !== null && v !== undefined && v < min) min = v;
      });
    });
    return Math.floor(min / 10) * 10;
  }

  /* Raden under programmets namn: antalet senaste läsåret och spannet. */
  function antalRad(p) {
    var n = L.data.ar.map(function (a) { return S.antal(p, a, false); })
      .filter(function (v) { return v !== null && v !== undefined; });
    var spann = n.length ? talSv(Math.min.apply(null, n), 0) + "–" +
      talSv(Math.max.apply(null, n), 0) : "okänt";
    return esc(S.lasar(S.sistaAr())) + ": " + esc(S.antalText(p, S.sistaAr())) +
      ". Över åren " + spann + " elever.";
  }

  function kort(p, i) {
    return "<div class=\"kort diagramkort\"><h3>" + esc(p.namn) + "</h3>" +
      "<p class=\"panel-enhet\">" + antalRad(p) + "</p>" +
      "<div class=\"diagram-wrap\"><canvas id=\"diagram-program-" + i +
      "\" role=\"img\" aria-label=\"Diagram: " + esc(p.namn) +
      ", andel med minst E över tid\"></canvas></div></div>";
  }

  function options(botten) {
    var opt = K.arsOptions({
      ytitel: "Andel (%)",
      etikett: function (it) {
        return S.pekrad(it.dataset.label, it.parsed.y, it.dataset.antal[it.dataIndex]);
      }
    });
    opt.plugins.tooltip.callbacks.title = function (it) { return "Läsåret " + it[0].label; };
    opt.plugins.legend.display = false;
    opt.scales.y.min = botten;
    opt.scales.y.max = 100;
    return opt;
  }

  function harVarde(p, kursId) {
    return L.data.ar.some(function (a) {
      var v = S.andel(p, a, kursId, false);
      return v !== null && v !== undefined;
    });
  }

  function utanVarden(program) {
    if (!program.length) return "";
    return " Utan redovisade värden i kursen (färre än tio elever): " +
      program.map(function (p) { return p.namn; }).join(", ") + ".";
  }

  function ritaProgram() {
    var k = S.kurs(el("kurs-valjare").value);
    var botten = skalansBotten(k.id);
    var med = L.data.program.filter(function (p) { return harVarde(p, k.id); });
    el("program-rutnat").innerHTML = med.map(kort).join("");
    med.forEach(function (p, i) {
      K.rita("diagram-program-" + i, {
        type: "line",
        data: { labels: L.data.ar.map(S.lasar), datasets: [linje(p, k.id, false), linje(p, k.id, true)] },
        options: options(botten)
      }, 240);
    });
    el("kalla-program").textContent = "Källa: Skolverket. Kurs: " + k.namn +
      ". Heldragen linje med punkter: kommunens egna skolor. Streckad: riket, samma program." +
      utanVarden(L.data.program.filter(function (p) { return !harVarde(p, k.id); }));
  }

  S.ritaProgram = ritaProgram;
})();
