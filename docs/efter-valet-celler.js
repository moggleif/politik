/* Efter valet — tabellens celler och platsens text. Delas med
   efter-valet-text.js och efter-valet.js genom window.EVSIDA. */
(function () {
  "use strict";

  var K = window.KIS;
  var EV = window.EV;
  var esc = K.esc;

  var KON = { K: "kvinna", M: "man" };

  /* Platsens slag i fullmäktige ("ledamot", "ersättare" eller null) och
     i KS och KSAU. Platskartans tecken och platsens text slås båda upp
     på det. */
  function lage(r) {
    return { fm: r.vald ? "ledamot" : (r.kfErsattare ? "ersättare" : null), st: r.ks, au: r.ksau };
  }

  var FM_TEXT = {
    ledamot: function () { return "ledamot i fullmäktige"; },
    "ersättare": function (r) { return "ersättare " + r.kfErsattare + " i fullmäktige"; }
  };

  function platsText(r) {
    var l = lage(r);
    var delar = [];
    if (l.fm) delar.push(FM_TEXT[l.fm](r));
    if (l.au) delar.push(EV.organText(l.au, "KSAU"));
    if (l.st) delar.push(EV.organText(l.st, "KS"));
    r.ordforande.forEach(function (u) { delar.push("ordförande " + u.organ); });
    r.vice.forEach(function (u) { delar.push((u.ordning ? u.ordning + " " : "") + "vice ordförande " + u.organ); });
    return "Plats " + r.plats + (r.namn ? ", " + r.namn : "") + ": " + (delar.join(", ") || "inget av uppdragen");
  }

  /* Kommunens benämningar och fält, för den delade visningen. */
  var KONF = {
    namn: { fm: "KF", st: "KS", au: "KSAU" },
    lage: lage,
    platsText: platsText
  };

  /* Namnet, märkt när det är en möjlig träff, och orten där
     Valmyndigheten angav den. */
  function kantNamn(r) {
    var mark = r.namnSakerhet === "möjlig"
      ? ' <span class="osaker" title="Namnet är framtaget ur protokollen och är en möjlig, inte en säker, träff">(osäker)</span>'
      : "";
    return esc(r.namn) + mark + (r.ort ? '<br><span class="liten">' + esc(r.ort) + "</span>" : "");
  }

  /* Det som är känt om en plats vars namn gallrats: uppgiften eller
     åldern, och könet. */
  function kandaUppgifter(r) {
    var delar = [];
    if (r.uppgift) delar.push(r.uppgift);
    else if (r.alder !== null && r.alder !== undefined) delar.push(r.alder + " år");
    if (KON[r.kon]) delar.push(KON[r.kon]);
    return delar;
  }

  function namnCell(r) {
    if (r.namn) return kantNamn(r);
    var delar = kandaUppgifter(r);
    return '<span class="saknas">Namn saknas</span>' +
      (delar.length ? '<br><span class="liten">' + esc(delar.join(", ")) + "</span>" : "");
  }

  /* KF: bock för ledamot, "ersättare N" (ersättarordningen) där Valmyndigheten
     har ersättarna (2022 och 2026), annars kryss. */
  function kfCell(r) {
    if (r.vald) return EV.ja();
    if (r.kfErsattare) return '<span class="liten" title="Ersättare nummer ' + r.kfErsattare + ' i fullmäktige">ers. ' + r.kfErsattare + "</span>";
    return EV.nej();
  }

  /* När bara KSAU återstår att välja är KSAU-cellen "inte beslutat än". */
  var KSAU_STATUS = { ksauVantar: "ejBeslutat" };

  function cellLage(r, status) {
    var harUppdrag = !!(r.ks || r.ksau || r.ordforande.length || r.vice.length);
    return { vald: r.vald, harUppdrag: harUppdrag, status: status };
  }

  function rad(r, status) {
    var U = cellLage(r, status);
    var Uau = cellLage(r, KSAU_STATUS[status] || status);
    var inteAktuell = !r.vald && !r.kfErsattare && !U.harUppdrag && status !== "ejBeslutat";
    return "<tr" + (inteAktuell ? ' class="inte-aktuell"' : "") + ">" +
      '<th scope="row" class="plats">' + r.plats + "</th>" +
      "<td>" + namnCell(r) + "</td>" +
      '<td class="mitt">' + kfCell(r) + "</td>" +
      '<td class="mitt">' + EV.nivaCell(r.ksau, Uau) + "</td>" +
      '<td class="mitt">' + EV.nivaCell(r.ks, U) + "</td>" +
      "<td>" + EV.postCell(r.ordforande, false, U) + "</td>" +
      "<td>" + EV.postCell(r.vice, true, U) + "</td></tr>";
  }

  window.EVSIDA = { KONF: KONF, lage: lage, platsText: platsText, namnCell: namnCell, rad: rad };
})();
