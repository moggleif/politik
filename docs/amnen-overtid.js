/* Slutbetyg per ämne i årskurs 9 — avsnitt 3, ämnessnittets två mått över
   tid. Alla amnen-filer delar läget och hjälparna genom window.AMNESSIDA. */
(function () {
  "use strict";

  var K = window.KIS;
  var FARG = K.FARG;
  var el = K.el;
  var talSv = K.talSv;
  var esc = K.esc;
  var S = window.AMNESSIDA;
  var L = S.lage;
  var lasar = S.lasar;
  var basOptions = S.basOptions;
  var prickat = S.prickat;

  /* ---------- 3. Ämnessnittets två mått, över tid ----------
     Betygspoäng (0–20) och andel med godkänt (0–100 %) mäter olika saker
     på olika skalor. De får därför var sitt diagram — att lägga dem i
     samma bild skulle kräva två y-axlar och göra kurvorna jämförbara på
     ett sätt de inte är. Båda är ovägda medelvärden av ämnenas egna
     värden, över samma fasta ämnesurval: ett ämnessnitt, inte ett
     elevviktat snitt för årskullen. Se metodsidan för varför urvalet är
     fast och varför elevantalet inte går att vikta med. */

  function overTidEtikett(dec, suffix) {
    return function (it) {
      return talSv(it.parsed.y, dec) + suffix;
    };
  }

  /* Ett av ämnessnittets mått över tid. M har id, etikett, varden,
     ytitel, dec och suffix (talformen i pekrutan) och mattText (vad
     medlet är taget av, för källraden). */
  function ritaOverTid(M) {
    var ctx = el("diagram-" + M.id);
    ctx.parentElement.style.height = "360px";
    var opt = basOptions(M.ytitel, overTidEtikett(M.dec, M.suffix));
    opt.scales.y.beginAtZero = false;
    opt.scales.x.ticks.autoSkip = true;
    new Chart(ctx, {
      type: "line",
      data: {
        labels: L.data.ar.map(String),
        datasets: [{
          label: M.etikett,
          data: M.varden,
          borderColor: K.PALETT[0], backgroundColor: K.PALETT[0],
          borderWidth: 3, pointRadius: 3, pointHoverRadius: 6,
          pointBorderColor: FARG.surface, pointBorderWidth: 2, tension: 0.1
        }]
      },
      options: opt
    });
    el("kalla-" + M.id).textContent =
      "Källa: Skolverket. Ovägt medel av " + M.mattText + ", över de " +
      L.data.karnamnen.length + " ämnen som redovisas samtliga läsår.";
  }

  function poangslutsats(D) {
    var f = D.sammanfattning[0], s = D.sammanfattning[D.sammanfattning.length - 1];
    var diff = s.betygspoang - f.betygspoang;
    var riktning = K.riktning(diff, 2, { upp: "stigit", ner: "sjunkit", noll: "legat stilla" });
    return "<p>Snittet över ämnena har <strong>" + riktning + "</strong> från " +
      talSv(f.betygspoang, 2) + " (" + esc(lasar(f.ar)) + ") till <strong>" +
      talSv(s.betygspoang, 2) + "</strong> (" + esc(lasar(s.ar)) + ") av " +
      esc(D.maxPoang) + " &ndash; en förändring på " + K.medTecken(diff, 2) +
      " poäng. Ett snitt på 15 motsvarar ungefär betyget C. " +
      "Talet är ett ovägt medel av de " + D.karnamnen.length +
      " ämnenas genomsnittliga betygspoäng, inte årskullens elevviktade snitt.</p>";
  }

  function visaPoangtabell(D) {
    el("tabell-poang").innerHTML =
      "<caption>Ovägt medel av ämnenas genomsnittliga betygspoäng, över de " +
      D.karnamnen.length + " ämnen som redovisas samtliga läsår. " +
      "Elevkolumnen visar det största redovisade elevantalet i något enskilt " +
      "ämne det läsåret, inte antalet observationer bakom snittet.</caption>" +
      "<thead><tr><th scope=\"col\">Läsår</th><th scope=\"col\">Betygspoäng</th>" +
      "<th scope=\"col\">Elever i det största ämnet</th></tr></thead><tbody>" +
      D.sammanfattning.map(function (r) {
        return "<tr><th scope=\"row\">" + esc(lasar(r.ar)) + "</th><td>" +
          talSv(r.betygspoang, 2) + "</td><td>" + prickat(r.elever) + "</td></tr>";
      }).join("") + "</tbody>";
  }

  function ritaPoang() {
    ritaOverTid({ id: "poang", etikett: "Ämnessnitt, betygspoäng",
      varden: L.data.sammanfattning.map(function (r) { return r.betygspoang; }),
      ytitel: "Ovägt ämnessnitt, betygspoäng (max " + L.data.maxPoang + ")",
      dec: 2, suffix: "", mattText: "ämnenas genomsnittliga betygspoäng" });
    el("slutsats-poang").innerHTML = poangslutsats(L.data);
    visaPoangtabell(L.data);
  }

  function ritaGodkant() {
    var f = L.data.sammanfattning[0], s = L.data.sammanfattning[L.data.sammanfattning.length - 1];

    ritaOverTid({ id: "godkant", etikett: "Ämnessnitt, andel med A–E",
      varden: L.data.sammanfattning.map(function (r) { return r.andelAE; }),
      ytitel: "Ovägt ämnessnitt, andel med A–E (%)", dec: 1, suffix: " %",
      mattText: "ämnenas andel med betyget A–E" });

    el("slutsats-godkant").innerHTML =
      "<p>Andelen godkända betyg har gått från <strong>" + talSv(f.andelAE, 1) +
      "&nbsp;%</strong> (" + esc(lasar(f.ar)) + ") till <strong>" + talSv(s.andelAE, 1) +
      "&nbsp;%</strong> (" + esc(lasar(s.ar)) + "). Talet är ett ovägt medel av de " +
      L.data.karnamnen.length + " ämnenas andelar godkända, räknat över samma " +
      "fasta ämnesurval varje läsår.</p>";

    el("tabell-godkant").innerHTML =
      "<caption>Ovägt medel av ämnenas andel med betyget A&ndash;E, över de " +
      L.data.karnamnen.length + " ämnen som redovisas samtliga läsår.</caption>" +
      "<thead><tr><th scope=\"col\">Läsår</th>" +
      "<th scope=\"col\">Andel med A&ndash;E</th></tr></thead><tbody>" +
      L.data.sammanfattning.map(function (r) {
        return "<tr><th scope=\"row\">" + esc(lasar(r.ar)) + "</th><td>" +
          talSv(r.andelAE, 1) + "&nbsp;%</td></tr>";
      }).join("") + "</tbody>";
  }

  S.ritaPoang = ritaPoang;
  S.ritaGodkant = ritaGodkant;
})();
