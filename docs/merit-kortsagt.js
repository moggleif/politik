/* Meritvärden på Kungsbackas gymnasieskolor — källorna, "Kort sagt" och
   metadataraden. Alla merit-filer delar läget och hjälparna genom
   window.MERITSIDA. */
(function () {
  "use strict";

  var K = window.KIS;
  var el = K.el;
  var talSv = K.talSv;
  var esc = K.esc;
  var S = window.MERITSIDA;
  var L = S.lage;
  var typmedel = S.typmedel;
  var saknadeAr = S.saknadeAr;
  var nationella = S.nationella;
  var utbildningsetikett = S.utbildningsetikett;

  /* ---------- Källor ---------- */

  function initKallor() {
    K.kallista("lista-kallor", L.data.kallor, function (k) {
      return {
        titel: k.rapportTitel,
        detalj: k.kalla,
        lankar: [[k.lokalPdf, "Läs rapporten (PDF)"],
                 [k.kallaUrl, "Original hos källan"],
                 [k.arkivUrl, "Arkiverad kopia"]]
      };
    });
    el("sektion-kallor").hidden = false;
    el("om-uppdaterad").textContent =
      "Rapporterna hämtades " + L.data.kallor[0].hamtad + ". Sidan omfattar " +
      L.data.kallor.length + " årgångar av slutantagningen.";
  }

  /* ---------- Kort sagt ---------- */

  function punktOmfang(forsta, sista) {
    var namn = {};
    L.data.program.forEach(function (p) { namn[p.namn] = true; });
    var saknas = saknadeAr();
    return "Sidan följer <strong>" + Object.keys(namn).length +
      " program</strong> på kommunens två gymnasieskolor genom " +
      L.data.ar.length + " antagningsomgångar, " + esc(forsta) + "–" + esc(sista) +
      (saknas.length ? " (" + esc(saknas.join(", ")) + " saknas)" : "") + ".";
  }

  function punktHogstLagst(sista) {
    var senaste = nationella().map(function (u) {
      var v = u.varden[String(sista)];
      return (v && v.medel !== null) ? { u: u, medel: v.medel } : null;
    }).filter(Boolean).sort(function (a, b) { return b.medel - a.medel; });
    if (senaste.length < 2) return null;
    var hogst = senaste[0], lagst = senaste[senaste.length - 1];
    return "Vid slutantagningen " + esc(sista) + " hade <strong>" +
      esc(utbildningsetikett(hogst.u)) + "</strong> högst medelmeritvärde (" +
      talSv(hogst.medel, 1) + ") och <strong>" + esc(utbildningsetikett(lagst.u)) +
      "</strong> lägst (" + talSv(lagst.medel, 1) + ").";
  }

  function punktForandring() {
    var medForandring = L.data.program.filter(function (p) {
      return p.forandring !== null && p.antalArMedMedel >= 2;
    });
    if (!medForandring.length) return null;
    var upp = medForandring.filter(function (p) { return p.forandring > 0; }).length;
    return "<strong>" + upp + " av " + medForandring.length +
      "</strong> programserier har ett högre ovägt snitt av sina " +
      "inriktningars medelmeritvärden vid sitt sista mätår än vid sitt första – ett program som går på båda skolorna " +
      "räknas per skola, och jämförelsen gäller bara de år serien kan " +
      "mätas.";
  }

  function punktTyp(sista) {
    var m = typmedel(L.data.perTyp, sista);
    if (!m) return null;
    return "Skillnaden mellan högskoleförberedande program och " +
      "yrkesprogram var <strong>" + talSv(Math.abs(m.hf - m.yp), 1) +
      " meritpoäng</strong> " + esc(sista) + " (" + talSv(m.hf, 1) + " mot " +
      talSv(m.yp, 1) + ", ovägt snitt per utbildning).";
  }

  function initKortSagt() {
    var forsta = L.data.ar[0], sista = L.data.ar[L.data.ar.length - 1];
    K.visaKortSagt([punktOmfang(forsta, sista), punktHogstLagst(sista),
      punktForandring(), punktTyp(sista)].filter(function (p) { return p !== null; }));
  }

  function initMeta() {
    K.visaMeta({
      kalla: "Göteborgsregionen (GR), Gymnasieantagningen",
      period: L.data.ar[0] + "–" + L.data.ar[L.data.ar.length - 1],
      senaste: "slutantagningen " + L.data.ar[L.data.ar.length - 1],
      hamtad: L.data.kallor[0].hamtad
    });
  }

  S.initKallor = initKallor;
  S.initKortSagt = initKortSagt;
  S.initMeta = initMeta;
})();
