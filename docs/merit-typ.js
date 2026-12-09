/* Meritvärden på Kungsbackas gymnasieskolor — avsnitt 5, yrkesprogram mot
   högskoleförberedande. Alla merit-filer delar läget och hjälparna genom
   window.MERITSIDA. */
(function () {
  "use strict";

  var K = window.KIS;
  var el = K.el;
  var talSv = K.talSv;
  var esc = K.esc;
  var rita = K.rita;
  var TYPNAMN = K.TYPNAMN;
  var S = window.MERITSIDA;
  var L = S.lage;
  var arsskala = S.arsskala;

  /* ---------- Avsnitt 5: yrkesprogram mot högskoleförberedande ---------- */

  /* Medelmeritvärdet för de högskoleförberedande programmen och för
     yrkesprogrammen året `ar`, eller null när någon av grupperna saknas
     det året. */
  function typmedel(perTyp, ar) {
    var hf = perTyp.filter(function (r) { return r.typ === "hogskoleforberedande"; })[0];
    var yp = perTyp.filter(function (r) { return r.typ === "yrkesprogram"; })[0];
    if (!hf || !yp || !hf.varden[String(ar)] || !yp.varden[String(ar)]) return null;
    return { hf: hf.varden[String(ar)].medel, yp: yp.varden[String(ar)].medel };
  }

  function ritaTypdiagram(rader) {
    var ar = arsskala();
    rita("diagram-typ", {
      type: "line",
      data: {
        labels: ar.map(String),
        datasets: K.typserier(rader, ar, "medel")
      },
      options: K.typOptions("Medelmeritvärde", {
        title: function (it) { return "År " + it[0].label; },
        label: function (it) {
          var n = it.dataset.antal ? it.dataset.antal[it.dataIndex] : null;
          return it.dataset.label + ": " + talSv(it.parsed.y, 1) +
            (n ? " (" + n + " utbildningar)" : "");
        }
      })
    }, 380);
  }

  function avstandetText(nu, da, forsta, sista) {
    return Math.abs(nu - da) < 0.05
      ? "lika stort båda åren, avrundat till en decimal"
      : talSv(Math.abs(nu - da), 1) + " meritpoäng " +
        (nu > da ? "större" : "mindre") + " " + esc(sista) + " än " + esc(forsta);
  }

  function typSlutsats(rader) {
    var sista = L.data.ar[L.data.ar.length - 1], forsta = L.data.ar[0];
    var senast = typmedel(rader, sista);
    if (!senast) return "";
    var nu = Math.abs(senast.hf - senast.yp);
    var html = "<p>" + esc(sista) + " skilde det <strong>" + talSv(nu, 1) +
      " meritpoäng</strong> mellan grupperna: " + talSv(senast.hf, 1) +
      " för de högskoleförberedande programmen och " + talSv(senast.yp, 1) +
      " för yrkesprogrammen &ndash; båda ovägda snitt av utbildningarnas " +
      "medelmeritvärden.</p>";
    var forr = typmedel(rader, forsta);
    if (!forr) return html;
    var da = Math.abs(forr.hf - forr.yp);
    return html + "<p>" + esc(forsta) + " var skillnaden " + talSv(da, 1) +
      " meritpoäng. Avståndet mellan de två ovägda gruppsnitten är " +
      avstandetText(nu, da, forsta, sista) +
      ". Båda talen är skillnader mellan ovägda gruppsnitt för ett " +
      "enskilt år. Utbudet av program och inriktningar skiljer sig mellan " +
      "åren och varje utbildning väger lika mycket i snittet, så datat " +
      "skiljer inte förändringar i utbildningarnas värden från " +
      "förändringar i gruppernas sammansättning.</p>";
  }

  function typTabell(rader) {
    var t = "<caption>Ovägt medelmeritvärde per programgrupp och år, båda " +
      "gymnasieskolorna. Antal utbildningar bakom varje siffra inom " +
      "parentes &ndash; de skiljer sig mellan åren.</caption>";
    t += "<thead><tr><th scope=\"col\">År</th>";
    rader.forEach(function (r) {
      t += "<th scope=\"col\">" + esc(TYPNAMN[r.typ] || r.typ) + "</th>";
    });
    t += "</tr></thead><tbody>";
    L.data.ar.forEach(function (radAr) {
      t += "<tr><td>" + esc(radAr) + "</td>";
      rader.forEach(function (r) {
        var v = r.varden[String(radAr)];
        t += "<td>" + (v ? talSv(v.medel, 1) + " (" + esc(v.antal) + ")" : "–") + "</td>";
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
      "Ovägt genomsnitt av utbildningarnas medelmeritvärden i respektive " +
      "grupp, båda gymnasieskolorna. Varje utbildning räknas lika mycket, så " +
      "gruppens värde ändras också när utbudet av utbildningar ändras.";
    el("slutsats-typ").innerHTML = typSlutsats(rader);
    el("tabell-typ").innerHTML = typTabell(rader);
  }

  S.typmedel = typmedel;
  S.ritaTyp = ritaTyp;
})();
