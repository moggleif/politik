/* Efter regionvalet — partiernas valsedlar till regionfullmäktige i Region
   Halland i nummerordning, och vad platserna blev.
   Läser docs/data-efter-regionvalet.json, byggd av
   scripts/build_efter_regionvalet.py ur data/regionfullmaktige/
   (Valmyndighetens valsedlar, ledamöter och ersättare, Region Hallands
   valbeslut).

   Reglagen är valet, partiet och – när partiet hade flera valsedlar –
   valsedeln. De ligger i adressen (?val=2022&parti=m&lista=2879). Tabellen
   har en rad per plats: plats, namn, RF, AU, RS, ordförande, vice
   ordförande. Cellernas tecken, platskartan och listan i text delas med
   kommunens sida, i efter-valet-vy.js (EV). */
(function () {
  "use strict";

  var K = window.KIS;
  var EV = window.EV;
  var el = K.el;
  var esc = K.esc;

  var DATAFIL = "data-efter-regionvalet.json";
  var data = null;

  var KONF = {
    namn: { fm: "RF", st: "RS", au: "AU" },
    lage: function (r) {
      return { fm: arLedamot(r) ? "ledamot" : (r.ersattare.length ? "ersättare" : null), st: r.styrelse, au: r.au };
    },
    platsText: platsText,
    vanster: 84
  };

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
    return "<tr" + (inteAktuell ? ' class="inte-aktuell"' : "") + ">" +
      '<th scope="row" class="plats">' + r.plats + "</th>" +
      "<td>" + namnCell(r, p) + "</td>" +
      '<td class="mitt">' + rfCell(r, p) + "</td>" +
      '<td class="mitt">' + EV.nivaCell(r.au, fm, upp, status) + "</td>" +
      '<td class="mitt">' + EV.nivaCell(r.styrelse, fm, upp, status) + "</td>" +
      "<td>" + EV.postCell(r.ordforande, false, fm, upp, status) + "</td>" +
      "<td>" + EV.postCell(r.vice, true, fm, upp, status) + "</td></tr>";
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

  function ritaParti(p, v, medAr, lista) {
    var id = "rubrik-" + p.kod + "-" + v.ar;
    var taggar = '<span class="tagg">' + p.mandat + " mandat</span>";
    if (p.listor.length > 1) taggar += ' <span class="tagg">' + p.listor.length + " valsedlar</span>";
    var rubrik = esc(p.namn) + (medAr ? " " + v.ar + ' <small class="liten">' + esc(v.mandatperiod) + "</small>" : "");
    var listor = visadeListor(p, lista).map(function (l) {
      return listrubrik(p, l, p.listor.indexOf(l)) + tabell(p, v, l);
    }).join("");
    return '<section class="parti-sektion" aria-labelledby="' + esc(id) + '">' +
      '<h2 id="' + esc(id) + '">' + rubrik + " " + taggar + "</h2>" +
      (medAr ? statusRad(v, true) + merOmVal(v) : "") +
      '<div class="kort">' + listor + okoppladeLista(p) + "</div></section>";
  }

  /* ---------- Platskartan och listan i text ---------- */

  function platsText(r) {
    var delar = [];
    if (r.vald) delar.push("ledamot i regionfullmäktige" + (r.personvald ? " (personvald)" : ""));
    if (r.intradde) delar.push("ledamot i regionfullmäktige från " + r.intradde.datum);
    if (r.avgick) delar.push("avgick " + r.avgick.datum);
    r.ersattare.forEach(function (e) { delar.push("ersättare " + e.ordning + " i grupp " + e.grupp); });
    if (r.au) delar.push(r.au === "ledamot" ? "AU" : "ersättare i AU");
    if (r.styrelse) delar.push(r.styrelse === "ledamot" ? "RS" : "ersättare i RS");
    r.ordforande.forEach(function (u) { delar.push("ordförande " + u.organ); });
    r.vice.forEach(function (u) { delar.push((u.ordning ? u.ordning + " " : "") + "vice ordförande " + u.organ); });
    return "Plats " + r.plats + (r.namn ? ", " + r.namn : "") + ": " + (delar.join(", ") || "inget av uppdragen");
  }

  /* En rad per val och valsedel: "2022" eller "2022 2/4" när partiet hade fyra. */
  function kartrader(kod) {
    var ut = [];
    data.val.forEach(function (v) {
      v.partier.filter(function (q) { return q.kod === kod; }).forEach(function (p) {
        p.listor.forEach(function (l, i) {
          ut.push({ etikett: v.ar + (v.uppdragStatus === "ejBeslutat" ? "†" : "") + (p.listor.length > 1 ? " " + (i + 1) + "/" + p.listor.length : ""),
            delvis: v.uppdragStatus !== "komplett", rader: l.rader, namn: p.namn });
        });
      });
    });
    return ut;
  }

  function utfallVal(v, p) {
    var t = "<h3>" + v.ar + ' <small class="liten">(mandatperioden ' + esc(v.mandatperiod) + ")</small></h3><ul class=\"utfall\">";
    t += "<li><strong>Regionfullmäktige:</strong> " + p.mandat + " mandat.</li>";
    p.listor.forEach(function (l) {
      var namn = p.listor.length > 1 ? "Valsedeln " + esc(l.listnamn) : "Listan";
      var vald = l.rader.filter(function (r) { return r.vald; }).map(function (r) { return r.plats; });
      t += "<li><strong>" + namn + ":</strong> " + (vald.length ? "valda från platserna " + EV.intervall(vald) : "ingen vald från den här valsedeln") + ".</li>";
      if (v.uppdragStatus === "komplett") {
        t += EV.organRad(l.rader, "styrelse", "RS") + EV.organRad(l.rader, "au", "AU") +
          EV.posterRad(l.rader, "ordforande", "Ordförande") + EV.posterRad(l.rader, "vice", "Vice ordförande");
      }
    });
    if (v.uppdragStatus === "ejBeslutat") t += "<li>Regionstyrelsen, utskotten och nämnderna är inte valda än.</li>";
    return t + "</ul>";
  }

  function utfallLista(kod) {
    return data.val.map(function (v) {
      var p = v.partier.filter(function (q) { return q.kod === kod; })[0];
      return p ? utfallVal(v, p) : "";
    }).join("");
  }

  function ritaPlatskarta(kod) {
    var sekt = el("sektion-platskarta");
    var rader = kod && kod !== "alla" ? kartrader(kod) : [];
    if (!rader.length) { sekt.hidden = true; return; }
    el("platskarta-rubrik").textContent = rader[0].namn + ": plats på listan och uppdrag, val för val";
    el("platskarta-innehall").innerHTML =
      '<div class="tabell-rull">' + EV.platskarta(rader, rader[0].namn + ": platserna på valsedlarna och vad de blev, en valsedel per rad", KONF) + "</div>" +
      EV.kartforklaring(KONF, "† inte beslutat än · 2/4 = valsedel 2 av 4 · Peka på en plats för namn och uppdrag.") +
      '<details class="ev-mer utfall-lista"><summary>Var på listan hamnade uppdragen? Val för val, i text</summary>' +
      utfallLista(kod) + "</details>";
    sekt.hidden = false;
  }

  /* ---------- Status och teckenförklaring ---------- */

  var STATUS = {
    komplett: { tagg: "Beslutat", text: "Uppdragen kommer ur regionfullmäktiges och regionstyrelsens valbeslut." },
    ejBeslutat: { tagg: "Inte beslutat", text: "Regionstyrelse, utskott och nämnder är inte valda än." }
  };

  function statusRad(v, medAr) {
    var st = STATUS[v.uppdragStatus];
    return '<p class="ev-status">' + (medAr ? "" : "<strong>Valet " + v.ar + "</strong> · mandatperioden " + esc(v.mandatperiod) + " ") +
      '<span class="tagg tagg-' + esc(v.uppdragStatus) + '">' + st.tagg + "</span> " + st.text + "</p>";
  }

  function kallLank(text, url) {
    return '<a href="' + K.sakerUrl(url) + '">' + esc(text) + "</a>";
  }

  function merOmVal(v) {
    var k = v.kallor;
    var punkter = [
      "Valsedlarna: " + kallLank("Valmyndighetens valsedlar", k.listor) + ". Ledamöterna och bytena under perioden: " +
        kallLank("Valmyndigheten", k.ledamoter.url) + " per " + esc(k.ledamoter.per) + ".",
      "Ersättarna i regionfullmäktige är " + kallLank("Valmyndighetens", k.ersattare.url) + " per " + esc(k.ersattare.per) +
        ", inte de ursprungligen utsedda. Ordningen gäller inom ersättargruppen."
    ];
    if (k.uppdrag.length) {
      punkter.push("Uppdragen: " + k.uppdrag.map(function (b) {
        return kallLank(b.organ + " " + b.datum + " § " + b.paragraf, b.url) + " (" + esc(b.rubrik) + ", s. " + b.sidor.join("–") + ")";
      }).join(" och ") + ". Byten efter besluten syns inte.");
    } else {
      punkter.push("Regionfullmäktige väljer regionstyrelse och nämnder vid sammanträdet 2026-12-09, och regionstyrelsen sina utskott därefter. Valberedningens förslag visas inte som uppdrag.");
    }
    return '<details class="ev-mer"><summary>Mer om valet ' + v.ar + "</summary><ul>" +
      punkter.map(function (t) { return "<li>" + t + "</li>"; }).join("") + "</ul></details>";
  }

  function teckenforklaring(vv) {
    var ejBeslutat = vv.some(function (v) { return v.uppdragStatus === "ejBeslutat"; });
    var poster = [
      ['<span class="ja">✓</span>', "ledamot"],
      ['<span class="liten">p</span>', "personvald"],
      ['<span class="liten">ers. 3</span>', "ersättare (ordning)"],
      ['<span class="nej">✗</span>', "inte aktuell"]
    ];
    if (ejBeslutat) poster.push(['<span class="vantar">·</span>', "inte beslutat än"]);
    poster.push(['<span class="osaker-koppling">(osäker koppling)</span>', "namnet stavas olika i källorna"]);
    return poster.map(function (x) {
      return '<li><span aria-hidden="true">' + x[0] + "</span> " + x[1] + "</li>";
    }).join("");
  }

  /* ---------- Sidan ---------- */

  function valda() {
    var ar = el("val-valjare").value;
    if (ar === "alla") return data.val;
    return [data.val.filter(function (v) { return String(v.ar) === ar; })[0] || data.val[0]];
  }

  /* Valsedelsväljaren syns bara när det valda partiet hade flera valsedlar. */
  function fyllListor() {
    var valjare = el("lista-valjare"), fore = valjare.value, parti = el("parti-valjare").value;
    var alt = [["alla", "Alla valsedlar"]];
    valda().forEach(function (v) {
      v.partier.filter(function (p) { return p.kod === parti && p.listor.length > 1; }).forEach(function (p) {
        p.listor.forEach(function (l) { alt.push([l.listnummer, l.listnamn + " (" + v.ar + ")"]); });
      });
    });
    valjare.innerHTML = "";
    EV.fyllValjare(valjare, alt);
    valjare.value = alt.some(function (a) { return a[0] === fore; }) ? fore : "alla";
    el("valj-lista").hidden = alt.length < 2;
  }

  function ritaOm() {
    fyllListor();
    var vv = valda(), flera = vv.length > 1;
    var parti = el("parti-valjare").value, lista = el("lista-valjare").value;
    el("val-forklaring").innerHTML = flera
      ? '<p class="ev-status"><strong>Alla val</strong>, det senaste först. Varje val har sin status över tabellen.</p>'
      : statusRad(vv[0], false) + merOmVal(vv[0]);
    el("teckenforklaring").innerHTML = teckenforklaring(vv);
    var ut = "";
    vv.forEach(function (v) {
      v.partier.filter(function (p) { return parti === "alla" || p.kod === parti; })
        .forEach(function (p) { ut += ritaParti(p, v, flera, lista); });
    });
    el("sektion-partier").innerHTML = ut || "<p>Partiet fick inga mandat i det här valet.</p>";
    ritaPlatskarta(parti);
  }

  function fyllReglage() {
    var vv = el("val-valjare");
    EV.fyllValjare(vv, data.val.map(function (v) { return [String(v.ar), v.ar + " (" + v.mandatperiod + ")"]; })
      .concat([["alla", "Alla val"]]));
    vv.value = "2022";
    EV.fyllValjare(el("parti-valjare"), EV.partiAlternativ(data.val));
    fyllListor();
  }

  function start(d) {
    data = d;
    fyllReglage();
    K.kopplaValjare(el("val-valjare"), "val", ritaOm);
    K.kopplaValjare(el("parti-valjare"), "parti", ritaOm);
    fyllListor();
    K.kopplaValjare(el("lista-valjare"), "lista", ritaOm);
    ritaOm();
    el("sektion-reglage").hidden = false;
    el("sektion-partier").hidden = false;
    el("om-sidan").hidden = false;
  }

  K.starta(DATAFIL, { init: start });
})();
