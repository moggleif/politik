/* Meritvärden på Kungsbackas gymnasieskolor — avsnitt 2, rangordningen
   ett enskilt år. Alla merit-filer delar läget och hjälparna genom
   window.MERITSIDA. */
(function () {
  "use strict";

  var K = window.KIS;
  var FARG = K.FARG;
  var el = K.el;
  var talSv = K.talSv;
  var esc = K.esc;
  var rita = K.rita;
  var S = window.MERITSIDA;
  var L = S.lage;
  var nationella = S.nationella;
  var utbildningsetikett = S.utbildningsetikett;

  /* ---------- Avsnitt 2: rangordning ett enskilt år ---------- */

  /* Utbildningarna med medelmeritvärde året `ar`, högst först. */
  function rangordningsRader(lista, ar) {
    var rader = lista.map(function (u) {
      var v = u.varden[String(ar)];
      return (v && v.medel !== null) ? { u: u, v: v } : null;
    }).filter(Boolean);
    rader.sort(function (a, b) { return b.v.medel - a.v.medel; });
    return rader;
  }

  /* Hur antagningen slutade för utbildningen, eller null när rapporten
     inte säger det. */
  function antagningsrad(v) {
    if (v.kod === "1") return "Alla behöriga sökande antogs";
    if (v.utanPlatser === true) return "Inga lediga platser kvar";
    if (v.utanPlatser === false) return "Lediga platser fanns kvar";
    return null;
  }

  /* Pekrutans rader för en stapel: värdet, namnbyten, sist antagna,
     platserna, skolan och programgruppen. */
  function pekrutaRader(r) {
    var rad = ["Medelmeritvärde: " + talSv(r.v.medel, 1)];
    if (r.v.namn) rad.push("Hette då " + r.v.namn);
    if (r.u.inriktningNu && r.u.inriktningNu !== r.u.inriktning) {
      rad.push("Heter i dag " + r.u.inriktningNu);
    }
    if (r.v.poang !== null) rad.push("Sist antagna elev: " + talSv(r.v.poang, 1));
    var antagning = antagningsrad(r.v);
    if (antagning) rad.push(antagning);
    rad.push(r.u.skola);
    rad.push(r.u.typ === "hogskoleforberedande"
      ? "Högskoleförberedande program" : "Yrkesprogram");
    return rad;
  }

  function ritaRangdiagram(rader) {
    rita("diagram-rangordning", K.liggandeStaplar({
      etiketter: rader.map(function (r) { return utbildningsetikett(r.u); }),
      varden: rader.map(function (r) { return r.v.medel; }),
      farger: rader.map(function (r) {
        return r.u.typ === "hogskoleforberedande" ? FARG.blaMork : FARG.bla;
      }),
      titel: "Medelmeritvärde",
      franNoll: true,
      max: L.data.meritMax || 340,
      tick: function (v) { return talSv(v); },
      etikett: function (it) { return pekrutaRader(rader[it.dataIndex]); }
    }), K.stapelhojd(rader.length, 90));
  }

  function rangSlutsats(rader, valtAr) {
    var hogst = rader[0], lagst = rader[rader.length - 1];
    var html = "<p>Högst medelmeritvärde " + valtAr + " hade <strong>" +
      esc(utbildningsetikett(hogst.u)) + "</strong> (" + talSv(hogst.v.medel, 1) +
      ") på " + esc(hogst.u.skola) + ", lägst <strong>" + esc(utbildningsetikett(lagst.u)) +
      "</strong> (" + talSv(lagst.v.medel, 1) + ") på " + esc(lagst.u.skola) +
      ". Skillnaden är " + talSv(hogst.v.medel - lagst.v.medel, 1) +
      " meritpoäng.</p>";
    var sammanfattning = L.data.sammanfattning.filter(function (s) {
      return s.ar === valtAr;
    })[0];
    if (!sammanfattning) return html;
    return html + "<p>Genomsnittet för kommunens " + esc(sammanfattning.antal) +
      " utbildningar var " + talSv(sammanfattning.medel, 1) +
      ". Det är ett ovägt genomsnitt: varje utbildning räknas lika mycket, " +
      "oavsett hur många elever som antogs.</p>";
  }

  function rangTabell(rader, valtAr) {
    var t = "<caption>Meritvärden vid slutantagningen " + valtAr +
      ", båda gymnasieskolorna.</caption>";
    t += "<thead><tr><th scope=\"col\">Utbildning</th><th scope=\"col\">Skola</th>" +
      "<th scope=\"col\">Medelmeritvärde</th>" +
      "<th scope=\"col\">Sist antagna elev</th></tr></thead><tbody>";
    rader.forEach(function (r) {
      var grans = r.v.poang !== null ? talSv(r.v.poang, 1)
        : (r.v.kod === "1" ? "alla antagna" : "–");
      t += "<tr><td>" + esc(r.u.namn) + "</td><td>" + esc(r.u.skolaKort) + "</td><td>" +
        talSv(r.v.medel, 1) + "</td><td>" + grans + "</td></tr>";
    });
    return t + "</tbody>";
  }

  function ritaRangordning() {
    var valtAr = Number(el("ar-valjare").value);
    var rader = rangordningsRader(nationella(), valtAr);
    el("sektion-rangordning").hidden = !rader.length;
    if (!rader.length) return;
    ritaRangdiagram(rader);
    el("kalla-rangordning").textContent =
      "Mörk stapel = högskoleförberedande program, ljus = yrkesprogram. " +
      "Skalan går till 340, som är högsta möjliga meritvärde.";
    el("slutsats-rangordning").innerHTML = rangSlutsats(rader, valtAr);
    el("tabell-rangordning").innerHTML = rangTabell(rader, valtAr);
  }

  S.rangordningsRader = rangordningsRader;
  S.pekrutaRader = pekrutaRader;
  S.ritaRangordning = ritaRangordning;
})();
