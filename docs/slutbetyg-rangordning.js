/* Slutbetyg från Kungsbackas gymnasieskolor — avsnitt 2, rangordningen
   ett enskilt år. Alla slutbetyg-filer delar läget och hjälparna genom
   window.SLUTBETYGSIDA. */
(function () {
  "use strict";

  var K = window.KIS;
  var FARG = K.FARG;
  var TYPNAMN = K.TYPNAMN;
  var el = K.el;
  var talSv = K.talSv;
  var esc = K.esc;
  var rita = K.rita;
  var S = window.SLUTBETYGSIDA;
  var L = S.lage;
  var MATT = S.MATT;
  var HUVUDMATT = S.HUVUDMATT;
  var visaTal = S.visaTal;
  var valdGrupp = S.valdGrupp;
  var synligaProgram = S.synligaProgram;

  /* ---------- Avsnitt 2: rangordning ett enskilt år ---------- */

  /* Utbildningarna med betygspoäng året `ar`, högst först. */
  function rangordningsRader(lista, ar) {
    var rader = lista.map(function (u) {
      var v = u.varden[String(ar)];
      return (v && v.betygspoang !== null) ? { u: u, v: v } : null;
    }).filter(Boolean);
    rader.sort(function (a, b) { return b.v.betygspoang - a.v.betygspoang; });
    return rader;
  }

  function rangEtikett(rader) {
    return function (it) {
      var r = rader[it.dataIndex];
      var rad = [
        r.v.skola,
        "Betygspoäng: " + visaTal(r.v.betygspoang, HUVUDMATT),
        "Avgångselever: " + (r.v.antal === null ? "–" : r.v.antal)
      ];
      if (r.v.andelExamen !== null) {
        rad.push("Med examen: " + talSv(r.v.andelExamen, 1) + " %");
      }
      if (r.v.andelGrundlBehorighet !== null) {
        rad.push("Med högskolebehörighet: " +
          talSv(r.v.andelGrundlBehorighet, 1) + " %");
      }
      rad.push(TYPNAMN[r.u.typ] || r.u.typ);
      return rad;
    };
  }

  function ritaRangdiagram(rader) {
    rita("diagram-rangordning", K.liggandeStaplar({
      etiketter: rader.map(function (r) { return r.u.namn; }),
      varden: rader.map(function (r) { return r.v.betygspoang; }),
      farger: rader.map(function (r) {
        return r.u.typ === "hogskoleforberedande" ? FARG.blaMork : FARG.bla;
      }),
      titel: HUVUDMATT.axel,
      franNoll: true,
      max: L.data.maxPoang,
      tick: function (v) { return talSv(v); },
      etikett: rangEtikett(rader)
    }), K.stapelhojd(rader.length, 90));
  }

  function rangSlutsats(rader, valtAr) {
    var hogst = rader[0], lagst = rader[rader.length - 1];
    return "<p>Av de utbildningar som redovisas " + valtAr +
      " hade <strong>" + esc(hogst.u.namn) + "</strong> högst betygspoäng (" +
      visaTal(hogst.v.betygspoang, HUVUDMATT) + ") och <strong>" +
      esc(lagst.u.namn) + "</strong> lägst (" +
      visaTal(lagst.v.betygspoang, HUVUDMATT) + "). Skillnaden mellan dem är " +
      talSv(hogst.v.betygspoang - lagst.v.betygspoang, 1) + " betygspoäng.</p>";
  }

  /* Rapportens egen summeringsrad, bara när filtret släpper fram alla. */
  function rangSammanfattning(valtAr) {
    var sammanfattning = L.data.sammanfattning.filter(function (s) {
      return s.ar === valtAr;
    })[0];
    if (!sammanfattning || valdGrupp()) return "";
    var html = "<p>Rapportens summeringsrad Nationella program för de två " +
      "skolorna omfattar " + esc(sammanfattning.antal) +
      " avgångselever " + valtAr + " med " +
      visaTal(sammanfattning.betygspoang, HUVUDMATT) +
      " i genomsnittlig betygspoäng. Snittet är vägt per elev.";
    if (sammanfattning.antalProgram > sammanfattning.programMedPoang) {
      html += " " + (sammanfattning.antalProgram - sammanfattning.programMedPoang) +
        " av de " + esc(sammanfattning.antalProgram) + " utbildningarna hade " +
        "för få avgångselever för att redovisas var för sig, men ingår i " +
        "snittet.";
    }
    return html + "</p>";
  }

  function rangTabell(rader, valtAr) {
    var t = "<caption>Slutbetyg per utbildning, avgångna " + valtAr +
      ", Kungsbacka.</caption>";
    t += "<thead><tr><th scope=\"col\">Utbildning</th>" +
      "<th scope=\"col\">Skola</th>" +
      "<th scope=\"col\">Avgångselever</th>" +
      "<th scope=\"col\">Betygspoäng</th>" +
      "<th scope=\"col\">Betygspoäng, med examen</th>" +
      "<th scope=\"col\">Med examen</th>" +
      "<th scope=\"col\">Med högskolebehörighet</th></tr></thead><tbody>";
    rader.forEach(function (r) {
      t += "<tr><td>" + esc(r.u.namn) + "</td>" +
        "<td>" + esc(r.v.skola) + "</td>" +
        "<td>" + (r.v.antal === null ? "–" : esc(r.v.antal)) + "</td>" +
        "<td>" + visaTal(r.v.betygspoang, MATT[0]) + "</td>" +
        "<td>" + visaTal(r.v.betygspoangExamen, MATT[1]) + "</td>" +
        "<td>" + visaTal(r.v.andelExamen, MATT[2]) + "</td>" +
        "<td>" + visaTal(r.v.andelGrundlBehorighet, MATT[3]) + "</td></tr>";
    });
    return t + "</tbody>";
  }

  function ritaRangordning() {
    var valtAr = Number(el("ar-valjare").value);
    var rader = rangordningsRader(synligaProgram(), valtAr);
    el("sektion-rangordning").hidden = !rader.length;
    if (!rader.length) return;
    ritaRangdiagram(rader);
    el("kalla-rangordning").textContent =
      "Mörk stapel = högskoleförberedande program, ljus = yrkesprogram. " +
      "Skalan går till 20, som är högsta möjliga betygspoäng.";
    el("slutsats-rangordning").innerHTML =
      rangSlutsats(rader, valtAr) + rangSammanfattning(valtAr);
    el("tabell-rangordning").innerHTML = rangTabell(rader, valtAr);
  }

  S.rangordningsRader = rangordningsRader;
  S.ritaRangordning = ritaRangordning;
})();
