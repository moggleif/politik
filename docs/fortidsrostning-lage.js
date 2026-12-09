/* Förtidsröstningens läge och texter – det i docs/fortidsrostning.js som
   bara räknar och skriver, utan att röra sidan.

   Utbrutet (#115) för att gå att enhetstesta: läget beror på dagens datum,
   och facit körs med en frusen klocka, så sidan låses där i ett enda läge.
   Här tar varje funktion dagen eller tiden som argument, och testerna i
   tests/test_fortidsrostning.js går igenom varje läge: före första dagen,
   mitt i perioden, sista dagen, efter valdagen och med en saknad dag.
   Texterna i "Kort sagt", noten om ångerröster och varningen för gammalt
   data ligger i fortidsrostning-texter.js. Vad som ritas och var det
   hamnar vet bara fortidsrostning.js och dess delar. */
(function () {
  "use strict";

  var K = window.KIS;
  var talSv = K.talSv;
  var esc = K.esc;

  function datumSv(iso, veckodag) {
    return K.datumSv(iso, { kort: true, utanAr: true, veckodag: veckodag });
  }

  function datumTidSv(iso) {
    var m = /^(\d{4})-(\d{2})-(\d{2})(?:T(\d{2}):(\d{2}))?/.exec(iso || "");
    if (!m) return esc(iso);
    var text = K.datumSv(m[1] + "-" + m[2] + "-" + m[3], { kort: true });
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
  function dagarna(nu, idag) {
    return nu.dagar.map(function (d) {
      return { datum: d.datum, veckodag: d.veckodag, kvar: d.kvar,
               antal: d.antal, ack: d.ack, pagar: d.datum === idag };
    });
  }

  function sist(lista) { return lista.length ? lista[lista.length - 1] : null; }

  function riksdagens(val) {
    return val && val.rostberattigade ? val.rostberattigade.riksdag : null;
  }

  function storstaDagen(avslutade) {
    var storsta = null;
    avslutade.forEach(function (d) { if (!storsta || d.antal > storsta.antal) storsta = d; });
    return storsta;
  }

  /* Jämförelsen med det förra valet vid samma antal dagar kvar. */
  function mot(L, da) {
    var daVid = L.sista && da ? dagVid(da.dagar, L.sista.kvar) : null;
    var harAck = Boolean(daVid && daVid.ack);
    return {
      daVid: daVid,
      diff: daVid ? L.sista.ack - daVid.ack : null,
      diffPct: harAck ? 100 * (L.sista.ack - daVid.ack) / daVid.ack : null,
      andelDa: daVid ? pct(daVid.ack, L.rbDa) : null,
      andelSlutDa: da ? pct(da.total, L.rbDa) : null
    };
  }

  function lage(nu, da, idag) {
    var dagar = dagarna(nu, idag);
    var avslutade = dagar.filter(function (d) { return !d.pagar; });
    var senaste = sist(dagar);
    var L = {
      dagar: dagar, sista: sist(avslutade),
      pagaende: senaste && senaste.pagar ? senaste : null,
      storsta: storstaDagen(avslutade),
      rbNu: riksdagens(nu), rbDa: riksdagens(da)
    };
    L.andelNu = L.sista ? pct(L.sista.ack, L.rbNu) : null;
    var m = mot(L, da);
    Object.keys(m).forEach(function (k) { L[k] = m[k]; });
    return L;
  }

  /* ---------- Nyckeltal ---------- */

  function ruta(etikett, tal, not) {
    return '<div class="nyckeltal-ruta"><span class="nyckeltal-etikett">' + etikett +
      '</span><span class="nyckeltal-tal">' + tal + "</span>" +
      (not ? '<span class="nyckeltal-not">' + not + "</span>" : "") + "</div>";
  }

  /* Hämtades filen samma dag som sista avslutade dag är den dagens
     siffra från kl. 14-uppdateringen och fylls på nästa morgon. */
  function rutaHittills(data, L) {
    var samma = String(data.senastUppdaterad).slice(0, 10) === L.sista.datum;
    return ruta("Förtidsröster t.o.m. " + esc(datumSv(L.sista.datum)),
      talSv(L.sista.ack),
      (L.rbNu ? "av " + talSv(L.rbNu) + " röstberättigade. " : "") +
      (L.pagaende ? "Därtill " + talSv(L.pagaende.antal) + " hittills i dag." : "") +
      (samma ? "Sista dagen kompletteras vid nästa uppdatering." : ""));
  }

  function rutorMotForra(L, da) {
    return [ruta(esc(da.ar) + " vid samma punkt", talSv(L.daVid.ack),
      kvarText(L.sista.kvar) + ". Slutligt " + esc(da.ar) + ": " + talSv(da.total) +
      (L.rbDa ? " av " + talSv(L.rbDa) : "") + "."),
    ruta("Skillnad mot " + esc(da.ar), tecken(L.diff),
      L.diffPct === null ? "" : teckenPct(L.diffPct))];
  }

  function rutaAndel(L, da) {
    return ruta("Andel av de röstberättigade", talSv(L.andelNu, 1) + " %",
      (L.andelDa !== null ? esc(da.ar) + " vid samma punkt: " + talSv(L.andelDa, 1) + " %. " : "") +
      (L.andelSlutDa !== null ? "Slutligt " + esc(da.ar) + ": " + talSv(L.andelSlutDa, 1) + " %." : ""));
  }

  function nyckeltal(data, L, da) {
    return (L.sista ? [rutaHittills(data, L)] : [])
      .concat(L.daVid ? rutorMotForra(L, da) : [])
      .concat(L.andelNu !== null ? [rutaAndel(L, da)] : []);
  }

  function nyckeltalKalla(data) {
    return "Källa: Valmyndigheten. Preliminärt t.o.m. " +
      (data.preliminarTom ? datumSv(data.preliminarTom) : "efter valet") +
      ". Röstberättigade avser riksdagsvalet.";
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
    nyckeltalKalla: nyckeltalKalla
  };
})();
