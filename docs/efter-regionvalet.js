/* Efter regionvalet — partiernas valsedlar till regionfullmäktige i Region
   Halland i nummerordning, och vad platserna blev.
   Läser docs/data-efter-regionvalet.json, byggd av
   scripts/build_efter_regionvalet.py ur data/regionfullmaktige/
   (Valmyndighetens valsedlar, ledamöter och ersättare, Region Hallands
   valbeslut).

   Reglagen är valet, partiet och – när partiet hade flera valsedlar –
   valsedeln. De ligger i adressen (?val=2022&parti=m&lista=2879). Tabellen
   har en rad per plats: plats, namn, RF, AU, RS, ordförande, vice
   ordförande; den ritas av efter-regionvalet-tabell.js (EVR). Cellernas
   tecken, platskartan och listan i text delas med kommunens sida, i
   efter-valet-vy.js (EV). */
(function () {
  "use strict";

  var K = window.KIS;
  var EV = window.EV;
  var EVR = window.EVR;
  var el = K.el;
  var esc = K.esc;

  var DATAFIL = "data-efter-regionvalet.json";
  var data = null;

  var KONF = {
    namn: { fm: "RF", st: "RS", au: "AU" },
    lage: function (r) {
      return { fm: EVR.arLedamot(r) ? "ledamot" : (r.ersattare.length ? "ersättare" : null), st: r.styrelse, au: r.au };
    },
    platsText: EVR.platsText,
    vanster: 84
  };

  /* ---------- Platskartan och listan i text ---------- */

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
        .forEach(function (p) { ut += EVR.ritaParti(p, v, lista, flera ? statusRad(v, true) + merOmVal(v) : ""); });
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
