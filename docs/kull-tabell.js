/* Från antagning till examen — tabellen över kullarna för det valda
   programmet. Skolverkets prickning (..) skiljs från uppgift saknas (–),
   och varje symbol bär sin orsak. */
(function () {
  "use strict";

  var K = window.KIS;
  var S = window.KULLSIDA;
  var el = K.el;
  var talSv = K.talSv;
  var esc = K.esc;

  function cellSaknas(text, symbol) {
    return '<abbr class="fanns-ej" title="' + text + '">' + symbol + "</abbr>";
  }

  function orsak(r, status) {
    return cellSaknas("Kullen " + esc(S.kullEtikett(r)) + ": " + status, "–");
  }

  function procent(v) { return v === null ? "–" : talSv(v, 1) + " %"; }

  function fyra(cell) {
    return "<td>" + cell + "</td><td>" + cell + "</td><td>" + cell + "</td><td>" + cell + "</td>";
  }

  var SEKRETESS = '<abbr class="sekretess" title="Färre än tio avgångselever – ' +
    'Skolverket redovisar inte värdet">..</abbr>';

  function antagningsCell(r) {
    return "<td>" + (r.antagning.status === "ok"
      ? talSv(r.antagning.medel, 1)
      : orsak(r, S.ANTAGNING_STATUS[r.antagning.status])) + "</td>";
  }

  /* Examenssidans fyra celler: talen, prickat eller saknas med orsak. */
  function examensCeller(r) {
    var e = r.examen;
    if (e.status === "sekretess") return fyra(SEKRETESS);
    if (e.status !== "ok") return fyra(orsak(r, S.EXAMEN_STATUS[e.status]));
    return "<td>" + (e.antal === null ? "–" : esc(e.antal)) + "</td>" +
      "<td>" + talSv(e.betygspoang, 1) + "</td>" +
      "<td>" + procent(e.andelExamen) + "</td>" +
      "<td>" + procent(e.andelGrundlBehorighet) + "</td>";
  }

  function kullrad(r) {
    return "<tr><td>" + esc(S.kullEtikett(r)) + "</td>" + antagningsCell(r) + examensCeller(r) + "</tr>";
  }

  function ritaTabell(p, rader) {
    el("tabell-kullar").innerHTML =
      "<caption>Kullarna för " + esc(p.etikett) + ": antagningen ställd mot " +
      "examen tre år senare. Meritvärdet (max 340) och betygspoängen (0–20) " +
      "har olika skalor och kan inte jämföras med varandra.</caption>" +
      "<thead><tr><th scope=\"col\">Kull</th>" +
      "<th scope=\"col\">Meritvärde vid antagningen</th>" +
      "<th scope=\"col\">Avgångselever</th>" +
      "<th scope=\"col\">Betygspoäng vid examen</th>" +
      "<th scope=\"col\">Andel med examen</th>" +
      "<th scope=\"col\">Andel med högskolebehörighet</th></tr></thead><tbody>" +
      rader.map(kullrad).join("") + "</tbody>";
    el("teckenforklaring-kullar").innerHTML =
      "<strong>..</strong> = färre än tio elever, Skolverket redovisar inte " +
      "värdet (sekretess). <strong>–</strong> = uppgift saknas: rapporten " +
      "saknas, programmet redovisas inte det året, eller kullen har inte " +
      "hunnit gå ut. Peka på symbolen för orsaken rad för rad.";
  }

  S.kullrad = kullrad;
  S.ritaTabell = ritaTabell;
})();
