/* Förtidsröstningens läge och texter – det i docs/fortidsrostning.js som
   bara räknar och skriver, utan att röra sidan.

   Utbrutet (#115) för att gå att enhetstesta: läget beror på dagens datum,
   och facit körs med en frusen klocka, så sidan låses där i ett enda läge.
   Här tar varje funktion dagen eller tiden som argument, och testerna i
   tests/test_fortidsrostning.js går igenom varje läge: före första dagen,
   mitt i perioden, sista dagen, efter valdagen och med en saknad dag.
   Vad som ritas och var det hamnar vet bara fortidsrostning.js. */
(function () {
  "use strict";

  var K = window.KIS;
  var talSv = K.talSv;
  var esc = K.esc;
  var sakerUrl = K.sakerUrl;

  /* Så gammalt får datat vara under pågående förtidsröstning innan
     sidan säger till (filen uppdateras kl. 06 och 14). */
  var GAMMALT_EFTER_TIMMAR = 30;

  var MANAD = ["jan", "feb", "mars", "april", "maj", "juni",
               "juli", "aug", "sep", "okt", "nov", "dec"];

  function datumSv(iso, veckodag) {
    var d = iso.split("-");
    var text = parseInt(d[2], 10) + " " + MANAD[parseInt(d[1], 10) - 1];
    return veckodag ? veckodag + " " + text : text;
  }

  function datumTidSv(iso) {
    var m = /^(\d{4})-(\d{2})-(\d{2})(?:T(\d{2}):(\d{2}))?/.exec(iso || "");
    if (!m) return esc(iso);
    var text = parseInt(m[3], 10) + " " + MANAD[parseInt(m[2], 10) - 1] + " " + m[1];
    if (m[4]) text += " kl. " + m[4] + "." + m[5];
    return text;
  }

  function tecken(n) { return K.medTecken(n); }
  function teckenPct(p) { return K.medTecken(p, 1) + " %"; }
  function pct(antal, av) { return av ? 100 * antal / av : null; }

  function kvarText(k) {
    if (k === 0) return "valdagen";
    if (k === 1) return "1 dag kvar";
    return k + " dagar kvar";
  }

  /* "i Kungsbacka", "i Hallands län", "i hela riket" */
  function iOmradet(data) {
    if (data.typ === "riket") return "i hela riket";
    return "i " + data.omrade;
  }

  function dagVid(dagar, kvar) {
    for (var i = 0; i < dagar.length; i++) if (dagar[i].kvar === kvar) return dagar[i];
    return null;
  }

  /* ---------- Läget ----------
     Allt sidan visar räknas härifrån: dagens datum avgör vilken dag som
     pågår, senaste avslutade dag är jämförelsepunkten. */
  function lage(nu, da, idag) {
    var dagar = nu.dagar.map(function (d) {
      return { datum: d.datum, veckodag: d.veckodag, kvar: d.kvar,
               antal: d.antal, ack: d.ack, pagar: d.datum === idag };
    });
    var avslutade = dagar.filter(function (d) { return !d.pagar; });
    var sista = avslutade.length ? avslutade[avslutade.length - 1] : null;
    var pagaende = dagar.length && dagar[dagar.length - 1].pagar ? dagar[dagar.length - 1] : null;
    var rbNu = nu.rostberattigade ? nu.rostberattigade.riksdag : null;
    var rbDa = da && da.rostberattigade ? da.rostberattigade.riksdag : null;
    var daVid = sista && da ? dagVid(da.dagar, sista.kvar) : null;
    var storsta = null;
    avslutade.forEach(function (d) { if (!storsta || d.antal > storsta.antal) storsta = d; });
    return {
      dagar: dagar, sista: sista, pagaende: pagaende, storsta: storsta,
      rbNu: rbNu, rbDa: rbDa, daVid: daVid,
      diff: daVid ? sista.ack - daVid.ack : null,
      diffPct: daVid && daVid.ack ? 100 * (sista.ack - daVid.ack) / daVid.ack : null,
      andelNu: sista ? pct(sista.ack, rbNu) : null,
      andelDa: daVid ? pct(daVid.ack, rbDa) : null,
      andelSlutDa: da ? pct(da.total, rbDa) : null
    };
  }

  /* ---------- Nyckeltal ---------- */

  function ruta(etikett, tal, not) {
    return '<div class="nyckeltal-ruta"><span class="nyckeltal-etikett">' + etikett +
      '</span><span class="nyckeltal-tal">' + tal + "</span>" +
      (not ? '<span class="nyckeltal-not">' + not + "</span>" : "") + "</div>";
  }

  function nyckeltal(data, L, da) {
    var rutor = [];
    if (L.sista) {
      /* Hämtades filen samma dag som sista avslutade dag är den dagens
         siffra från kl. 14-uppdateringen och fylls på nästa morgon. */
      var samma = String(data.senastUppdaterad).slice(0, 10) === L.sista.datum;
      rutor.push(ruta("Förtidsröster t.o.m. " + esc(datumSv(L.sista.datum)),
        talSv(L.sista.ack),
        (L.rbNu ? "av " + talSv(L.rbNu) + " röstberättigade. " : "") +
        (L.pagaende ? "Därtill " + talSv(L.pagaende.antal) + " hittills i dag." : "") +
        (samma ? "Sista dagen kompletteras vid nästa uppdatering." : "")));
    }
    if (L.daVid) {
      rutor.push(ruta(esc(da.ar) + " vid samma punkt", talSv(L.daVid.ack),
        kvarText(L.sista.kvar) + ". Slutligt " + esc(da.ar) + ": " + talSv(da.total) +
        (L.rbDa ? " av " + talSv(L.rbDa) : "") + "."));
      rutor.push(ruta("Skillnad mot " + esc(da.ar), tecken(L.diff),
        L.diffPct === null ? "" : teckenPct(L.diffPct)));
    }
    if (L.andelNu !== null) {
      rutor.push(ruta("Andel av de röstberättigade", talSv(L.andelNu, 1) + " %",
        (L.andelDa !== null ? esc(da.ar) + " vid samma punkt: " + talSv(L.andelDa, 1) + " %. " : "") +
        (L.andelSlutDa !== null ? "Slutligt " + esc(da.ar) + ": " + talSv(L.andelSlutDa, 1) + " %." : "")));
    }
    return rutor;
  }

  function nyckeltalKalla(data) {
    return "Källa: Valmyndigheten. Preliminärt t.o.m. " +
      (data.preliminarTom ? datumSv(data.preliminarTom) : "efter valet") +
      ". Röstberättigade avser riksdagsvalet.";
  }

  /* ---------- Kort sagt ---------- */

  function kortSagt(data, L, nu, da) {
    var p = [];
    if (L.sista) {
      p.push("<strong>" + talSv(L.sista.ack) + "</strong> förtidsröster " + esc(iOmradet(data)) +
        " t.o.m. " + esc(datumSv(L.sista.datum)) + ", " + kvarText(L.sista.kvar) +
        (L.andelNu !== null ? " &ndash; " + talSv(L.andelNu, 1) + "&nbsp;% av de röstberättigade" : "") + ".");
    }
    if (L.daVid) {
      p.push("Vid samma punkt " + esc(da.ar) + ": " + talSv(L.daVid.ack) +
        (L.andelDa !== null ? " (" + talSv(L.andelDa, 1) + "&nbsp;%)" : "") +
        ", skillnad <strong>" + tecken(L.diff) + "</strong>" +
        (L.diffPct === null ? "" : " (" + teckenPct(L.diffPct) + ")") + ".");
    }
    if (nu.lokaler.length && nu.lokaler[0].total > 0) {
      p.push("Flest på <strong>" + esc(nu.lokaler[0].namn) + "</strong>" +
        (nu.typ !== "kommun" ? " i " + esc(nu.lokaler[0].kommun) : "") + ": " +
        talSv(nu.lokaler[0].andel, 1) + "&nbsp;% av rösterna.");
    }
    return p;
  }

  /* Ångerröster: den som förtidsröstat kan rösta igen på valdagen.
     Valmyndigheten publicerar antalet bara för hela landet, så noten
     säger rikssiffran och vad samma andel skulle motsvara på det förra
     valets förtidsröster här – ren räkning, ingen prognos. Tom text när
     det inte finns någon siffra. */
  function angerNot(data, da) {
    var a = data.angerroster;
    if (!a || !a.val) return "";
    var ar = Object.keys(a.val).map(Number).sort(function (x, y) { return y - x; });
    if (!ar.length) return "";
    var senast = a.val[String(ar[0])];
    var andel = senast.fortidsrosterRiket ? 100 * senast.angerroster / senast.fortidsrosterRiket : null;
    var text = "<p><strong>Kan de ångra sig?</strong> Ja &ndash; den som förtidsröstat kan " +
      "rösta igen i sin vallokal på valdagen, och då räknas bara valdagsrösten. I hela " +
      "landet gjorde <strong>" + talSv(senast.angerroster) + "</strong> personer det " + esc(ar[0]) +
      (andel !== null ? ", " + talSv(andel, 2) + "&nbsp;% av förtidsrösterna" : "") +
      (senast.andelAvRostande ? " (" + talSv(senast.andelAvRostande, 2) + "&nbsp;% av alla röstande)" : "") +
      (ar.length > 1 ? "; " + esc(ar[1]) + ": " + talSv(a.val[String(ar[1])].angerroster) : "") + ".";
    if (andel !== null && da && da.ar === ar[0] && da.total && data.typ !== "riket") {
      text += " Siffran finns inte per kommun. Samma andel på de " + talSv(da.total) +
        " förtidsrösterna " + esc(iOmradet(data)) + " " + esc(da.ar) + " motsvarar ungefär " +
        talSv(Math.round(andel * da.total / 100 / 10) * 10) + ".";
    } else if (data.typ !== "riket") {
      text += " Siffran finns inte per kommun.";
    }
    var url = sakerUrl(a.kallaUrl);
    text += " Källa: " + (url ? '<a href="' + url + '">' + esc(a.kalla) + "</a>" : esc(a.kalla)) + ".</p>";
    return text;
  }

  /* Varningen för gammalt data, vid tiden `nuMs` (millisekunder som
     Date.now()). Null när det inte finns något att varna för: perioden
     är avslutad, tiden okänd eller förbi, eller datat färskt nog. */
  function varning(data, nu, nuMs) {
    if (nu.klart) return null;
    var senast = Date.parse(data.senastUppdaterad);
    var slut = data.preliminarTom ? Date.parse(data.preliminarTom + "T23:59:59+02:00") : NaN;
    if (isNaN(senast) || (!isNaN(slut) && nuMs > slut)) return null;
    var timmar = (nuMs - senast) / 36e5;
    if (timmar <= GAMMALT_EFTER_TIMMAR) return null;
    return "<strong>Datat kan vara inaktuellt.</strong> Senast uppdaterat " +
      datumTidSv(data.senastUppdaterad) + ", för " + Math.round(timmar) +
      " timmar sedan. Aktuella tal finns hos <a href=\"" + sakerUrl(data.kallaUrl) +
      "\">Valmyndigheten</a>.";
  }

  window.FORTIDSLAGE = {
    datumSv: datumSv,
    datumTidSv: datumTidSv,
    tecken: tecken,
    teckenPct: teckenPct,
    kvarText: kvarText,
    iOmradet: iOmradet,
    dagVid: dagVid,
    lage: lage,
    nyckeltal: nyckeltal,
    nyckeltalKalla: nyckeltalKalla,
    kortSagt: kortSagt,
    angerNot: angerNot,
    varning: varning
  };
})();
