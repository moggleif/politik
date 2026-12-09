/* Grundskolans resurser — vad kommunen valde, inte vad skolan kostade.
   Läser docs/data-resurser.json, byggd av scripts/build_resurser.py ur
   Kolada (avvikelse, referenskostnad, budgetandel) och SCB (skolåldern).

   Sidans genomgående egenskap: ingenting prisomräknas. Varje mått är en
   jämförelse inom samma år, så inflationen finns i båda leden och tar ut
   sig själv. Det gäller alla fem diagrammen och ska inte brytas.

   Skriptet är delat i en fil per avsnitt (#133), från resurser-grund.js
   till resurser-kortsagt.js, som läses in i ordning före den här. Här
   står bara starten. */
(function () {
  "use strict";

  var K = window.KIS;
  var el = K.el;
  var S = window.RESURSSIDA;
  var L = S.lage;
  var DATAFIL = S.DATAFIL;
  var ritaAvvikelse = S.ritaAvvikelse;
  var ritaKronor = S.ritaKronor;
  var ritaReferens = S.ritaReferens;
  var ritaAndel = S.ritaAndel;
  var ritaDemografi = S.ritaDemografi;
  var ritaBnp = S.ritaBnp;
  var kortSagt = S.kortSagt;
  var visaKallor = S.visaKallor;

  /* ---------- Start ---------- */

  function start(inlast) {
    L.data = inlast;

    K.visaMeta({
      kalla: L.data.kalla,
      period: L.data.ar[0] + "–" + L.data.ar[L.data.ar.length - 1],
      senaste: String(L.data.ar[L.data.ar.length - 1]),
      hamtad: L.data.hamtad
    });

    /* Sektionerna öppnas först, sedan ritas de. Ett diagram som saknar
       underlag stänger sin egen sektion igen – ordningen spelar roll, en
       öppning efteråt skulle visa tomma rutor. */
    ["ingen-prisomrakning", "avvikelse", "kronor", "referens", "andel",
     "demografi", "bnp", "kallor", "om"].forEach(function (id) {
      var s = el("sektion-" + id);
      if (s) s.hidden = false;
    });

    [kortSagt, ritaAvvikelse, ritaKronor, ritaReferens, ritaAndel,
     ritaDemografi, ritaBnp, visaKallor].forEach(function (rita) { rita(); });

    var upp = el("om-uppdaterad");
    if (upp) {
      upp.textContent = "Nyckeltalen hämtades " + L.data.hamtad +
        " och befolkningen " + L.data.befolkningHamtad + ".";
    }
  }

  K.starta(DATAFIL, { init: start });
})();
