/* Elevenkäter i Kungsbackas skolor.
   Läser docs/data-enkater.json, byggd av scripts/build_enkater.py.

   Två enkäter i samma diagram men skilda åt: Skolenkäten (blå, cirkel) och
   Göteborgsregionens regiongemensamma enkät (orange, triangel). Kommun- och
   rikesreferenserna är tunna linjer med egen punktform och streckning –
   ingen information bärs av färgen ensam.

   Linjer dras bara inom ett *segment*: byggskriptet delar varje serie där
   skalan eller frågorna ändrats, där ett värde är dolt eller där mer än två
   år saknas. Varje segment är en egen dataserie med spanGaps, så att Chart.js
   binder ihop punkterna inom segmentet (Skolenkäten görs vartannat år, och
   året emellan har ingen punkt) men aldrig över ett brott.

   Skriptet är delat i en fil per del (#131), från enkater-grund.js till
   enkater-kortsagt.js, som läses in i ordning före den här. Här står
   bara starten. */
(function () {
  "use strict";

  var K = window.KIS;
  var el = K.el;
  var S = window.ENKATSIDA;
  var L = S.lage;
  var DATAFIL = S.DATAFIL;
  var serierFor = S.serierFor;
  var grupperMedData = S.grupperMedData;
  var gruppNamn = S.gruppNamn;
  var ritaOversikt = S.ritaOversikt;
  var ritaSkola = S.ritaSkola;
  var ritaJamfor = S.ritaJamfor;
  var fyllOmradeValjare = S.fyllOmradeValjare;
  var kortSagt = S.kortSagt;
  var noter = S.noter;
  var kallor = S.kallor;

  /* ---------- Start ---------- */

  function lasIn(data) {
    L.data = data;
    L.ar = K.arsskala(L.data.ar);
    L.data.grupper.forEach(function (g) { L.grupp[g.id] = g; });
    L.data.skolor.forEach(function (s) { L.skola[s.id] = s; });
    L.data.omraden.forEach(function (o) { L.omrade[o.id] = o.namn; });
  }

  function gnamn(id) { return gruppNamn(L.grupp[id]); }

  /* Elever i åk 8 är förvalet när gruppen finns, annars den första. */
  function forval(lista) {
    return lista.indexOf("elever-ak8") !== -1 ? "elever-ak8" : lista[0];
  }

  function fyllOversikten(skolGrupper) {
    K.fyllValjare(el("grupp-valjare"), skolGrupper, gnamn);
    el("grupp-valjare").value = forval(skolGrupper);
    K.fyllValjare(el("huvudman-valjare"), ["alla", "kommunal", "fristående"],
      function (v) { return { alla: "Alla", kommunal: "Kommunala", "fristående": "Fristående" }[v]; });
    K.fyllValjare(el("skolform-valjare"), ["alla", "grundskola", "gymnasium"],
      function (v) { return { alla: "Alla", grundskola: "Grundskola", gymnasium: "Gymnasium" }[v]; });
    K.kopplaValjare(el("grupp-valjare"), "grupp", ritaOversikt);
    K.kopplaValjare(el("huvudman-valjare"), "huvudman", ritaOversikt);
    K.kopplaValjare(el("skolform-valjare"), "skolform", ritaOversikt);
  }

  function fyllSkolan(gid) {
    K.fyllValjare(el("skola-valjare"), L.data.skolor.map(function (s) { return s.id; }),
      function (id) { return L.skola[id].namn; });
    el("skola-valjare").value = L.skola.kollaskolan ? "kollaskolan" : L.data.skolor[0].id;
    K.fyllValjare(el("skolgrupp-valjare"), gid, gnamn);
    el("skolgrupp-valjare").value = forval(gid);
    K.kopplaValjare(el("skola-valjare"), "skola", ritaSkola);
    K.kopplaValjare(el("skolgrupp-valjare"), "sgrupp", ritaSkola);
  }

  function knapp(id, jamfor) {
    el(id).addEventListener("click", function () {
      K.urlSatt({ jamfor: jamfor() });
      ritaJamfor();
    });
  }

  function fyllJamforelsen(skolGrupper) {
    K.fyllValjare(el("jamforgrupp-valjare"), skolGrupper, gnamn);
    el("jamforgrupp-valjare").value = forval(skolGrupper);
    K.kopplaValjare(el("jamforgrupp-valjare"), "jgrupp", function () {
      fyllOmradeValjare();
      ritaJamfor();
    });
    fyllOmradeValjare();
    el("omrade-valjare").value = "trygghet";
    K.kopplaValjare(el("omrade-valjare"), "omrade", ritaJamfor);
    knapp("knapp-jamfor-rensa", function () { return "ingen"; });
    knapp("knapp-jamfor-alla", function () {
      return L.jamforRuta.map(function (r) { return r.id; }).join(",");
    });
    K.urlLyssna(ritaJamfor);
  }

  /* Grupperna där någon skola har svar i Skolenkäten. */
  function skolgrupper(grupper) {
    return grupper.filter(function (g) {
      return L.data.skolor.some(function (s) { return serierFor(s.id, g.id, "SI").length; });
    }).map(function (g) { return g.id; });
  }

  function fyllValjarna() {
    var grupper = grupperMedData();
    var skolGrupper = skolgrupper(grupper);
    fyllOversikten(skolGrupper);
    fyllSkolan(grupper.map(function (g) { return g.id; }));
    fyllJamforelsen(skolGrupper);
  }

  /* Sektionerna visas innan diagrammen ritas: ett diagram på en dold
     canvas får bredd noll. */
  function ritaForstaGangen() {
    ["oversikt", "skola", "jamfor", "ladda", "kallor", "om"].forEach(function (id) {
      el("sektion-" + id).hidden = false;
    });
    kortSagt();
    noter();
    kallor();
    ritaOversikt();
    ritaSkola();
    ritaJamfor();
    el("om-uppdaterad").textContent = "Datat på den här sidan hämtades " + (L.data.hamtad || "") + ".";
  }

  function start(data) {
    lasIn(data);
    K.visaMeta({
      kalla: "Skolinspektionen (Skolenkäten), Göteborgsregionen (regiongemensam elevenkät)",
      period: L.data.ar[0] + "–" + L.data.ar[1],
      senaste: String(L.data.ar[1]),
      hamtad: L.data.hamtad
    });
    fyllValjarna();
    ritaForstaGangen();
  }

  K.starta(DATAFIL, { init: start });
})();
