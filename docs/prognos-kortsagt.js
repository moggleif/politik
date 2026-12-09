/* Prognoskollen — "Kort sagt". Alla prognos-filer delar läget och
   hjälparna genom window.PROGNOSSIDA. */
(function () {
  "use strict";

  var K = window.KIS;
  var esc = K.esc;
  var talSv = K.talSv;
  var S = window.PROGNOSSIDA;
  var ENHET = S.ENHET;
  var JAMFORSERIE = S.JAMFORSERIE;
  var harEttAr = S.harEttAr;

  /* ---------- Kort sagt ----------
     De viktigaste observationerna, beräknade ur datafilen och försiktigt
     formulerade: inga slutsatser utöver vad talen faktiskt visar. */

  function punktSnittfel(data) {
    var sk = data.skevhet;
    return "I de <strong>" + esc(sk.antal) + " jämförelser</strong> som kan " +
      "göras har prognoserna i genomsnitt avvikit <strong>" +
      talSv(sk.medelAbsPct, 1) + " %</strong> från utfallet &ndash; alla " +
      "prognoshorisonter sammanräknade. Felet per horisont, som är det " +
      "jämförbara måttet, visas i diagrammet nedan.";
  }

  function punktRiktning(data) {
    var sk = data.skevhet;
    var over = sk.antalOver, under = sk.antal - over;
    if (over >= Math.ceil(sk.antal * 0.75)) {
      return "Felen lutar åt ett håll: <strong>" + esc(over) + " av " + esc(sk.antal) +
        "</strong> prognosvärden låg över utfallet.";
    }
    if (under >= Math.ceil(sk.antal * 0.75)) {
      return "Felen lutar åt ett håll: <strong>" + under + " av " + esc(sk.antal) +
        "</strong> prognosvärden låg under utfallet.";
    }
    return "Felen går åt båda hållen: " + esc(over) + " av " + esc(sk.antal) +
      " prognosvärden låg över utfallet, " + under + " under.";
  }

  function punktHorisont(data) {
    var rader = data.perAvstand || [];
    if (rader.length < 2) return null;
    var kort = rader[0], langt = rader[rader.length - 1];
    var kortText = kort.avstand === 0 ? "samma år" : esc(kort.avstand) + " år i förväg";
    return "Felet är i snitt " + talSv(kort.medelAbsPct, 1) +
      " % för prognoser gjorda " + kortText + " och " +
      talSv(langt.medelAbsPct, 1) + " % för dem gjorda " +
      esc(langt.avstand) + " år i förväg. Talen bygger på olika " +
      "prognosårgångar och säger inte vad horisonten orsakar.";
  }

  /* Träffsäkraste årgången – jämför bara vid samma horisont (ett år
     framåt), annars blandas kort och lång sikt. */
  function traffsakrast(data) {
    var ettar = (data.perArgang || []).filter(harEttAr);
    if (ettar.length < 3) return null;
    return ettar.reduce(function (a, b) {
      return Math.abs(b.ettArPct) < Math.abs(a.ettArPct) ? b : a;
    });
  }

  function punktTraffsakrast(data) {
    var bast = traffsakrast(data);
    if (!bast) return null;
    return "Mätt på samma sikt – ett år framåt – har prognosen från " +
      "<strong>" + esc(bast.prognosAr) + "</strong> hittills varit träffsäkrast (" +
      K.medTecken(bast.ettArPct, 1) + " %).";
  }

  /* Jämför serierna vid samma prognoshorisont – de samlade snitten
     blandar olika horisonter med olika vikt och går inte att ställa
     mot varandra. */
  function felVidTreAr(d) {
    var r = (d.perAvstand || []).filter(function (x) { return x.avstand === 3; })[0];
    return r && r.medelAbsPct !== null && r.medelAbsPct !== undefined
      ? r.medelAbsPct : null;
  }

  function punktJamforserie(data, jamfor) {
    if (!jamfor) return null;
    var eget = felVidTreAr(data), andra = felVidTreAr(jamfor);
    if (eget === null || andra === null || eget === andra) return null;
    return "Mätt vid samma horisont &ndash; tre år framåt &ndash; har " +
      "det absoluta felet varit <strong>" +
      (eget > andra ? "större" : "mindre") + "</strong> för den här " +
      "åldersgruppen än för " + JAMFORSERIE + ": " +
      talSv(eget, 1) + " % mot " + talSv(andra, 1) + " %.";
  }

  function punktKohort(data) {
    var kf = data.kohort;
    if (!kf || !kf.motSenaste.length) return null;
    var forsta = kf.motSenaste[0];
    return "De barn som redan bor i kommunen räcker till <strong>" +
      talSv(kf.framskrivning[String(forsta.ar)]) + "</strong> " + ENHET +
      " i åldern " + esc(kf.aldrar[0]) + "–" + esc(kf.aldrar[1]) + " år " + esc(forsta.ar) +
      " och <strong>" + talSv(kf.framskrivning[String(kf.sistaAr)]) +
      "</strong> år " + esc(kf.sistaAr) + ", om kohorterna vore " +
      "oförändrade – en ren framskrivning av dagens åldersklasser.";
  }

  function initKortSagt(data, jamfor) {
    if (!data.skevhet || !data.skevhet.antal) return;
    K.visaKortSagt([punktSnittfel(data), punktRiktning(data), punktHorisont(data),
      punktTraffsakrast(data), punktJamforserie(data, jamfor), punktKohort(data)]
      .filter(Boolean));
  }

  S.traffsakrast = traffsakrast;
  S.felVidTreAr = felVidTreAr;
  S.initKortSagt = initKortSagt;
})();
