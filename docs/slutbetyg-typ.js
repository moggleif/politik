/* Slutbetyg från Kungsbackas gymnasieskolor — avsnitt 5, yrkesprogram mot
   högskoleförberedande. Alla slutbetyg-filer delar läget och hjälparna
   genom window.SLUTBETYGSIDA. */
(function () {
  "use strict";

  var K = window.KIS;
  var TYPNAMN = K.TYPNAMN;
  var el = K.el;
  var talSv = K.talSv;
  var esc = K.esc;
  var rita = K.rita;
  var S = window.SLUTBETYGSIDA;
  var L = S.lage;
  var HUVUDMATT = S.HUVUDMATT;
  var arsskala = S.arsskala;

  /* ---------- Avsnitt 5: yrkesprogram mot högskoleförberedande ---------- */

  /* Betygspoängen för de högskoleförberedande programmen och för
     yrkesprogrammen året `ar`, eller null när någon av grupperna saknas
     det året. */
  function typpoang(perTyp, ar) {
    var hf = perTyp.filter(function (r) { return r.typ === "hogskoleforberedande"; })[0];
    var yp = perTyp.filter(function (r) { return r.typ === "yrkesprogram"; })[0];
    if (!hf || !yp || !hf.varden[String(ar)] || !yp.varden[String(ar)]) return null;
    return { hf: hf.varden[String(ar)].betygspoang, yp: yp.varden[String(ar)].betygspoang };
  }

  function ritaTypdiagram(rader) {
    var ar = arsskala();
    rita("diagram-typ", {
      type: "line",
      data: {
        labels: ar.map(String),
        datasets: K.typserier(rader, ar, "betygspoang")
      },
      options: K.typOptions(HUVUDMATT.axel, {
        title: function (it) { return "Avgångna " + it[0].label; },
        label: function (it) {
          var n = it.dataset.antal ? it.dataset.antal[it.dataIndex] : null;
          return it.dataset.label + ": " + talSv(it.parsed.y, 1) +
            (n ? " (" + n + " avgångselever)" : "");
        }
      })
    }, 380);
  }

  function typSlutsats(rader) {
    var sista = L.data.ar[L.data.ar.length - 1], forsta = L.data.ar[0];
    var nu = typpoang(rader, sista);
    if (!nu) return "";
    var skillnad = Math.abs(nu.hf - nu.yp);
    var grupperna = talSv(nu.hf, 1) + " för de högskoleförberedande programmen och " +
      talSv(nu.yp, 1) + " för yrkesprogrammen";
    /* Under ett halvt tiondels poäng skulle skrivas ut som "0,0" – då
       anges i stället att skillnaden är mindre än 0,05 poäng. */
    var html = skillnad < 0.05
      ? "<p>" + esc(sista) + " var skillnaden mellan grupperna " +
        "<strong>mindre än 0,05 betygspoäng</strong>: " + grupperna + ".</p>"
      : "<p>" + esc(sista) + " skilde det <strong>" + talSv(skillnad, 1) +
        " betygspoäng</strong> mellan grupperna: " + grupperna + ".</p>";
    var da = typpoang(rader, forsta);
    if (!da) return html;
    return html + "<p>" + esc(forsta) + " var skillnaden mellan grupperna " +
      talSv(Math.abs(da.hf - da.yp), 1) + " betygspoäng och " + esc(sista) + " " +
      talSv(skillnad, 1) + " betygspoäng. Gruppernas siffror är " +
      "vägda per elev, och vilka program som ingår i varje grupp " +
      "skiljer sig mellan åren.</p>";
  }

  function typTabell(rader) {
    var t = "<caption>Genomsnittlig betygspoäng per programgrupp och år, " +
      "Kungsbacka. Antal avgångselever bakom varje siffra inom parentes.</caption>";
    t += "<thead><tr><th scope=\"col\">År</th>";
    rader.forEach(function (r) {
      t += "<th scope=\"col\">" + esc(TYPNAMN[r.typ] || r.typ) + "</th>";
    });
    t += "</tr></thead><tbody>";
    L.data.ar.forEach(function (radAr) {
      t += "<tr><td>" + esc(radAr) + "</td>";
      rader.forEach(function (r) {
        var v = r.varden[String(radAr)];
        t += "<td>" + (v ? talSv(v.betygspoang, 1) + " (" + esc(v.antal) + ")" : "–") + "</td>";
      });
      t += "</tr>";
    });
    return t + "</tbody>";
  }

  function ritaTyp() {
    var rader = L.data.perTyp;
    el("sektion-typ").hidden = !rader.length;
    if (!rader.length) return;
    ritaTypdiagram(rader);
    el("kalla-typ").textContent =
      "Genomsnittlig betygspoäng för avgångseleverna i respektive grupp av " +
      "nationella program, på Aranäs och Elof Lindälv. Varje elev räknas " +
      "lika mycket.";
    el("slutsats-typ").innerHTML = typSlutsats(rader);
    el("tabell-typ").innerHTML = typTabell(rader);
  }

  S.typpoang = typpoang;
  S.ritaTyp = ritaTyp;
})();
