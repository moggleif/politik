/* Feriejobb — det delade: sidans data, måttens värden och talens text.
   Läggs på window.FERIESIDA och används av feriejobb-diagram.js,
   -tabeller.js, -text.js och feriejobb.js.

   Ett år där handlingarna anger olika tal har inget eget värde: ett
   lodstreck går från det lägsta till det högsta talet, och linjen går
   genom mitten av strecket utan att ha någon punkt där. Mitten är ingen
   uppgift, bara en förbindelse, och visas aldrig som ett tal. Sidan
   väljer aldrig ett av talen. */
(function () {
  "use strict";

  var K = window.KIS;
  var esc = K.esc;
  var talSv = K.talSv;

  var S = { data: null };

  function varde(matt, ar) { return S.data.varden[matt][String(ar)]; }

  /* "403 eller 422" där källorna säger olika, annars talet. */
  function talet(v) {
    return v.uppgifter.map(function (u) { return talSv(u.varde); }).join(" eller ");
  }

  /* Ett medelvärde med så många decimaler som källan gav: 4 är inte 4,00. */
  function medel(v) {
    var dec = String(v).split(".")[1];
    return talSv(v, dec ? dec.length : 0);
  }

  function fotnoter(nr) {
    return nr.map(function (n) {
      return '<a class="fotnot" href="#kalla-' + esc(n) + '" aria-label="Källa ' +
        esc(n) + '">[' + esc(n) + "]</a>";
    }).join("");
  }

  function upprakning(delar) {
    if (delar.length < 2) return delar.join("");
    return delar.slice(0, -1).join(", ") + " och " + delar[delar.length - 1];
  }

  function arMedOlika(matt) {
    return S.data.ar.filter(function (a) {
      var v = varde(matt, a);
      return v && v.olika;
    });
  }

  function senasteAr(matt) {
    var med = S.data.ar.filter(function (a) { return varde(matt, a); });
    return med[med.length - 1];
  }

  function talMedKallor(v) {
    if (!v) return "&ndash;";
    return v.uppgifter.map(function (u) {
      return '<span class="hel">' + talSv(u.varde) + " " + fotnoter(u.kallor) + "</span>";
    }).join(" eller ");
  }

  function arskullCell(n) {
    return n === null ? "<td>&ndash;</td>" : "<td>" + talSv(n) + "</td>";
  }

  S.varde = varde;
  S.talet = talet;
  S.medel = medel;
  S.fotnoter = fotnoter;
  S.upprakning = upprakning;
  S.arMedOlika = arMedOlika;
  S.senasteAr = senasteAr;
  S.talMedKallor = talMedKallor;
  S.arskullCell = arskullCell;
  window.FERIESIDA = S;
})();
