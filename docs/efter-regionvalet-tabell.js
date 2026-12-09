/* Efter regionvalet — tabellen för ett parti: en rad per plats på varje
   valsedel, med cellerna för regionfullmäktige (RF), arbetsutskottet (AU),
   regionstyrelsen (RS), ordförande och vice ordförande, och under den de
   personer som inte gick att koppla till en plats. Används av
   efter-regionvalet.js; tecknen i cellerna kommer ur efter-valet-vy.js (EV). */
(function () {
  "use strict";

  var EV = window.EV;
  var esc = window.KIS.esc;

  function arLedamot(r) { return r.vald || !!r.intradde; }

  function harUppdrag(r) { return !!(r.styrelse || r.au || r.ordforande.length || r.vice.length); }

  /* ---------- Cellerna ---------- */

  function liten(text, titel) {
    return '<span class="liten"' + (titel ? ' title="' + esc(titel) + '"' : "") + ">" + esc(text) + "</span>";
  }

  function ocksaPaText(r, p) {
    return r.ocksaPa.map(function (o) {
      var l = p.listor.filter(function (x) { return x.listnummer === o.lista; })[0];
      return "plats " + o.plats + " på " + (l ? l.listnamn + " (" + o.lista + ")" : o.lista);
    }).join(", ");
  }

  function namnCell(r, p) {
    var t = r.namn
      ? esc(r.namn)
      : '<span class="saknas" title="Kandidaten har inte lämnat samtycke till att namnet publiceras">Namnet visas inte</span>';
    if (r.osakra.length) t += ' <span class="osaker-koppling" title="' + esc(r.osakra.join("; ")) + '">(osäker koppling)</span>';
    if (r.uppgift) t += "<br>" + liten(r.uppgift);
    if (r.ocksaPa.length) t += "<br>" + liten("Står också som " + ocksaPaText(r, p));
    return t;
  }

  function ersText(e, p) {
    return "ers. " + e.ordning + (p.grupper > 1 ? ", grupp " + e.grupp : "");
  }

  /* RF: bock för ursprungligen vald (p = personvald), "från" för den som tagit
     över ett mandat, "avgick" för den som lämnat, och ersättarordningen. */
  function rfCell(r, p) {
    var delar = [];
    if (r.vald) delar.push(EV.ja() + (r.personvald ? " " + liten("p", "Personvald") : ""));
    if (r.intradde) delar.push(liten("ledamot från " + r.intradde.datum, r.intradde.efter ? "Efterträdde " + r.intradde.efter : ""));
    if (r.avgick) delar.push(liten("avgick " + r.avgick.datum, r.avgick.eftertradare ? "Efterträddes av " + r.avgick.eftertradare : ""));
    r.ersattare.forEach(function (e) { delar.push(liten(ersText(e, p), "Ersättare nummer " + e.ordning + " i ersättargrupp " + e.grupp)); });
    return delar.length ? delar.join("<br>") : EV.nej();
  }

  function rad(r, status, p) {
    var upp = harUppdrag(r);
    var fm = arLedamot(r);
    var inteAktuell = !fm && !r.ersattare.length && !upp && status !== "ejBeslutat";
    var U = { vald: fm, harUppdrag: upp, status: status };
    return "<tr" + (inteAktuell ? ' class="inte-aktuell"' : "") + ">" +
      '<th scope="row" class="plats">' + r.plats + "</th>" +
      "<td>" + namnCell(r, p) + "</td>" +
      '<td class="mitt">' + rfCell(r, p) + "</td>" +
      '<td class="mitt">' + EV.nivaCell(r.au, U) + "</td>" +
      '<td class="mitt">' + EV.nivaCell(r.styrelse, U) + "</td>" +
      "<td>" + EV.postCell(r.ordforande, false, U) + "</td>" +
      "<td>" + EV.postCell(r.vice, true, U) + "</td></tr>";
  }

  /* ---------- Ett parti, en eller flera valsedlar ---------- */

  function okoppladeLista(p) {
    if (!p.okopplade.length) return "";
    var skal = { saknas: "namnet finns inte på partiets valsedlar", tvetydig: "namnet passar flera platser" };
    return '<p class="liten utan-plats-rubrik">Kunde inte kopplas till en plats på valsedlarna:</p>' +
      '<ul class="liten utan-plats">' + p.okopplade.map(function (o) {
        return "<li>" + esc(o.namn) + " – " + esc(o.som) + " (" + skal[o.skal] + ")</li>";
      }).join("") + "</ul>";
  }

  function tabell(p, v, l) {
    var rader = l.rader.map(function (r) { return rad(r, v.uppdragStatus, p); }).join("");
    return '<div class="tabell-rull"><table class="efter-valet">' +
      '<caption class="dold">' + esc(p.namn) + " " + v.ar + ", valsedeln " + esc(l.listnamn) +
      ": i nummerordning, med vad varje plats blev</caption><thead><tr>" +
      '<th scope="col" class="plats">Plats</th><th scope="col">Namn</th>' +
      '<th scope="col" class="mitt">RF</th><th scope="col" class="mitt">AU</th>' +
      '<th scope="col" class="mitt">RS</th><th scope="col">Ordförande</th>' +
      '<th scope="col">Vice ordförande</th></tr></thead><tbody>' + rader + "</tbody></table></div>";
  }

  function listrubrik(p, l, i) {
    if (p.listor.length < 2) return "";
    return '<h3 class="ev-lista">Valsedel ' + (i + 1) + " av " + p.listor.length + ": " + esc(l.listnamn) +
      ' <small class="liten">(listnummer ' + esc(l.listnummer) + ")</small></h3>";
  }

  function visadeListor(p, lista) {
    var vald = p.listor.filter(function (l) { return l.listnummer === lista; });
    return vald.length ? vald : p.listor;
  }

  /* inledning: valets status, när flera val visas under varandra; annars tom. */
  function ritaParti(p, v, lista, inledning) {
    var medAr = !!inledning;
    var id = "rubrik-" + p.kod + "-" + v.ar;
    var taggar = '<span class="tagg">' + p.mandat + " mandat</span>";
    if (p.listor.length > 1) taggar += ' <span class="tagg">' + p.listor.length + " valsedlar</span>";
    var rubrik = esc(p.namn) + (medAr ? " " + v.ar + ' <small class="liten">' + esc(v.mandatperiod) + "</small>" : "");
    var listor = visadeListor(p, lista).map(function (l) {
      return listrubrik(p, l, p.listor.indexOf(l)) + tabell(p, v, l);
    }).join("");
    return '<section class="parti-sektion" aria-labelledby="' + esc(id) + '">' +
      '<h2 id="' + esc(id) + '">' + rubrik + " " + taggar + "</h2>" +
      inledning +
      '<div class="kort">' + listor + okoppladeLista(p) + "</div></section>";
  }

  function fullmaktigedelar(r) {
    var delar = [];
    if (r.vald) delar.push("ledamot i regionfullmäktige" + (r.personvald ? " (personvald)" : ""));
    if (r.intradde) delar.push("ledamot i regionfullmäktige från " + r.intradde.datum);
    if (r.avgick) delar.push("avgick " + r.avgick.datum);
    return delar;
  }

  function uppdragsdelar(r) {
    var delar = r.ersattare.map(function (e) { return "ersättare " + e.ordning + " i grupp " + e.grupp; });
    if (r.au) delar.push(r.au === "ledamot" ? "AU" : "ersättare i AU");
    if (r.styrelse) delar.push(r.styrelse === "ledamot" ? "RS" : "ersättare i RS");
    r.ordforande.forEach(function (u) { delar.push("ordförande " + u.organ); });
    r.vice.forEach(function (u) { delar.push((u.ordning ? u.ordning + " " : "") + "vice ordförande " + u.organ); });
    return delar;
  }

  function platsText(r) {
    var delar = fullmaktigedelar(r).concat(uppdragsdelar(r));
    return "Plats " + r.plats + (r.namn ? ", " + r.namn : "") + ": " + (delar.join(", ") || "inget av uppdragen");
  }

  window.EVR = { ritaParti: ritaParti, platsText: platsText, arLedamot: arLedamot };
})();
