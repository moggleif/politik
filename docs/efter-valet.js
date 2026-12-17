/* Efter valet — partiernas listor i nummerordning och vad platserna blev.
   Läser docs/data-efter-valet.json, byggd av scripts/bygg_efter_valet.py
   ur data/ (Valmyndighetens listor och valda, fullmäktiges och nämndernas
   protokoll).

   Sidans reglage är valet (ett val eller "alla") och partiet. Valen ligger i adressen
   (?val=2018&parti=m), så att en länk ger samma vy. Tabellen har en rad per
   plats på listan: plats, namn, KF, KSAU, KS, ordförande, vice ordförande.
   Ett grönt bock betyder att platsen blev ledamot i fullmäktige, KSAU eller
   KS; ett rött kryss att platsen inte blev något av det.

   När ett parti är valt ritas dessutom en platskarta (SVG byggd här, utan
   Chart.js): ett val per rad, en glyf per plats, så att man ser var på
   listan uppdragen hamnade, och under den en lista i text med samma sak. */
(function () {
  "use strict";

  var K = window.KIS;
  var EV = window.EV;
  var el = K.el;
  var esc = K.esc;
  var S = window.EVSIDA;
  var KONF = S.KONF;
  var rad = S.rad;
  var statusRad = S.statusRad;
  var merOmVal = S.merOmVal;
  var teckenforklaring = S.teckenforklaring;
  var omSidan = S.omSidan;

  var DATAFIL = "data-efter-valet.json";
  var data = null;

  /* ---------- Ett parti ---------- */

  function utanPlatsLista(p) {
    if (!p.utanPlats || !p.utanPlats.length) return "";
    var poster = p.utanPlats.map(function (q) {
      var delar = [];
      if (q.ks) delar.push("KS" + (q.ks === "ersättare" ? " (ersättare)" : ""));
      if (q.ksau) delar.push("KSAU" + (q.ksau === "ersättare" ? " (ersättare)" : ""));
      if (q.ordforande.length) delar.push("ordförande: " + EV.organLista(q.ordforande, false));
      if (q.vice.length) delar.push("vice ordförande: " + EV.organLista(q.vice, true));
      return "<li>" + esc(q.namn) + " – " + (delar.join("; ") || "uppdrag saknas") + "</li>";
    }).join("");
    return '<p class="liten utan-plats-rubrik">Uppdrag för personer vars plats på listan inte är känd ' +
      "(de blev inte valda till fullmäktige, och platser utanför de valda saknar namn):</p>" +
      '<ul class="liten utan-plats">' + poster + "</ul>";
  }

  function ritaParti(p, v, medAr) {
    var status = v.uppdragStatus;
    var taggar = "<span class=\"tagg\">" + p.mandat + " mandat</span>";
    if (p.styrande) taggar += ' <span class="tagg tagg-styr">Styrande</span>';
    var rader = p.rader.map(function (r) { return rad(r, status); }).join("");
    var id = "rubrik-" + p.kod + "-" + v.ar;
    var rubrik = esc(p.namn) + (medAr ? " " + v.ar + ' <small class="liten">' + esc(v.mandatperiod) + "</small>" : "");
    return '<section class="parti-sektion" aria-labelledby="' + esc(id) + '">' +
      '<h2 id="' + esc(id) + '">' + rubrik + " " + taggar + "</h2>" +
      (medAr ? statusRad(v, true) + merOmVal(v) : "") +
      '<div class="kort"><div class="tabell-rull"><table class="efter-valet">' +
      '<caption class="dold">' + esc(p.namn) + " " + v.ar + ": listan i nummerordning, med vad varje plats blev</caption>" +
      "<thead><tr>" +
      '<th scope="col" class="plats">Plats</th><th scope="col">Namn</th>' +
      '<th scope="col" class="mitt">KF</th><th scope="col" class="mitt">KSAU</th>' +
      '<th scope="col" class="mitt">KS</th><th scope="col">Ordförande</th>' +
      '<th scope="col">Vice ordförande</th></tr></thead><tbody>' + rader + "</tbody></table></div>" +
      utanPlatsLista(p) + "</div></section>";
  }

  /* ---------- Platskartan: ett parti, alla val ---------- */

  /* Kartans rader: ett val per rad, med * för delvis kartlagda och † för obeslutade
     (också när bara KSAU återstår). */
  var TECKEN = { partiell: "*", ejBeslutat: "†", ksauVantar: "†" };
  function platskarta(kod) {
    var rader = data.val.map(function (v) {
      var p = v.partier.filter(function (q) { return q.kod === kod; })[0];
      if (!p) return null;
      var etikett = String(v.ar) + (TECKEN[v.uppdragStatus] || "");
      return { etikett: etikett, delvis: v.uppdragStatus !== "komplett", rader: p.rader, namn: p.namn };
    }).filter(function (x) { return x; });
    if (!rader.length) return "";
    return EV.platskarta(rader, rader[0].namn + ": platserna på listan och vad de blev, ett val per rad", KONF);
  }

  function kartforklaring() {
    return EV.kartforklaring(KONF, "* delvis kartlagt (tomt = inte funnet) · † inte beslutat än (2026: KSAU) · Peka på en plats för namn och uppdrag.");
  }

  /* ---------- Listan under kartan: var på listan uppdragen hamnade ---------- */

  function utfallLista(kod) {
    return data.val.map(function (v) {
      var p = v.partier.filter(function (q) { return q.kod === kod; })[0];
      if (!p) return "";
      var kf = p.rader.filter(function (r) { return r.vald; }).map(function (r) { return r.plats; });
      var t = "<h3>" + v.ar + ' <small class="liten">(mandatperioden ' + esc(v.mandatperiod) + ")</small></h3><ul class=\"utfall\">";
      t += "<li><strong>Fullmäktige:</strong> platserna " + EV.intervall(kf) + " (" + p.mandat + " mandat).</li>";
      if (v.uppdragStatus === "ejBeslutat") {
        t += "<li>KS, KSAU och nämnder väljs av fullmäktige i december 2026 och är inte beslutade än.</li>";
      } else {
        if (v.uppdragStatus === "partiell") {
          var d = v.protokollDatum || {};
          t += '<li class="liten">Delvis kartlagd ur närvarolistor: KS enligt protokollet ' + esc(d.KS || "saknas") +
            ", KSAU " + esc(d.KSAU || "saknas") + ". Platser som inte syns där är &quot;inte funna&quot;, inte &quot;nej&quot;.</li>";
        }
        t += EV.organRad(p.rader, "ks", "KS") +
          (v.uppdragStatus === "ksauVantar" ? "<li>KSAU väljs av kommunstyrelsen i januari 2027 och är inte beslutat än.</li>" : EV.organRad(p.rader, "ksau", "KSAU")) +
          EV.posterRad(p.rader, "ordforande", "Ordförande") + EV.posterRad(p.rader, "vice", "Vice ordförande");
      }
      return t + "</ul>";
    }).join("");
  }

  function ritaPlatskarta(kod) {
    var sekt = el("sektion-platskarta");
    if (!kod || kod === "alla") { sekt.hidden = true; return; }
    var namn = "";
    data.val.forEach(function (v) {
      v.partier.forEach(function (p) { if (p.kod === kod) namn = p.namn; });
    });
    el("platskarta-rubrik").textContent = namn + ": plats på listan och uppdrag, val för val";
    el("platskarta-innehall").innerHTML =
      '<div class="tabell-rull">' + platskarta(kod) + "</div>" + kartforklaring() +
      '<details class="ev-mer utfall-lista"><summary>Var på listan hamnade uppdragen? Val för val, i text</summary>' +
      utfallLista(kod) + "</details>";
    sekt.hidden = false;
  }

  /* ---------- Sidan ---------- */

  /* Valda val: ett, eller alla (nyast först) när reglaget står på "alla". */
  function valda() {
    var ar = el("val-valjare").value;
    if (ar === "alla") return data.val;
    return [data.val.filter(function (v) { return String(v.ar) === ar; })[0] || data.val[0]];
  }

  function ritaOm() {
    var vv = valda();
    var flera = vv.length > 1;
    var parti = el("parti-valjare").value;
    el("val-forklaring").innerHTML = flera
      ? '<p class="ev-status"><strong>Alla val</strong>, det senaste först. Varje val har sin status över tabellen.</p>'
      : statusRad(vv[0], false) + merOmVal(vv[0]);
    el("teckenforklaring").innerHTML = teckenforklaring(vv);
    var ut = "";
    vv.forEach(function (v) {
      v.partier.filter(function (p) { return parti === "alla" || p.kod === parti; })
        .forEach(function (p) { ut += ritaParti(p, v, flera); });
    });
    el("sektion-partier").innerHTML = ut || "<p>Partiet ställde inte upp i det här valet.</p>";
    ritaPlatskarta(parti);
  }

  function fyllReglage() {
    var vv = el("val-valjare");
    data.val.forEach(function (v) {
      var o = document.createElement("option");
      o.value = String(v.ar);
      o.textContent = v.ar + " (" + v.mandatperiod + ")";
      vv.appendChild(o);
    });
    var allaVal = document.createElement("option");
    allaVal.value = "alla";
    allaVal.textContent = "Alla val";
    vv.appendChild(allaVal);
    vv.value = "2022";
    EV.fyllValjare(el("parti-valjare"), EV.partiAlternativ(data.val));
  }

  function start(d) {
    data = d;
    fyllReglage();
    K.kopplaValjare(el("val-valjare"), "val", ritaOm);
    K.kopplaValjare(el("parti-valjare"), "parti", ritaOm);
    ritaOm();
    omSidan(data);
    el("sektion-reglage").hidden = false;
    el("sektion-partier").hidden = false;
    el("om-sidan").hidden = false;
  }

  K.starta(DATAFIL, { init: start });
})();
