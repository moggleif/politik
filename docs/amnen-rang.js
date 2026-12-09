/* Slutbetyg per ämne i årskurs 9 — avsnitt 1, alla ämnen senaste läsåret.
   Alla amnen-filer delar läget och hjälparna genom window.AMNESSIDA. */
(function () {
  "use strict";

  var K = window.KIS;
  var FARG = K.FARG;
  var el = K.el;
  var talSv = K.talSv;
  var esc = K.esc;
  var S = window.AMNESSIDA;
  var L = S.lage;
  var sistaAr = S.sistaAr;
  var lasar = S.lasar;
  var cell = S.cell;
  var basOptions = S.basOptions;
  var hittaAmne = S.hittaAmne;
  var rangordnadeAmnen = S.rangordnadeAmnen;
  var andelText = S.andelText;

  /* ---------- 1. Alla ämnen, senaste läsåret ---------- */

  /* Pekrutan läser maxpoängen ur datafilen; parametern heter DATA så att
     funktionens text är densamma som innan sidan delades. */
  function rangEtikett(DATA) {
    return function (it) { return talSv(it.parsed.x, 1) + " av " + DATA.maxPoang; };
  }

  function ritaRangdiagram(rader) {
    var ctx = el("diagram-rang");
    ctx.parentElement.style.height = (90 + rader.length * 26) + "px";
    new Chart(ctx, {
      type: "bar",
      data: {
        labels: rader.map(function (r) { return r.namn; }),
        datasets: [{
          label: "Betygspoäng",
          data: rader.map(function (r) { return r.v; }),
          backgroundColor: FARG.bla,
          borderWidth: 0,
          borderRadius: 4,
          borderSkipped: false
        }]
      },
      options: basOptions("Genomsnittlig betygspoäng (max " + L.data.maxPoang + ")",
        rangEtikett(L.data), true)
    });
  }

  function rangrad(r, ar) {
    var ae = cell(hittaAmne(r.namn), ar, "andelAE");
    return "<tr><th scope=\"row\">" + esc(r.namn) + "</th><td>" + talSv(r.v, 1) +
      "</td><td>" + andelText(ae) + "</td></tr>";
  }

  function ritaRangordning() {
    var ar = sistaAr();
    var rader = rangordnadeAmnen(ar, "betygspoang");
    ritaRangdiagram(rader);
    el("kalla-rang").textContent =
      "Källa: Skolverket, läsåret " + lasar(ar) + ". Betygspoäng: A=20, E=10, F=0.";
    var hogst = rader[0], lagst = rader[rader.length - 1];
    el("slutsats-rang").innerHTML =
      "<p>Läsåret " + esc(lasar(ar)) + " hade <strong>" + esc(hogst.namn.toLowerCase()) +
      "</strong> den högsta genomsnittliga betygspoängen (" + talSv(hogst.v, 1) +
      ") och <strong>" + esc(lagst.namn.toLowerCase()) + "</strong> den lägsta (" +
      talSv(lagst.v, 1) + ").</p>";
    el("tabell-rang").innerHTML =
      "<thead><tr><th scope=\"col\">Ämne</th><th scope=\"col\">Betygspoäng</th>" +
      "<th scope=\"col\">Andel med A&ndash;E</th></tr></thead><tbody>" +
      rader.map(function (r) { return rangrad(r, ar); }).join("") + "</tbody>";
  }

  S.ritaRangordning = ritaRangordning;
})();
