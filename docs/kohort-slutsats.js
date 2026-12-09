/* Kohortframskrivningen på 16–19-årssidan — slutsatsen och tabellen
   för framskrivningen mot kommunens senaste prognos, och starten av
   sektionen. Alla kohort-filer delar hjälparna genom window.KOHORTSIDA. */
(function () {
  "use strict";

  var K = window.KIS;
  var el = K.el;
  var talSv = K.talSv;
  var esc = K.esc;
  var S = window.KOHORTSIDA;
  var ENHET = S.ENHET;
  var kohortAr = S.kohortAr;
  var talEllerStreck = S.talEllerStreck;
  var senastePrognos = S.senastePrognos;
  var ritaKohort = S.ritaKohort;
  var kohortKalla = S.kohortKalla;
  var kohortNot = S.kohortNot;

  /* Hur mycket framskrivningen ändras från första jämförda året till
     sista framskrivna, i hela procent. */
  function framskrivningensForandring(k, forstaAr) {
    var forsta = k.framskrivning[String(forstaAr)];
    var sista = k.framskrivning[String(k.sistaAr)];
    return {
      ord: sista <= forsta ? "en minskning" : "en ökning",
      pct: Math.abs(Math.round(100 * (1 - sista / forsta)))
    };
  }

  /* Åren där kommunens prognos ligger under framskrivningen, och det år
     skillnaden är störst. */
  function underFramskrivningen(mot) {
    var under = mot.filter(function (r) { return r.diff < 0; });
    if (!under.length) return null;
    var storst = under.reduce(function (a, b) {
      return Math.abs(b.diff) > Math.abs(a.diff) ? b : a;
    });
    return { under: under, storst: storst,
      pct: 100 * Math.abs(storst.diff) / storst.kohort };
  }

  function framskrivningenText(data) {
    var k = data.kohort, forsta = k.motSenaste[0];
    var f = framskrivningensForandring(k, forsta.ar);
    return "<p>Om kohorterna vore oförändrade skulle " + esc(data.kommun) + " ha <strong>" +
      talSv(k.framskrivning[String(forsta.ar)]) + "</strong> " + ENHET +
      " i åldern " + esc(k.aldrar[0]) + "–" + esc(k.aldrar[1]) + " år " + esc(forsta.ar) +
      " – de finns redan i kommunen, de är bara yngre än så. År " +
      esc(k.sistaAr) + " är samma tal <strong>" +
      talSv(k.framskrivning[String(k.sistaAr)]) + "</strong>, " + f.ord +
      " med " + talSv(f.pct, 0) + " %.</p>";
  }

  function arenUnder(under) {
    return under.length === 1 ? "år " + esc(under[0].ar)
      : esc(under[0].ar) + "–" + esc(under[under.length - 1].ar);
  }

  function underText(k, senaste) {
    var u = underFramskrivningen(k.motSenaste);
    if (!u) return "";
    var kort = k.traffsakerhet[0];
    return "<p>Kommunens prognos från " + esc(senaste.prognosAr) + " ligger " +
      "<strong>under</strong> framskrivningen för " + arenUnder(u.under) +
      " – som mest " + talSv(Math.abs(u.storst.diff)) + " " + ENHET +
      " (" + talSv(u.pct, 1) + " %) år " + esc(u.storst.ar) + ". För att " +
      "den ska slå in krävs en negativ nettoförändring i de kohorterna, " +
      "vilket i den här åldersgruppen huvudsakligen skulle kunna komma " +
      "från nettoutflyttning. Framskrivningen har legat " +
      talSv(Math.abs(kort.medelPct), 1) + " % " +
      K.riktning(kort.medelPct, 1,
        { upp: "för högt", ner: "för lågt", noll: "från utfallet" }) +
      " ett år framåt, men i en helt " +
      "annan storleksordning än den skillnaden.</p>";
  }

  /* Slutsats: var kommunens prognos ligger i förhållande till de barn
     som redan bor här. */
  function visaSlutsats(data, senaste) {
    if (!data.kohort.motSenaste.length || !senaste) return;
    el("slutsats-kohort").innerHTML =
      framskrivningenText(data) + underText(data.kohort, senaste);
  }

  function kohortRad(k, a) {
    var rad = k.motSenaste.filter(function (r) { return r.ar === a; })[0];
    var kallor = k.ursprung[String(a)];
    return "<tr><th scope=\"row\">" + a + "</th><td>" +
      talSv(k.framskrivning[String(a)]) + "</td><td>" +
      esc(kallor[0].alder) + "–" + esc(kallor[kallor.length - 1].alder) + " år</td><td>" +
      talEllerStreck(rad && rad.kommun) + "</td><td>" +
      (rad ? K.medTecken(rad.diff) : "–") +
      "</td></tr>";
  }

  function kohortTabell(k) {
    return "<caption>Kohortframskrivningen jämförd med kommunens " +
      "senaste prognos, antal " + ENHET + ".</caption>" +
      "<thead><tr><th scope=\"col\">År</th>" +
      "<th scope=\"col\">Kohortframskrivning</th>" +
      "<th scope=\"col\">Åldrar " + esc(k.basAr) + "</th>" +
      "<th scope=\"col\">Kommunens prognos</th>" +
      "<th scope=\"col\">Skillnad</th></tr></thead><tbody>" +
      Object.keys(k.framskrivning).map(Number).sort(function (a, b) { return a - b; })
        .map(function (a) { return kohortRad(k, a); }).join("") + "</tbody>";
  }

  function initKohort(data) {
    if (!data.kohort || !el("diagram-kohort")) return;
    var senaste = senastePrognos(data);
    ritaKohort(data, kohortAr(data), senaste);
    el("kalla-kohort").textContent = kohortKalla(data.kohort);
    K.sattDataNot("not-kohort", kohortNot(data.kohort));
    visaSlutsats(data, senaste);
    el("tabell-kohort").innerHTML = kohortTabell(data.kohort);
    el("sektion-kohort").hidden = false;
  }

  S.framskrivningensForandring = framskrivningensForandring;
  S.underFramskrivningen = underFramskrivningen;
  S.initKohort = initKohort;
})();
