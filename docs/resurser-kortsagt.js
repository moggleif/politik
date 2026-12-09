/* Grundskolans resurser — "Kort sagt" och källorna. Alla resurser-filer
   delar läget och hjälparna genom window.RESURSSIDA. */
(function () {
  "use strict";

  var K = window.KIS;
  var el = K.el;
  var talSv = K.talSv;
  var esc = K.esc;
  var sakerUrl = K.sakerUrl;
  var S = window.RESURSSIDA;
  var L = S.lage;
  var KUNGSBACKA = S.KUNGSBACKA;
  var RIKET = S.RIKET;
  var omrade = S.omrade;
  var medTecken = S.medTecken;
  var motRiket = S.motRiket;
  var bnpAr = S.bnpAr;

  /* ---------- Kort sagt, källor och metadata ---------- */

  function punktAvvikelse(avv) {
    return "År " + esc(avv.sistaAr) + " låg Kungsbacka <strong>" +
      talSv(Math.abs(avv.sista), 1) + "&nbsp;%</strong> " +
      K.riktning(avv.sista, 1, { upp: "över", ner: "under", noll: "från" }) +
      " sin referenskostnad för " +
      "grundskolan – det utjämningssystemet räknar fram att en kommun med " +
      "den här strukturen förväntas lägga.";
  }

  function punktKronor(mkr) {
    if (!mkr) return null;
    return "I pengar motsvarar det <strong>" +
      talSv(Math.abs(mkr.sista), 1) + " miljoner kronor</strong>.";
  }

  function punktUtveckling(avv) {
    return "Avvikelsen har gått från " + medTecken(avv.forsta, 1) +
      "&nbsp;% (" + esc(avv.forstaAr) + ") till " + medTecken(avv.sista, 1) +
      "&nbsp;% (" + esc(avv.sistaAr) + "). Kostnadsutjämningen byggdes om " +
      "2014 och 2020, vilket flyttar avvikelsen utan att kommunen gjort något.";
  }

  function punktAndel(kb, ri) {
    if (!kb) return null;
    return "Grundskolan tog <strong>" + talSv(kb.sista, 1) +
      "&nbsp;%</strong> av kommunens driftkostnad " + esc(kb.sistaAr) +
      motRiket(kb, ri) + ".";
  }

  function punktDemografi(j) {
    if (!j) return null;
    var sista = j.ar[j.ar.length - 1];
    return "Skolans andel av budgeten och skolålderns andel av " +
      "befolkningen står " + esc(sista) + " på index " +
      talSv(j.budgetandel[String(sista)], 1) + " respektive " +
      talSv(j.barnandel[String(sista)], 1) + " (" + esc(j.basAr) +
      " = 100) – men de har gått isär och mötts igen under vägen, " +
      "vilket syns i diagrammet.";
  }

  function punktBnp(b) {
    var ar = bnpAr(b);
    if (!ar.length) return null;
    var sista = ar[ar.length - 1];
    return "I hela riket tog grundskolan <strong>" +
      talSv(b[String(sista)].andel, 2) + "&nbsp;%</strong> av " +
      "BNP år " + esc(sista) + ". Den nivån är avvikelsen " +
      "blind för – referenskostnaden räknas fram ur kommunernas egna " +
      "utgifter.";
  }

  function kortSagt() {
    var avv = omrade("avvikelseProcent", KUNGSBACKA);
    var kb = omrade("andelDrift", KUNGSBACKA);
    var punkter = [
      punktAvvikelse(avv),
      punktKronor(omrade("avvikelseMkr", KUNGSBACKA)),
      punktUtveckling(avv),
      punktAndel(kb, omrade("andelDrift", RIKET)),
      punktDemografi(L.data.jamforelse),
      punktBnp(L.data.andelAvBnp),
      "Inga belopp på sidan är inflationsjusterade – varje mått " +
        "jämför inom samma år, så frågan uppstår aldrig."
    ];
    K.visaKortSagt(punkter.filter(function (p) { return p !== null; }));
  }

  /* En källa i listan: länkad när adressen är säker, annars bara namnet. */
  function kallpost(url, namn, resten) {
    var u = sakerUrl(url);
    return "<li>" + (u ? '<a href="' + u + '">' + esc(namn) + "</a>" : esc(namn)) +
      " &ndash; " + resten + "</li>";
  }

  function visaKallor() {
    var lista = el("lista-kallor");
    if (!lista) return;
    var d = L.data;
    var rader = [
      kallpost(d.kallaUrl, d.kalla, "hämtat ur Koladas öppna API " + esc(d.hamtad) + "."),
      kallpost(d.befolkningKallaUrl, d.befolkningKalla,
        esc(d.befolkningMatt) + ", hämtat " + esc(d.befolkningHamtad) + ".")
    ];
    if (d.bnpKalla) {
      rader.push(kallpost(d.bnpKallaUrl, d.bnpKalla, "BNP i löpande priser och " +
        "rikets folkmängd, hämtat " + esc(d.bnpHamtad) + "."));
    }
    (d.reformer || []).forEach(function (r) {
      rader.push(kallpost(r.kallaUrl, r.kalla, "markeras i diagrammen."));
    });
    lista.innerHTML = rader.join("");
  }

  S.kortSagt = kortSagt;
  S.visaKallor = visaKallor;
})();
