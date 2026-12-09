/* Platser på gymnasieprogrammen — avsnitt 3, platserna sammanlagt. Alla
   platser-filer delar läget och hjälparna genom window.PLATSSIDA. */
(function () {
  "use strict";

  var K = window.KIS;
  var el = K.el;
  var talSv = K.talSv;
  var S = window.PLATSSIDA;
  var L = S.lage;
  var arsskala = S.arsskala;
  var markeringar = S.markeringar;
  var stapelDiagram = S.stapelDiagram;

  /* ---------- Avsnitt 3: platserna sammanlagt ---------- */

  /* Summan av platserna per år, null för ett år utan beslut. */
  function platserPerAr(ar) {
    return ar.map(function (a) {
      var r = L.data.sammanfattning.filter(function (s) { return s.ar === a; })[0];
      return r ? r.platser : null;
    });
  }

  function totalEtikett(DATA) {
    return function (it) {
      var r = DATA.sammanfattning[it.dataIndex];
      var t = [talSv(it.parsed.y) + " platser på " +
        talSv(r.antalProgram) + " program"];
      if (r.platserOvrigt !== null) {
        t.push("Därutöver " + talSv(r.platserOvrigt) +
          " platser utanför programmen");
      }
      return t;
    };
  }

  function ritaTotal() {
    var ar = arsskala();
    stapelDiagram("diagram-total", {
      ar: ar,
      varden: platserPerAr(ar),
      etikettSerie: "Platser på de nationella programmen och IB",
      ytitel: "Antal platser",
      markeringar: markeringar(),
      etikett: totalEtikett(L.data)
    });
    el("kalla-total").textContent =
      "Summan av platserna på de nationella programmen och International " +
      "Baccalaureate, båda skolorna. Anpassade gymnasieskolan, " +
      "lärlingsprogrammet och individuellt alternativ ingår inte – de " +
      "redovisas bara i en del av handlingarna.";
  }

  S.platserPerAr = platserPerAr;
  S.ritaTotal = ritaTotal;
})();
