/* Förtidsröstningens texter – "Kort sagt", noten om ångerröster och
   varningen för gammalt data. Som fortidsrostning-lage.js rör filen
   inte sidan: varje funktion tar läget, dagen eller tiden som argument
   och lämnar text, så att tests/test_fortidsrostning.js kan pröva varje
   läge. Funktionerna läggs till på window.FORTIDSLAGE. */
(function () {
  "use strict";

  var K = window.KIS;
  var talSv = K.talSv;
  var esc = K.esc;
  var sakerUrl = K.sakerUrl;
  var F = window.FORTIDSLAGE;
  var datumSv = F.datumSv;
  var datumTidSv = F.datumTidSv;
  var tecken = F.tecken;
  var teckenPct = F.teckenPct;
  var kvarText = F.kvarText;
  var iOmradet = F.iOmradet;

  /* Så gammalt får datat vara under pågående förtidsröstning innan
     sidan säger till (filen uppdateras kl. 06 och 14). */
  var GAMMALT_EFTER_TIMMAR = 30;

  /* ---------- Kort sagt ---------- */

  function punktHittills(data, L) {
    return "<strong>" + talSv(L.sista.ack) + "</strong> förtidsröster " + esc(iOmradet(data)) +
      " t.o.m. " + esc(datumSv(L.sista.datum)) + ", " + kvarText(L.sista.kvar) +
      (L.andelNu !== null ? " &ndash; " + talSv(L.andelNu, 1) + "&nbsp;% av de röstberättigade" : "") + ".";
  }

  function punktMotForra(L, da) {
    return "Vid samma punkt " + esc(da.ar) + ": " + talSv(L.daVid.ack) +
      (L.andelDa !== null ? " (" + talSv(L.andelDa, 1) + "&nbsp;%)" : "") +
      ", skillnad <strong>" + tecken(L.diff) + "</strong>" +
      (L.diffPct === null ? "" : " (" + teckenPct(L.diffPct) + ")") + ".";
  }

  function punktFlest(nu) {
    var forsta = nu.lokaler[0];
    if (!forsta || !(forsta.total > 0)) return null;
    return "Flest på <strong>" + esc(forsta.namn) + "</strong>" +
      (nu.typ !== "kommun" ? " i " + esc(forsta.kommun) : "") + ": " +
      talSv(forsta.andel, 1) + "&nbsp;% av rösterna.";
  }

  function kortSagt(data, L, nu, da) {
    return [L.sista ? punktHittills(data, L) : null,
      L.daVid ? punktMotForra(L, da) : null,
      punktFlest(nu)].filter(Boolean);
  }

  /* Ångerröster: den som förtidsröstat kan rösta igen på valdagen.
     Valmyndigheten publicerar antalet bara för hela landet, så noten
     säger rikssiffran och vad samma andel skulle motsvara på det förra
     valets förtidsröster här – ren räkning, ingen prognos. Tom text när
     det inte finns någon siffra. */
  function angerAren(a) {
    if (!a || !a.val) return [];
    return Object.keys(a.val).map(Number).sort(function (x, y) { return y - x; });
  }

  function angerRiket(a, ar, andel) {
    var senast = a.val[String(ar[0])];
    return "<p><strong>Kan de ångra sig?</strong> Ja &ndash; den som förtidsröstat kan " +
      "rösta igen i sin vallokal på valdagen, och då räknas bara valdagsrösten. I hela " +
      "landet gjorde <strong>" + talSv(senast.angerroster) + "</strong> personer det " + esc(ar[0]) +
      (andel !== null ? ", " + talSv(andel, 2) + "&nbsp;% av förtidsrösterna" : "") +
      (senast.andelAvRostande ? " (" + talSv(senast.andelAvRostande, 2) + "&nbsp;% av alla röstande)" : "") +
      (ar.length > 1 ? "; " + esc(ar[1]) + ": " + talSv(a.val[String(ar[1])].angerroster) : "") + ".";
  }

  /* Vad samma andel skulle motsvara här; bara för en kommun eller ett
     län, och bara när det förra valet är samma år som siffran. */
  function angerHar(data, da, andel, ar) {
    if (data.typ === "riket") return "";
    var kanRaknas = andel !== null && da && da.ar === ar && da.total;
    if (!kanRaknas) return " Siffran finns inte per kommun.";
    return " Siffran finns inte per kommun. Samma andel på de " + talSv(da.total) +
      " förtidsrösterna " + esc(iOmradet(data)) + " " + esc(da.ar) + " motsvarar ungefär " +
      talSv(Math.round(andel * da.total / 100 / 10) * 10) + ".";
  }

  function angerKalla(a) {
    var url = sakerUrl(a.kallaUrl);
    return " Källa: " + (url ? '<a href="' + url + '">' + esc(a.kalla) + "</a>" : esc(a.kalla)) + ".</p>";
  }

  function angerNot(data, da) {
    var a = data.angerroster, ar = angerAren(a);
    if (!ar.length) return "";
    var senast = a.val[String(ar[0])];
    var andel = senast.fortidsrosterRiket ? 100 * senast.angerroster / senast.fortidsrosterRiket : null;
    return angerRiket(a, ar, andel) + angerHar(data, da, andel, ar[0]) + angerKalla(a);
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

  F.kortSagt = kortSagt;
  F.angerNot = angerNot;
  F.varning = varning;
})();
