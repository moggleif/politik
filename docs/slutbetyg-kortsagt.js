/* Slutbetyg från Kungsbackas gymnasieskolor — källorna, "Kort sagt" och
   metadataraden. Alla slutbetyg-filer delar läget och hjälparna genom
   window.SLUTBETYGSIDA. */
(function () {
  "use strict";

  var K = window.KIS;
  var el = K.el;
  var talSv = K.talSv;
  var esc = K.esc;
  var S = window.SLUTBETYGSIDA;
  var L = S.lage;
  var typpoang = S.typpoang;

  /* ---------- Källor ---------- */

  function initKallor() {
    K.kallista("lista-kallor", L.data.kallor, function (k) {
      return {
        titel: k.rapportTitel,
        detalj: k.kalla,
        lankar: [[k.lokalFil, "Läs filen (CSV)"],
                 [k.kallaUrl, "Hämta från Skolverket"],
                 [k.statistikUrl, "Skolverkets statistik"]]
      };
    });
    el("sektion-kallor").hidden = false;
    el("om-uppdaterad").textContent =
      "Statistiken hämtades " + L.data.kallor[L.data.kallor.length - 1].hamtad +
      ". Sidan omfattar " + L.data.kallor.length + " läsår och " +
      L.data.skolor.length + " gymnasieskolor.";
  }

  /* Skolorna räknas upp i klartext, med den kortform som används i
     diagrammens etiketter. */
  function initSkollista() {
    var lista = L.data.skolor.map(function (s) {
      return s.namn === s.kort ? s.namn : s.namn + " (" + s.kort + ")";
    });
    el("lista-skolor").textContent = lista.join(", ") + ".";
  }

  /* ---------- Kort sagt ---------- */

  function punktOmfang() {
    return "Sidan följer <strong>" + L.data.utbildningar.length +
      " utbildningar</strong> på " +
      esc(L.data.skolor.map(function (s) { return s.namn; }).join(" och ")) +
      " genom " + L.data.ar.length + " läsår, " + esc(L.data.ar[0]) +
      "–" + esc(L.data.ar[L.data.ar.length - 1]) + ".";
  }

  function punktPoang(forsta, sista) {
    return "Genomsnittlig betygspoäng för avgångseleverna på de " +
      "nationella programmen var " +
      talSv(sista.betygspoang, 1) + " år " + esc(sista.ar) + ", mot " +
      talSv(forsta.betygspoang, 1) + " år " + esc(forsta.ar) + " (" +
      K.medTecken(sista.betygspoang - forsta.betygspoang, 1) + " på skalan 0–20).";
  }

  function punktExamen(forsta, sista) {
    if (sista.andelExamen === null || forsta.andelExamen === null) return null;
    return "Andelen avgångselever på de nationella programmen med " +
      "gymnasieexamen var <strong>" +
      talSv(sista.andelExamen, 1) + " %</strong> år " + esc(sista.ar) +
      ", mot " + talSv(forsta.andelExamen, 1) + " % år " + esc(forsta.ar) + ".";
  }

  function punktTyp() {
    var sistaAr = L.data.ar[L.data.ar.length - 1];
    var p = typpoang(L.data.perTyp, sistaAr);
    if (!p) return null;
    var a = p.hf, b = p.yp;
    return Math.abs(a - b) < 0.05
      ? "Skillnaden mellan högskoleförberedande program och yrkesprogram " +
        "var <strong>mindre än 0,05 betygspoäng</strong> " + esc(sistaAr) +
        " (" + talSv(a, 1) + " mot " + talSv(b, 1) + ", vägt per elev)."
      : "Skillnaden mellan högskoleförberedande program och yrkesprogram " +
        "var <strong>" + talSv(Math.abs(a - b), 1) + " betygspoäng</strong> " +
        esc(sistaAr) + " (" + talSv(a, 1) + " mot " + talSv(b, 1) +
        ", vägt per elev).";
  }

  /* Förändring per utbildning – urvalet är de utbildningar som har
     minst tre mätår. */
  function punktUtbildningar() {
    var langa = L.data.utbildningar.filter(function (u) {
      return u.forandring !== null && u.antalArMedPoang >= 3;
    });
    if (langa.length < 2) return null;
    var upp = langa.slice().sort(function (x, y) { return y.forandring - x.forandring; })[0];
    var ner = langa.slice().sort(function (x, y) { return x.forandring - y.forandring; })[0];
    var text = "";
    if (upp.forandring > 0) {
      text += "Mellan sitt första och sista mätår har <strong>" + esc(upp.namn) +
        "</strong> stigit mest i betygspoäng (+" + talSv(upp.forandring, 1) + ")";
    }
    if (ner.forandring < 0) {
      text += (text ? " och " : "Mellan sitt första och sista mätår har ") +
        "<strong>" + esc(ner.namn) + "</strong> sjunkit mest (−" +
        talSv(Math.abs(ner.forandring), 1) + ")";
    }
    return text ? text + " – bland utbildningar med minst tre mätår." : null;
  }

  function initKortSagt() {
    var medPoang = L.data.sammanfattning.filter(function (r) { return r.betygspoang !== null; });
    if (!medPoang.length) return;
    var forsta = medPoang[0], sista = medPoang[medPoang.length - 1];
    K.visaKortSagt([punktOmfang(), punktPoang(forsta, sista), punktExamen(forsta, sista),
      punktTyp(), punktUtbildningar()].filter(function (p) { return p !== null; }));
  }

  function initMeta() {
    K.visaMeta({
      kalla: "Skolverket, Utbildningsstatistik",
      period: L.data.ar[0] + "–" + L.data.ar[L.data.ar.length - 1],
      senaste: "avgångna " + L.data.ar[L.data.ar.length - 1],
      hamtad: L.data.kallor[L.data.kallor.length - 1].hamtad
    });
  }

  S.initKallor = initKallor;
  S.initSkollista = initSkollista;
  S.initKortSagt = initKortSagt;
  S.initMeta = initMeta;
})();
