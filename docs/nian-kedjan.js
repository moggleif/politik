/* Från nian till gymnasiet — avsnitt 3, kullkedjan. Alla nian-filer delar
   läget och hjälparna genom window.NIANSIDA. */
(function () {
  "use strict";

  var K = window.KIS;
  var el = K.el;
  var talSv = K.talSv;
  var esc = K.esc;
  var S = window.NIANSIDA;
  var L = S.lage;
  var pct = S.pct;
  var num = S.num;

  /* ---------- 3. Kullkedjan ---------- */

  var STATUSTEXT = {
    framtid: "<span title=\"Året har inte inträffat än\">–</span>",
    rapport_saknas: "<span title=\"Rapporten saknas för året\">–</span>"
  };

  function kedjecell(del, falt, formatera) {
    if (del.status !== "ok") return STATUSTEXT[del.status] || "–";
    return formatera(del[falt]);
  }

  function kedjerad(k) {
    return "<tr><th scope=\"row\">" + esc(k.lasarNian) + "</th><td>" +
      num(k.nian.meritvarde) + "</td><td>" +
      pct(k.nian.andelBehorigYrkes) + "</td><td>" +
      kedjecell(k.start, "antal", function (v) {
        return v === null ? ".." : talSv(v);
      }) + "</td><td>" +
      kedjecell(k.start, "examen3", pct) + "</td><td>" +
      esc(k.examensar) + "</td><td>" +
      kedjecell(k.examen, "betygspoang", num) + "</td><td>" +
      kedjecell(k.examen, "andelExamen", pct) + "</td></tr>";
  }

  function visaKedjetabell(kullar) {
    el("tabell-kedjan").innerHTML =
      "<thead><tr><th scope=\"col\">Ut ur nian</th>" +
      "<th scope=\"col\">Meritvärde</th>" +
      "<th scope=\"col\">Behöriga till yrkesprogram</th>" +
      "<th scope=\"col\">Nybörjare på gymnasiet</th>" +
      "<th scope=\"col\">Examen inom 3 år</th>" +
      "<th scope=\"col\">Examensår</th>" +
      "<th scope=\"col\">Betygspoäng vid examen</th>" +
      "<th scope=\"col\">Andel med examen</th></tr></thead><tbody>" +
      kullar.map(kedjerad).join("") + "</tbody>";
  }

  /* Kullarna som har alla tre mätpunkterna. */
  function helaKullar(kullar) {
    return kullar.filter(function (x) {
      return x.start.status === "ok" && x.examen.status === "ok";
    });
  }

  function visaKedjetext(k) {
    var f = k[0], s = k[k.length - 1];
    el("slutsats-kedjan").innerHTML =
      "<p><strong>" + k.length + "</strong> årskullar har alla tre " +
      "mätpunkterna: de som gick ut nian " + esc(f.ar) + "–" + esc(s.ar) + ". " +
      "Mellan den första och den sista av dem gick andelen behöriga i nian " +
      "från " + pct(f.nian.andelBehorigYrkes) + " till " +
      pct(s.nian.andelBehorigYrkes) + ", och andelen som tog examen inom tre " +
      "år från " + pct(f.start.examen3) + " till " + pct(s.start.examen3) +
      ". Måtten har olika skalor och olika urval, och de tre mätpunkterna " +
      "följer inte samma individer.</p>";
  }

  function ritaKedjan() {
    visaKedjetabell(L.data.kullar);
    var k = helaKullar(L.data.kullar);
    if (k.length) visaKedjetext(k);
  }

  S.helaKullar = helaKullar;
  S.ritaKedjan = ritaKedjan;
})();
