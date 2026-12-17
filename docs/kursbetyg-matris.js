/* Kursbetygen i gymnasiet — avsnitt 2, alla program och kurser ett
   läsår, med antalet elever och vad en elev väger. */
(function () {
  "use strict";

  var K = window.KIS;
  var el = K.el;
  var esc = K.esc;
  var talSv = K.talSv;
  var S = window.KURSSIDA;
  var L = S.lage;

  /* Rutans ton i steg om fem procentenheter under 100. Talet står alltid
     i rutan; tonen förstärker bara. */
  function niva(v) {
    if (v === null || v === undefined) return "";
    return " class=\"kurs-niva-" + Math.min(4, Math.floor((100 - v) / 5)) + "\"";
  }

  function enElev(n) {
    return n ? talSv(100 / n, 1) : "&ndash;";
  }

  function rubrik() {
    return "<thead><tr><th scope=\"col\">Program</th><th scope=\"col\">Elever</th>" +
      "<th scope=\"col\">En elev <small>(enheter)</small></th>" +
      L.data.kurser.map(function (k) {
        return "<th scope=\"col\">" + esc(k.namn) + "</th>";
      }).join("") + "</tr></thead>";
  }

  function programrad(p, ar) {
    var n = S.antal(p, ar, false);
    return "<tr><th scope=\"row\">" + esc(p.namn) + "</th><td>" +
      (n === null ? ".." : talSv(n, 0)) + "</td><td>" + enElev(n) + "</td>" +
      L.data.kurser.map(function (k) {
        return "<td" + niva(S.andel(p, ar, k.id, false)) + ">" +
          S.andelCell(p, ar, k.id) + "</td>";
      }).join("") + "</tr>";
  }

  function riketrad(p, ar) {
    return "<tr class=\"riket\"><th scope=\"row\">Riket: " + esc(p.namn.toLowerCase()) +
      "</th><td>" + K.visaTal(S.antal(p, ar, true), 0) + "</td><td></td>" +
      L.data.kurser.map(function (k) {
        return "<td>" + K.visaTal(S.andel(p, ar, k.id, true), 1) + "</td>";
      }).join("") + "</tr>";
  }

  function ritaMatris() {
    var ar = Number(el("ar-valjare").value);
    var med = L.data.program.filter(function (p) { return p.varden[String(ar)]; });
    var riket = L.data.grupper.map(S.program);
    el("tabell-matris").innerHTML = rubrik() + "<tbody>" +
      med.map(function (p) { return programrad(p, ar); }).join("") +
      riket.map(function (p) { return riketrad(p, ar); }).join("") + "</tbody>";
    el("kalla-matris").textContent = "Källa: Skolverket, läsåret " + S.lasar(ar) +
      ". Kommunens egna skolor; de sista raderna är riket, vägt ur alla kommuner.";
  }

  function kopplaAr() {
    var valjare = el("ar-valjare");
    K.fyllValjare(valjare, L.data.ar.slice().reverse().map(String), S.lasar);
    valjare.value = String(S.sistaAr());
    K.kopplaValjare(valjare, "year", ritaMatris);
  }

  S.ritaMatris = ritaMatris;
  S.kopplaAr = kopplaAr;
})();
