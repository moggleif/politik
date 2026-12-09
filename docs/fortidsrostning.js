/* Förtidsröstningen — dag för dag inför valet 2026, jämförd med
   riksdagsvalet 2022 vid samma antal dagar kvar till valdagen, för
   valfri kommun, valfritt län eller hela riket.
   Läser docs/data-fortidsroster/index.json (områdeslistan) och därefter
   docs/data-fortidsroster/<kod>.json för det valda området, båda byggda
   av scripts/build_fortidsroster.py ur Valmyndighetens öppna data.

   Datafilerna innehåller bara fakta. Vilken dag som pågår (och därför
   har en ofullständig siffra) avgörs här, mot dagens datum i svensk tid
   när sidan laddas – inte mot hämtningstiden, som kan vara från i går.
   Jämförelsen med 2022 görs vid senaste avslutade dag.

   Sidan redovisar valdeltagande, inte opinion.

   Skriptet är delat i en fil per del (#130): fortidsrostning-lage.js
   räknar läget och skriver texterna, fortidsrostning-grund.js till
   fortidsrostning-kallor.js ritar. Här står visningen av ett område och
   väljaren. */
(function () {
  "use strict";

  var K = window.KIS;
  var el = K.el;
  var esc = K.esc;
  var F = window.FORTIDSLAGE;
  var datumSv = F.datumSv;
  var datumTidSv = F.datumTidSv;
  var iOmradet = F.iOmradet;
  var S = window.FORTIDSSIDA;
  var MAPP = S.MAPP;
  var INDEXFIL = S.INDEXFIL;
  var prognosFor = S.prognosFor;
  var prognosRuta = S.prognosRuta;
  var nyckeltal = S.nyckeltal;
  var ritaAck = S.ritaAck;
  var ritaAndel = S.ritaAndel;
  var ritaDag = S.ritaDag;
  var topplista = S.topplista;
  var kortSagt = S.kortSagt;
  var kallor = S.kallor;
  var varning = S.varning;

  /* ---------- Ett område ---------- */

  /* Det aktuella valet, det förra och de äldre. Äldre val än det förra
     syns bara i huvudgrafen, nyast först. */
  function valen(data) {
    return {
      nu: data.val[String(data.aktuellt)],
      da: data.forra ? data.val[String(data.forra)] : null,
      aldre: Object.keys(data.val).map(Number).filter(function (a) {
        return a !== data.aktuellt && a !== data.forra;
      }).sort(function (a, b) { return b - a; }).map(function (a) { return data.val[String(a)]; })
    };
  }

  function visaRubrik(data, V) {
    var nu = V.nu, da = V.da, L = V.L;
    el("omrade-namn").textContent = iOmradet(data);
    document.title = "Hur många har förtidsröstat " + iOmradet(data) + "?";
    K.visaMeta({
      kalla: "Valmyndigheten",
      period: datumSv(nu.forstaDag) + "–" + datumSv(nu.valdag) + " " + nu.ar + (da ? ", mot " + da.ar : ""),
      senaste: L.dagar.length ? datumSv(L.dagar[L.dagar.length - 1].datum) + " " + nu.ar : "",
      hamtad: datumTidSv(data.senastUppdaterad)
    });
  }

  function visaSektioner(data, nu) {
    ["nyckeltal", "ack", "dag", "lokaler", "kallor", "om"].forEach(function (id) {
      var s = el("sektion-" + id);
      if (s) s.hidden = false;
    });
    el("om-uppdaterad").textContent = "Uppdaterad " + datumTidSv(data.senastUppdaterad) +
      (nu.klart ? ". Perioden är avslutad." : ".");
  }

  function visa(data) {
    var V = valen(data);
    V.L = F.lage(V.nu, V.da, K.idagSv());
    V.P = prognosFor(data, V.nu);
    var L = V.L, nu = V.nu, da = V.da;
    visaRubrik(data, V);
    varning(data, nu);
    nyckeltal(data, L, da);
    K.sattDataNot("not-anger", F.angerNot(data, da));
    kortSagt(data, L, nu, da);
    ritaAck(V);
    prognosRuta(data, L, nu, V.P);
    ritaAndel(V);
    ritaDag(V);
    topplista(L, nu);
    kallor(nu, da, V.aldre);
    visaSektioner(data, nu);
  }

  function tomt(data) {
    var nu = data.val && data.val[String(data.aktuellt)];
    return !nu || !nu.dagar || nu.dagar.length === 0;
  }

  function laddaOmrade(kod) {
    var status = el("status");
    fetch(MAPP + encodeURIComponent(kod) + ".json").then(function (r) {
      if (!r.ok) throw new Error("HTTP " + r.status);
      return r.json();
    }).then(function (data) {
      if (tomt(data)) {
        K.visaStatus("<strong>Datat är inte på plats ännu.</strong> Valmyndigheten har ännu " +
          "inte publicerat några mottagna förtidsröster. Förtidsröstningen börjar den 26 augusti 2026.");
        return;
      }
      status.hidden = true;
      visa(data);
    }).catch(function (fel) {
      K.visaStatus("<strong>Kunde inte läsa in datat.</strong> Tekniskt fel: " +
        esc(fel.message) + " (" + esc(kod) + ")");
    });
  }

  /* ---------- Väljaren ----------
     Områdeslistan fyller ett <select> i tre grupper. Valet speglas i
     adressraden som ?omrade=<slug> via K.kopplaValjare, som också
     hanterar bakåt/framåt. */

  function startIndex(index) {
    var valjare = el("valj-omrade");
    var perSlug = {};
    var grupper = [["riket", "Riket"], ["lan", "Län"], ["kommun", "Kommuner"]];
    grupper.forEach(function (g) {
      var og = document.createElement("optgroup");
      og.label = g[1];
      index.omraden.filter(function (o) { return o.typ === g[0]; }).forEach(function (o) {
        var opt = document.createElement("option");
        opt.value = o.slug;
        opt.textContent = o.namn;
        og.appendChild(opt);
        perSlug[o.slug] = o.kod;
      });
      if (og.children.length) valjare.appendChild(og);
    });

    var standard = document.body.getAttribute("data-omrade") || index.standard;
    index.omraden.forEach(function (o) { if (o.kod === standard) valjare.value = o.slug; });

    function ritaOm() {
      var kod = perSlug[valjare.value];
      if (kod) laddaOmrade(kod);
    }
    K.kopplaValjare(valjare, "omrade", ritaOm);
    el("valjarrad").hidden = false;
    ritaOm();
  }

  K.starta(INDEXFIL, { init: startIndex });
})();
