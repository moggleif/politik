/* Kostnad per elev i grundskolan — "Kort sagt" och källorna. Alla
   kostnader-filer delar läget och hjälparna genom window.KOSTNADSSIDA. */
(function () {
  "use strict";

  var K = window.KIS;
  var el = K.el;
  var talSv = K.talSv;
  var esc = K.esc;
  var S = window.KOSTNADSSIDA;
  var L = S.lage;
  var KUNGSBACKA = S.KUNGSBACKA;
  var RIKET = S.RIKET;
  var omrade = S.omrade;
  var cell = S.cell;
  var kronor = S.kronor;

  /* ---------- Kort sagt och metadata ---------- */

  function mattetMed(nyckel) {
    var funnen = null;
    L.data.kostnadPerElev.forEach(function (m) {
      if (m.nyckel === nyckel) funnen = m;
    });
    return funnen;
  }

  function punktKostnad(kb) {
    return "År " + esc(kb.sistaAr) + " kostade en elev i Kungsbackas " +
      "egna grundskolor <strong>" + kronor(kb.sista) + "</strong>.";
  }

  /* Jämförelsen över tid görs på det första år båda områdena har, så
     att kommunens och rikets förändring avser samma period. */
  function punktOkning(kb, ri) {
    if (!ri) return null;
    var from = ri.forstaAr;
    var kbFrom = cell(kb, from, "fast"), kbTill = cell(kb, kb.sistaAr, "fast");
    var riFrom = cell(ri, from, "fast"), riTill = cell(ri, ri.sistaAr, "fast");
    return "I fasta priser har kostnaden per elev stigit <strong>" +
      talSv(100 * (kbTill / kbFrom - 1), 1) + "&nbsp;%</strong> i " +
      "Kungsbacka sedan " + esc(from) + ". I riket steg den " +
      talSv(100 * (riTill / riFrom - 1), 1) + "&nbsp;% under samma år.";
  }

  function punktMotRiket(kb, ri) {
    var diff = ri ? cell(kb, kb.sistaAr, "motRiket") : null;
    if (diff === null) return null;
    return "Kungsbacka ligger <strong>" + talSv(Math.abs(diff), 1) +
      "&nbsp;%</strong> " + K.riktning(diff, 1, { upp: "över", ner: "under", noll: "från" }) +
      " riket " + esc(kb.sistaAr) + ".";
  }

  function punktHemkommun(hemkommun) {
    if (!hemkommun) return null;
    var h = omrade(hemkommun, KUNGSBACKA);
    return "Räknat på de elever som <em>bor</em> i kommunen &ndash; " +
      "alltså med ersättningen till fristående skolor och andra kommuner " +
      "inräknad &ndash; var kostnaden " + kronor(h.sista) + " per elev " +
      esc(h.sistaAr) + ".";
  }

  function kortSagt() {
    var kommunal = mattetMed("kommunal");
    var kb = omrade(kommunal, KUNGSBACKA), ri = omrade(kommunal, RIKET);
    var punkter = [
      punktKostnad(kb),
      punktOkning(kb, ri),
      punktMotRiket(kb, ri),
      punktHemkommun(mattetMed("hemkommun")),
      "Alla belopp är omräknade till " + esc(L.data.prisniva) +
        " års prisnivå med konsumentprisindex."
    ];
    K.visaKortSagt(punkter.filter(function (p) { return p !== null; }));
  }

  function visaKallor() {
    var lista = el("lista-kallor");
    if (!lista) return;
    var d = L.data;
    lista.innerHTML =
      "<li>" + K.lankadKalla(d.kallaUrl, d.kalla) +
      " &ndash; hämtat ur Koladas öppna API " + esc(d.hamtad) + ".</li>" +
      "<li>" + K.lankadKalla(d.kpiKallaUrl, d.kpiKalla) +
      " &ndash; " + esc(d.kpiMatt) + ", hämtat " + esc(d.kpiHamtad) +
      " och använt för omräkningen till " + esc(d.prisniva) +
      " års prisnivå.</li>";
  }

  S.kortSagt = kortSagt;
  S.punktMotRiket = punktMotRiket;
  S.visaKallor = visaKallor;
})();
