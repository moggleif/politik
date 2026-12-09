/* Efter valet — visningen som kommunens och regionens sida delar.

   efter-valet.js (kommunfullmäktige i Kungsbacka) och efter-regionvalet.js
   (regionfullmäktige i Region Halland) visar samma sak: en lista i
   nummerordning och vad varje plats blev. Här ligger det som inte beror på
   vilket fullmäktige det gäller: cellernas tecken, platskartan (SVG byggd
   här, utan Chart.js) och listan i text under den. Benämningarna – KF, KS
   och KSAU eller RF, RS och AU – och vilka fält i datat som bär dem kommer
   från sidan som anropar, i ett objekt `konf`:

     konf.namn  { fm: "KF", st: "KS", au: "KSAU" }  förkortningarna
     konf.lage  function (rad) -> { fm: "ledamot"|"ersättare"|null,
                                    st, au: "ledamot"|"ersättare"|null }
     konf.platsText  function (rad) -> pekrutans text för en plats i kartan
     konf.vanster    kartans vänstermarginal för radetiketterna (valfri)

   Ordförande och vice ordförande ligger i båda datafilerna som
   `ordforande` och `vice` och läses direkt. */
(function () {
  "use strict";

  var esc = window.KIS.esc;

  /* ---------- Cellerna ---------- */

  function ja() {
    return '<span class="ja" aria-hidden="true">✓</span><span class="dold">Ja</span>';
  }

  function nej() {
    return '<span class="nej" aria-hidden="true">✗</span><span class="dold">Nej</span>';
  }

  function vantar() {
    return '<span class="vantar" aria-hidden="true">·</span><span class="dold">Inte beslutat än</span>';
  }

  /* Styrelsen och arbetsutskottet: grön bock för ledamot (även ordförande
     och vice), "ersättare" som text. */
  /* Radens läge för cellerna: U har vald (ledamot i fullmäktige),
     harUppdrag och status (valets uppdragsstatus). En tom cell är "inte
     aktuell" (kryss) bara när platsen inte blev något alls. */
  function tomCell(U) {
    return !U.vald && !U.harUppdrag ? nej() : "";
  }

  function nivaCell(niva, U) {
    if (U.status === "ejBeslutat") return vantar();
    if (niva === "ledamot") return ja();
    if (niva === "ersättare") return '<span class="liten" title="Ersättare">ers.</span>';
    return tomCell(U);
  }

  function organLista(lista, medOrdning) {
    return lista.map(function (u) {
      var t = esc(u.organ);
      if (medOrdning && u.ordning) t += ' <span class="liten">(' + esc(u.ordning) + ")</span>";
      if (u.senare) t += '<span class="senare" title="Syns först vid ett senare möte: ett byte under perioden"> *</span>';
      return t;
    }).join("<br>");
  }

  function postCell(lista, medOrdning, U) {
    if (U.status === "ejBeslutat") return vantar();
    if (lista.length) return organLista(lista, medOrdning);
    return tomCell(U);
  }

  /* ---------- Platskartan: ett parti, en rad per lista ---------- */

  var PK = { steg: 16, vanster: 58, radh: 44, topp: 14 };

  /* En plats i kartan: ring = plats på listan, fylld = ledamot i fullmäktige,
     streckad = ersättare i fullmäktige; fyrkant = styrelsen (streckad =
     ersättare), romb = arbetsutskottet, triangel uppåt = ordförande, triangel
     nedåt = vice ordförande. Varje form har sin egen färgklass, men formen
     bär informationen. */
  /* Klassen slås upp på platsens slag i organet ("ledamot", "ersättare"
     eller null), som konf.lage avgör; samma slag ger texten i
     organText. */
  var FM_KLASS = { ledamot: "pk-kf", "ersättare": "pk-kf-ers" };
  var ERS_KLASS = { "ersättare": " pk-ers" };

  function organText(slag, namn) {
    return slag === "ledamot" ? namn : "ersättare i " + namn;
  }

  function rutor(l, x, y) {
    var g = "";
    if (l.st) g += '<rect class="pk-ks' + (ERS_KLASS[l.st] || "") + '" x="' + (x - 6.5) + '" y="' + (y - 6.5) + '" width="13" height="13"/>';
    if (l.au) g += '<path class="pk-ksau' + (ERS_KLASS[l.au] || "") + '" d="M' + x + " " + (y - 9) + "L" + (x + 9) + " " + y + "L" + x + " " + (y + 9) + "L" + (x - 9) + " " + y + 'Z"/>';
    return g;
  }

  function trianglar(r, x, y) {
    var g = "";
    if (r.ordforande.length) g += '<path class="pk-ordf" d="M' + x + " " + (y - 16) + "l4.5 7h-9z" + '"/>';
    if (r.vice.length) g += '<path class="pk-vice" d="M' + x + " " + (y + 16) + "l4.5 -7h-9z" + '"/>';
    return g;
  }

  function platsGlyf(r, x, y, konf) {
    var l = konf.lage(r);
    return '<g class="pk-plats"><title>' + esc(konf.platsText(r)) + "</title>" +
      rutor(l, x, y) + trianglar(r, x, y) +
      '<circle class="' + (FM_KLASS[l.fm] || "pk-tom") + '" cx="' + x + '" cy="' + y + '" r="3.5"/></g>';
  }

  /* rad: { etikett, delvis, rader } – en lista, en rad i kartan. */
  function kartRad(rad, i, konf) {
    var v = konf.vanster || PK.vanster;
    var y = PK.topp + i * PK.radh + PK.radh / 2;
    var ut = '<g class="pk-rad' + (rad.delvis ? " pk-delvis" : "") + '"><text class="pk-ar" x="' + (v - 10) + '" y="' + (y + 4) + '" text-anchor="end">' + esc(rad.etikett) + "</text>";
    ut += '<line class="pk-linje" x1="' + v + '" y1="' + y + '" x2="' + (v + (rad.rader.length - 1) * PK.steg) + '" y2="' + y + '"/>';
    rad.rader.forEach(function (r, k) { ut += platsGlyf(r, v + k * PK.steg, y, konf); });
    return ut + "</g>";
  }

  function axel(maxN, y, v) {
    var ut = "";
    for (var n = 1; n <= maxN; n += (n === 1 ? 4 : 5)) {
      ut += '<text class="pk-axel" x="' + (v + (n - 1) * PK.steg) + '" y="' + y + '" text-anchor="middle">' + n + "</text>";
    }
    return ut + '<text class="pk-axel" x="' + (v - 10) + '" y="' + y + '" text-anchor="end">plats</text>';
  }

  function platskarta(rader, titel, konf) {
    if (!rader.length) return "";
    var v = konf.vanster || PK.vanster;
    var maxN = Math.max.apply(null, rader.map(function (x) { return x.rader.length; }));
    var bredd = v + (maxN - 1) * PK.steg + 16;
    var hojd = PK.topp + rader.length * PK.radh + 24;
    var svg = '<svg class="platskarta" width="' + bredd + '" height="' + hojd + '" viewBox="0 0 ' + bredd + " " + hojd + '" role="img" aria-labelledby="pk-titel">' +
      '<title id="pk-titel">' + esc(titel) + "</title>";
    rader.forEach(function (x, i) { svg += kartRad(x, i, konf); });
    return svg + axel(maxN, PK.topp + rader.length * PK.radh + 14, v) + "</svg>";
  }

  function kartforklaring(konf, not) {
    function mini(inre) {
      return '<svg class="pk-mini" width="22" height="22" viewBox="-11 -11 22 22" aria-hidden="true">' + inre + "</svg>";
    }
    var n = konf.namn;
    var fm = '<circle class="pk-kf" r="3.5"/>';
    var poster = [
      [mini('<circle class="pk-tom" r="3.5"/>'), "på listan"],
      [mini(fm), "ledamot i " + n.fm],
      [mini('<circle class="pk-kf-ers" r="3.5"/>'), "ersättare i " + n.fm],
      [mini('<rect class="pk-ks" x="-6.5" y="-6.5" width="13" height="13"/>' + fm), n.st],
      [mini('<rect class="pk-ks pk-ers" x="-6.5" y="-6.5" width="13" height="13"/>' + fm), "ersättare i " + n.st],
      [mini('<path class="pk-ksau" d="M0 -9L9 0L0 9L-9 0Z"/>' + fm), n.au],
      [mini('<path class="pk-ordf" d="M0 -9l4.5 7h-9z"/>' + fm), "ordförande"],
      [mini('<path class="pk-vice" d="M0 9l4.5 -7h-9z"/>' + fm), "vice ordf."]
    ];
    return '<ul class="ev-tecken pk-forklaring">' + poster.map(function (x) { return "<li>" + x[0] + " " + x[1] + "</li>"; }).join("") +
      "</ul>" + '<p class="liten pk-not">' + not + "</p>";
  }

  /* ---------- Listan under kartan: var på listan uppdragen hamnade ---------- */

  function platsord(r) {
    return r.plats + (r.namn ? " (" + esc(r.namn) + ")" : "");
  }

  function intervall(tal) {
    // [6,7,8,10] -> "6–8, 10"
    var ut = [], i = 0;
    while (i < tal.length) {
      var j = i;
      while (j + 1 < tal.length && tal[j + 1] === tal[j] + 1) j++;
      ut.push(j > i + 1 ? tal[i] + "–" + tal[j] : (j === i ? String(tal[i]) : tal[i] + ", " + tal[j]));
      i = j + 1;
    }
    return ut.join(", ");
  }

  function organRad(rader, falt, namn) {
    var med = rader.filter(function (r) { return r[falt] === "ledamot"; });
    if (!med.length) return "<li><strong>" + namn + ":</strong> ingen på listan.</li>";
    var lagst = med[med.length - 1];
    var ovanfor = rader.filter(function (r) { return r.plats < lagst.plats && r[falt] !== "ledamot"; });
    var ers = ovanfor.filter(function (r) { return r[falt] === "ersättare"; }).map(function (r) { return r.plats; });
    var t = "<li><strong>" + namn + ":</strong> platserna " + intervall(med.map(function (r) { return r.plats; })) +
      ". Lägsta plats: " + platsord(lagst) + ". ";
    t += ovanfor.length
      ? "Platser ovanför den utan " + namn + ": " + intervall(ovanfor.map(function (r) { return r.plats; })) +
        (ers.length ? " (" + intervall(ers) + " är ersättare i " + namn + ")" : "") + "."
      : "Alla platser ovanför har också " + namn + ".";
    return t + "</li>";
  }

  function posterRad(rader, falt, namn) {
    var med = rader.filter(function (r) { return r[falt].length; });
    if (!med.length) return "";
    return "<li><strong>" + namn + ":</strong> " + med.map(function (r) {
      return platsord(r) + " – " + r[falt].map(function (u) { return esc(u.organ) + (u.ordning ? " (" + esc(u.ordning) + ")" : ""); }).join(", ");
    }).join("; ") + ".</li>";
  }

  /* ---------- Reglagen ---------- */

  function fyllValjare(valjare, alternativ) {
    alternativ.forEach(function (a) {
      var o = document.createElement("option");
      o.value = a[0];
      o.textContent = a[1];
      valjare.appendChild(o);
    });
  }

  /* Partierna i alla val, en gång var, i bokstavsordning efter "Alla partier". */
  function partiAlternativ(val) {
    var sett = {}, unika = [];
    val.forEach(function (v) {
      v.partier.forEach(function (p) {
        if (!sett[p.kod]) { sett[p.kod] = true; unika.push(p); }
      });
    });
    unika.sort(function (a, b) { return a.namn < b.namn ? -1 : 1; });
    return [["alla", "Alla partier"]].concat(unika.map(function (p) { return [p.kod, p.namn]; }));
  }

  window.EV = {
    ja: ja, nej: nej, vantar: vantar,
    nivaCell: nivaCell, organLista: organLista, postCell: postCell, organText: organText,
    platskarta: platskarta, kartforklaring: kartforklaring,
    intervall: intervall, organRad: organRad, posterRad: posterRad,
    fyllValjare: fyllValjare, partiAlternativ: partiAlternativ
  };
})();
