/* Grundskolorna i årskurs 9 — senaste läsåret och skolornas enheter. Alla
   grundskolor-filer delar läget och hjälparna genom window.SKOLSIDA. */
(function () {
  "use strict";

  var K = window.KIS;
  var el = K.el;
  var esc = K.esc;
  var S = window.SKOLSIDA;
  var L = S.lage;
  var MATT = S.MATT;
  var sistaAr = S.sistaAr;
  var lasar = S.lasar;
  var vardet = S.vardet;
  var text = S.text;
  var huvudmannaNamn = S.huvudmannaNamn;

  /* ---------- Senaste läsåret ---------- */

  function ritaSenaste() {
    var ar = sistaAr();
    var rader = L.data.skolor.filter(function (s) { return !!s.varden[String(ar)]; })
      .sort(function (x, y) {
        return vardet(y, ar, "meritvarde") - vardet(x, ar, "meritvarde");
      });
    var yrkes = MATT[0], merit = MATT[4];
    el("senaste-lasar").textContent = lasar(ar);
    el("tabell-senaste").innerHTML =
      "<thead><tr><th scope=\"col\">Skola</th><th scope=\"col\">Huvudman</th>" +
      "<th scope=\"col\">Elever</th><th scope=\"col\">Behöriga till yrkesprogram</th>" +
      "<th scope=\"col\">Meritvärde</th></tr></thead><tbody>" +
      L.data.snitt.map(function (s) { return [s, s.namn + " (snitt)", "Snitt"]; })
        .concat(rader.map(function (s) { return [s, s.namn, huvudmannaNamn(s)]; }))
        .map(function (par) {
        var s = par[0];
        var post = s.varden[String(ar)];
        return "<tr><th scope=\"row\">" + esc(par[1]) + "</th><td>" +
          esc(par[2]) + "</td><td>" +
          (post.antal === null ? ".." : esc(post.antal)) + "</td><td>" +
          esc(text(post.behorigYrkes, yrkes)) + "</td><td>" +
          esc(text(post.meritvarde, merit)) + "</td></tr>";
      }).join("") + "</tbody>";
    el("kalla-senaste").textContent =
      "Källa: Skolverket, läsåret " + lasar(ar) + ". Skolor med flera enheter: " +
      "elevviktat medelvärde av enheterna.";
  }

  /* ---------- Vilka enheter ingår i vilken skola ---------- */

  function ritaSkolor() {
    el("lista-skolor").innerHTML = L.data.skolor.map(function (s) {
      var enheter = s.enheter.map(function (e) {
        return e.namn + " (" + e.kod + ", " + e.forstaAr +
          (e.forstaAr === e.sistaAr ? "" : "–" + e.sistaAr) + ")";
      }).join("; ");
      var fore = s.foregangare.map(function (f) {
        return L.skola[f.id].namn + " – " +
          (f.bekraftad ? "" : "gissning: ") + f.anm;
      }).join(" ");
      var lankar = [];
      if (s.kalla) lankar.push([s.kalla, "Kommunens pressmeddelande"]);
      s.foregangare.forEach(function (f) {
        if (f.kalla) lankar.push([f.kalla, "Källa: " + L.skola[f.id].namn]);
      });
      return K.kallpost({
        titel: s.namn,
        detalj: huvudmannaNamn(s) + ", utgångsåren " + s.forstaAr + "–" +
          s.sistaAr + ". Skolenheter: " + enheter + "." +
          (s.anm ? " " + s.anm : "") +
          (fore ? " Föregångare: " + fore : ""),
        lankar: lankar
      });
    }).join("");
  }

  S.ritaSenaste = ritaSenaste;
  S.ritaSkolor = ritaSkolor;
})();
