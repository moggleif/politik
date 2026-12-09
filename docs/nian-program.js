/* Från nian till gymnasiet — avsnitt 5, program för program. Alla nian-
   filer delar läget och hjälparna genom window.NIANSIDA. */
(function () {
  "use strict";

  var K = window.KIS;
  var el = K.el;
  var talSv = K.talSv;
  var esc = K.esc;
  var rita = K.rita;
  var S = window.NIANSIDA;
  var L = S.lage;
  var pct = S.pct;
  var num = S.num;
  var linjeOptions = S.linjeOptions;
  var linje = S.linje;
  var hojd = S.hojd;

  /* ---------- 5. Program för program ---------- */

  function program(namn) {
    for (var i = 0; i < L.data.program.length; i++) {
      if (L.data.program[i].namn === namn) return L.data.program[i];
    }
    return null;
  }

  function fyllProgramValjare() {
    var med = L.data.program.filter(function (p) { return p.antalMedVarde > 0; });
    el("program-valjare").innerHTML = med.map(function (p) {
      return '<option value="' + esc(p.namn) + '">' + esc(p.namn) + "</option>";
    }).join("");
    if (program("Naturvetenskapsprogrammet")) {
      el("program-valjare").value = "Naturvetenskapsprogrammet";
    }
    return med;
  }

  function ritaProgramdiagram(k) {
    hojd("diagram-program", 380);
    rita("diagram-program", {
      type: "line",
      data: {
        labels: k.map(function (r) { return String(r.startAr); }),
        datasets: [
          linje("Examen inom 3 år",
            k.map(function (r) { return r.start.examen3; }), 0, 3),
          linje("Inom 4 år", k.map(function (r) { return r.start.examen4; }), 1, 2),
          linje("Inom 5 år", k.map(function (r) { return r.start.examen5; }), 2, 2)
        ]
      },
      options: linjeOptions("Andel med examen (%)", false,
        function (v) { return talSv(v, 1) + " %"; })
    });
  }

  /* Noten om startår som Skolverket prickat (färre än tio elever). */
  function programnot(p) {
    var dolda = p.kohorter.filter(function (r) { return r.start.examen3 === null; });
    if (!dolda.length) return "";
    return "Startåren " + esc(dolda.map(function (r) { return r.startAr; }).join(", ")) +
      " redovisas inte för " + esc(p.namn.toLowerCase()) + ": uppgiften bygger " +
      "på färre än tio elever.";
  }

  function programslutsats(p) {
    var med = p.kohorter.filter(function (r) { return r.start.examen3 !== null; });
    if (med.length < 2) {
      return "<p>" + esc(p.namn) + " har färre än två startår med redovisad andel " +
        "examen inom tre år.</p>";
    }
    var f = med[0], s = med[med.length - 1];
    return "<p>På " + esc(p.namn.toLowerCase()) + " tog <strong>" + pct(f.start.examen3) +
      "</strong> av dem som började " + esc(f.startAr) + " examen inom tre år. " +
      "För dem som började " + esc(s.startAr) + " var andelen <strong>" +
      pct(s.start.examen3) + "</strong>.</p>";
  }

  function elevantal(v) { return v === null ? ".." : talSv(v); }

  function programrad(r) {
    var e = r.examen;
    return "<tr><th scope=\"row\">" + esc(r.startAr) + "</th><td>" +
      elevantal(r.start.antal) + "</td><td>" +
      pct(r.start.examen3) + "</td><td>" + pct(r.start.examen4) + "</td><td>" +
      pct(r.start.examen5) + "</td><td>" + esc(r.examensar) + "</td><td>" +
      (e ? elevantal(e.antal) : "–") + "</td><td>" +
      (e ? num(e.betygspoang) : "–") + "</td></tr>";
  }

  function visaProgramtabell(k) {
    el("tabell-program").innerHTML =
      "<thead><tr><th scope=\"col\">Startår</th><th scope=\"col\">Nybörjare</th>" +
      "<th scope=\"col\">Examen inom 3 år</th><th scope=\"col\">Inom 4 år</th>" +
      "<th scope=\"col\">Inom 5 år</th><th scope=\"col\">Examensår</th>" +
      "<th scope=\"col\">Avgångselever</th><th scope=\"col\">Betygspoäng</th>" +
      "</tr></thead><tbody>" + k.map(programrad).join("") + "</tbody>";
  }

  function ritaProgram() {
    var p = program(el("program-valjare").value);
    if (!p) return;
    ritaProgramdiagram(p.kohorter);
    el("kalla-program").textContent =
      "Källa: Skolverket, genomströmning per program. X-axeln är det år " +
      "eleverna började på programmet.";
    K.sattDataNot("not-program", programnot(p));
    el("slutsats-program").innerHTML = programslutsats(p);
    visaProgramtabell(p.kohorter);
  }

  S.programnot = programnot;
  S.programslutsats = programslutsats;
  S.fyllProgramValjare = fyllProgramValjare;
  S.ritaProgram = ritaProgram;
})();
