/* Slutbetyg per ämne i årskurs 9 — avsnitt 4, skillnaden mellan flickor
   och pojkar. Alla amnen-filer delar läget och hjälparna genom
   window.AMNESSIDA. */
(function () {
  "use strict";

  var K = window.KIS;
  var FARG = K.FARG;
  var el = K.el;
  var talSv = K.talSv;
  var esc = K.esc;
  var S = window.AMNESSIDA;
  var sistaAr = S.sistaAr;
  var lasar = S.lasar;
  var cell = S.cell;
  var rangordnadeAmnen = S.rangordnadeAmnen;
  var basOptions = S.basOptions;
  var hittaAmne = S.hittaAmne;

  /* ---------- 4. Skillnaden mellan flickor och pojkar ---------- */

  var konEtikett = function (it) {
    var v = it.parsed.x;
    return K.medTecken(v, 1) + K.riktning(v, 1, {
      upp: " till flickornas fördel",
      ner: " till pojkarnas fördel",
      noll: ", ingen skillnad"
    });
  };

  function konOptions() {
    var opt = basOptions("Flickornas betygspoäng minus pojkarnas", konEtikett, true);
    opt.scales.x.grid.color = function (c) {
      return c.tick.value === 0 ? FARG.baseline : FARG.grid;
    };
    return opt;
  }

  function ritaKondiagram(rader) {
    var ctx = el("diagram-kon");
    ctx.parentElement.style.height = (90 + rader.length * 26) + "px";
    new Chart(ctx, {
      type: "bar",
      data: {
        labels: rader.map(function (r) { return r.namn; }),
        datasets: [{
          label: "Skillnad",
          data: rader.map(function (r) { return r.v; }),
          /* Tvåpolig skala kring noll: åt vilket håll skillnaden lutar. */
          backgroundColor: rader.map(function (r) {
            return r.v >= 0 ? K.PALETT[1] : K.PALETT[0];
          }),
          borderWidth: 0, borderRadius: 4, borderSkipped: false
        }]
      },
      options: konOptions()
    });
  }

  function konslutsats(rader, ar) {
    var flick = rader.filter(function (r) { return r.v > 0; }).length;
    return "<p>Av " + rader.length + " redovisade ämnen läsåret " + esc(lasar(ar)) +
      " hade flickorna högre betygspoäng i <strong>" + flick + "</strong>. " +
      "Störst är skillnaden i " + esc(rader[0].namn.toLowerCase()) + " (" +
      K.medTecken(rader[0].v, 1) + " poäng).</p>";
  }

  function konrad(r, ar) {
    var a = hittaAmne(r.namn);
    return "<tr><th scope=\"row\">" + esc(r.namn) + "</th><td>" +
      talSv(cell(a, ar, "betygspoangFlickor"), 1) + "</td><td>" +
      talSv(cell(a, ar, "betygspoangPojkar"), 1) + "</td><td>" +
      K.medTecken(r.v, 1) + "</td></tr>";
  }

  /* Ritar avsnittet och svarar om det fanns något att rita. */
  function ritaKon() {
    var ar = sistaAr();
    var rader = rangordnadeAmnen(ar, "konsskillnad");
    if (!rader.length) return false;
    ritaKondiagram(rader);
    el("kalla-kon").textContent =
      "Källa: Skolverket, läsåret " + lasar(ar) +
      ". Stapel åt höger = flickorna har högre betygspoäng.";
    el("slutsats-kon").innerHTML = konslutsats(rader, ar);
    el("tabell-kon").innerHTML =
      "<thead><tr><th scope=\"col\">Ämne</th><th scope=\"col\">Flickor</th>" +
      "<th scope=\"col\">Pojkar</th><th scope=\"col\">Skillnad</th></tr></thead><tbody>" +
      rader.map(function (r) { return konrad(r, ar); }).join("") + "</tbody>";
    return true;
  }

  S.ritaKon = ritaKon;
})();
