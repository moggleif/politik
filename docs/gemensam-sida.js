/* Kungsbacka i siffror — delade byggstenar för sidans ram (uppstarten,
   statusraden, "Kort sagt", källistan, metadataraden och
   databegränsningarna). Läses in efter gemensam-tal.js. Alla
   gemensam-*.js lägger till på samma window.KIS. */
(function () {
  "use strict";

  var K = window.KIS = window.KIS || {};
  var el = K.el;
  var esc = K.esc;
  var sakerUrl = K.sakerUrl;

  function visaStatus(html) {
    var s = el("status");
    if (!s) return;
    s.innerHTML = html;
    s.hidden = false;
  }

  /* ---------- Uppstart ----------
     Gemensam start för sidorna: vänta in DOM:en, hämta sidans datafil och
     kör igång. Diagramstandarderna och tabellverktygen sätter
     gemensam-diagram.js och gemensam-tabell.js själva.

       K.starta("data-x.json", {
         init: function (data, jamfor, extra) { ... },  // körs med inläst data
         tomt: function (data) { ... },   // valfri: räknas datat som ofärdigt?
         tomtText: "…",                   // mening i så fall, före "Titta gärna…"
         vidTomt: function (data) { ... },// valfri: rita det som ändå går
         jamforfil: "data-y.json",        // valfri: andrafil, null om den saknas
         extrafiler: { z: "data-z.json" } // valfria sidofiler; init får dem
       });                                // som { z: … }, null där hämtningen
                                          // inte gick igenom */
  function hamtaJson(fil) {
    return fetch(fil).then(function (r) {
      if (!r.ok) throw new Error("HTTP " + r.status);
      return r.json();
    });
  }

  function hamtaValfri(fil) {
    return hamtaJson(fil).catch(function () { return null; });
  }

  /* Sidofilerna hämtas parallellt med sidans egen datafil. En som inte
     går igenom blir null i stället för att fälla hela sidan: huvudfilen
     är det sidan står och faller med. */
  function hamtaAlla(datafil, alternativ) {
    var extrafiler = alternativ.extrafiler || {};
    var nycklar = Object.keys(extrafiler);
    return Promise.all([
      hamtaJson(datafil),
      alternativ.jamforfil ? hamtaValfri(alternativ.jamforfil) : Promise.resolve(null)
    ].concat(nycklar.map(function (nyckel) { return hamtaValfri(extrafiler[nyckel]); })))
      .then(function (svar) {
        var extra = {};
        nycklar.forEach(function (nyckel, i) { extra[nyckel] = svar[i + 2]; });
        return { data: svar[0], jamfor: svar[1], extra: extra };
      });
  }

  function korSidan(alternativ, inlast) {
    if (alternativ.tomt && alternativ.tomt(inlast.data)) {
      visaStatus("<strong>Datat är inte på plats ännu.</strong> " +
        alternativ.tomtText + " Titta gärna tillbaka snart.");
      if (alternativ.vidTomt) alternativ.vidTomt(inlast.data);
      return;
    }
    alternativ.init(inlast.data, inlast.jamfor, inlast.extra);
  }

  function starta(datafil, alternativ) {
    function kor() {
      hamtaAlla(datafil, alternativ)
        .then(function (inlast) { korSidan(alternativ, inlast); })
        .catch(function (fel) {
          visaStatus("<strong>Kunde inte läsa in datat.</strong> Tekniskt fel: " +
            esc(fel.message) + " (" + esc(datafil) + ")");
        });
    }
    if (document.readyState === "loading") {
      document.addEventListener("DOMContentLoaded", kor);
    } else { kor(); }
  }

  /* ---------- "Kort sagt" ----------
     Punkterna räknas fram av varje sida ur dess datafil och skrivs hit.
     Rutan är dold tills den fylls, så att sidan fungerar även om datat
     inte kunde läsas. */

  function visaKortSagt(punkter) {
    var s = el("kort-sagt"), lista = el("kort-sagt-lista");
    if (!s || !lista || !punkter.length) return;
    lista.innerHTML = punkter.map(function (p) { return "<li>" + p + "</li>"; }).join("");
    s.hidden = false;
  }

  /* ---------- Källistan ----------
     Ett <li> i ul.kallista: rapportens titel, en valfri detaljrad och
     länkarna till den. Låg tidigare i tre kopior (prognos-, meritvärdes-
     och slutbetygssidan) som var för sig upprepade regeln att en adress
     som inte håller måttet inte ska ritas som länk alls — och därmed var
     för sig kunde tappa den. Nu på ett ställe: allt går genom esc(), och
     adresserna genom sakerUrl().

       K.kallpost({
         titel: "Befolkningsprognos 2026",
         detalj: "Siffrorna hämtade ur: tabell 3, s. 12",   // valfri
         lankar: [["rapporter/p2026.pdf", "Läs rapporten (PDF)"],
                  [k.kallaUrl, "Original hos källan"]]      // tomma hoppas över
       }) */

  function kallpost(post) {
    var html = '<li><span class="titel">' + esc(post.titel) + "</span>";
    if (post.detalj) {
      html += '<br><span class="detalj">' + esc(post.detalj) + "</span>";
    }
    var lankar = (post.lankar || []).map(function (l) {
      var url = sakerUrl(l[0]);
      return url ? '<a href="' + url + '">' + esc(l[1]) + "</a>" : "";
    }).join("");
    if (lankar) html += '<div class="lankar">' + lankar + "</div>";
    return html + "</li>";
  }

  /* Källistan i ul#id: källorna i omvänd ordning, den senaste först,
     var och en genom kallpost. `post(k)` ger kallpostens fält för en källa. */
  function kallista(id, kallor, post) {
    el(id).innerHTML = kallor.slice().reverse().map(function (k) {
      return kallpost(post(k));
    }).join("");
  }

  /* Källans namn som länk när adressen är säker, annars bara namnet. */
  function lankadKalla(url, namn) {
    var u = sakerUrl(url);
    return u ? '<a href="' + u + '">' + esc(namn) + "</a>" : esc(namn);
  }

  /* En tabell med ett år per rad: kolumnrubrikerna efter "År" (färdig
     markup) och en funktion som ger radens celler för ett år. */
  function arstabell(id, rubriker, ar, celler) {
    el(id).innerHTML = "<thead><tr><th scope=\"col\">År</th>" +
      rubriker.map(function (r) { return "<th scope=\"col\">" + r + "</th>"; }).join("") +
      "</tr></thead><tbody>" + ar.map(function (a) {
        return "<tr><th scope=\"row\">" + esc(a) + "</th>" +
          celler(a).map(function (c) { return "<td>" + c + "</td>"; }).join("") +
          "</tr>";
      }).join("") + "</tbody>";
  }

  /* ---------- Metadataraden ----------
     En diskret rad under ingressen: källa, period, senaste data och när
     datat hämtades — samt länken till data och källkod. */

  function visaMeta(f) {
    var m = el("meta-rad");
    if (!m) return;
    var delar = [];
    if (f.kalla) delar.push("<span>Källa: " + esc(f.kalla) + "</span>");
    if (f.period) delar.push("<span>Period: " + esc(f.period) + "</span>");
    if (f.senaste) delar.push("<span>Senaste data: " + esc(f.senaste) + "</span>");
    if (f.hamtad) delar.push("<span>Data hämtad: " + esc(f.hamtad) + "</span>");
    delar.push('<span>Data och källkod: <a href="https://github.com/moggleif/politik">GitHub</a></span>');
    m.innerHTML = delar.join('<span class="meta-skilje" aria-hidden="true">·</span>');
    m.hidden = false;
  }

  /* ---------- Databegränsningar ----------
     En liten återanvändbar ruta som sätts nära det diagram där
     begränsningen märks, i stället för långt ned i brödtexten. */

  function dataNot(html) {
    return '<div class="data-not" role="note"><span class="data-not-marke" aria-hidden="true">!</span><div>' + html + "</div></div>";
  }

  function sattDataNot(id, html) {
    var plats = el(id);
    if (!plats) return;
    plats.innerHTML = html ? dataNot(html) : "";
    plats.hidden = !html;
  }

  K.starta = starta;
  K.visaStatus = visaStatus;
  K.visaKortSagt = visaKortSagt;
  K.visaMeta = visaMeta;
  K.kallpost = kallpost;
  K.kallista = kallista;
  K.sattDataNot = sattDataNot;
  K.lankadKalla = lankadKalla;
  K.arstabell = arstabell;
})();
