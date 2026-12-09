/* Förtidsröstningen — lokalerna, "Kort sagt", källorna och varningen.
   Alla fortidsrostning-filer delar läget och hjälparna genom
   window.FORTIDSSIDA. */
(function () {
  "use strict";

  var K = window.KIS;
  var el = K.el;
  var talSv = K.talSv;
  var esc = K.esc;
  var sakerUrl = K.sakerUrl;
  var F = window.FORTIDSLAGE;
  var datumSv = F.datumSv;
  var datumTidSv = F.datumTidSv;
  var S = window.FORTIDSSIDA;

  /* ---------- Topplista över lokaler ---------- */

  function lokalRad(medKommun) {
    return function (l, i) {
      return "<tr><td>" + (i + 1) + "</td><th scope=\"row\">" + esc(l.namn) + "</th>" +
        (medKommun ? "<td>" + esc(l.kommun) + "</td>" : "") + "<td>" +
        talSv(l.total) + "</td><td>" + (l.andel === null ? "&ndash;" : talSv(l.andel, 1) + "&nbsp;%") +
        "</td><td>" + esc(l.dagarMedRoster) + "</td><td>" + talSv(l.storstaDag) + "</td></tr>";
    };
  }

  function lokalHuvud(medKommun) {
    return "<thead><tr><th scope=\"col\">#</th><th scope=\"col\">Röstningslokal</th>" +
      (medKommun ? "<th scope=\"col\">Kommun</th>" : "") +
      "<th scope=\"col\">Röster</th><th scope=\"col\">Andel</th>" +
      "<th scope=\"col\">Dagar med röster</th><th scope=\"col\">Största dag</th></tr></thead>";
  }

  function topplista(L, nu) {
    var medKommun = nu.typ !== "kommun";
    var med = nu.lokaler.filter(function (l) { return l.total > 0; });
    el("tabell-lokaler").innerHTML = lokalHuvud(medKommun) + "<tbody>" +
      med.map(lokalRad(medKommun)).join("") + "</tbody>";
    var alla = el("detalj-lokaler-alla");
    alla.hidden = nu.lokalerKapad;
    el("tabell-lokaler-alla").innerHTML = nu.lokalerKapad ? "" :
      lokalHuvud(medKommun) + "<tbody>" + nu.lokaler.map(lokalRad(medKommun)).join("") + "</tbody>";
    var sistaDag = L.dagar.length ? L.dagar[L.dagar.length - 1] : null;
    el("kalla-lokaler").textContent = "Källa: Valmyndigheten. " +
      (nu.lokalerKapad
        ? "De " + med.length + " största av " + talSv(nu.antalLokaler) + " lokaler"
        : med.length + " av " + nu.antalLokaler + " lokaler har tagit emot röster") +
      (sistaDag ? " t.o.m. " + datumSv(sistaDag.datum) : "") + ".";
  }

  /* ---------- Kort sagt ---------- */

  function kortSagt(data, L, nu, da) {
    K.visaKortSagt(F.kortSagt(data, L, nu, da));
  }

  /* ---------- Källor, ångerröster, varning ---------- */

  function kallor(nu, da, aldre) {
    var rader = [];
    [nu, da].concat(aldre).forEach(function (v) {
      if (!v) return;
      var url = sakerUrl(v.kallaUrl), sida = sakerUrl(v.sidaUrl);
      rader.push("<li><span class=\"titel\">" + esc(v.kalla) + "</span><br>" +
        "<span class=\"detalj\">Hämtad " + datumTidSv(v.hamtad) + ".</span>" +
        "<span class=\"lankar\">" + (url ? '<a href="' + url + '">CSV-filen</a>' : "") +
        (sida ? '<a href="' + sida + '">Valmyndighetens sida</a>' : "") + "</span></li>");
      if (v.rostberattigade) {
        var rb = v.rostberattigade, rurl = sakerUrl(rb.kallaUrl);
        rader.push("<li><span class=\"titel\">" + esc(rb.kalla) + "</span><br>" +
          "<span class=\"detalj\">" + talSv(rb.riksdag) + " röstberättigade i riksdagsvalet, " +
          talSv(rb.valdistrikt) + " valdistrikt. Hämtad " + datumTidSv(rb.hamtad) + ".</span>" +
          "<span class=\"lankar\">" + (rurl ? '<a href="' + rurl + '">Excel-filen</a>' : "") + "</span></li>");
      }
    });
    el("lista-kallor").innerHTML = rader.join("");
  }

  function varning(data, nu) {
    var v = el("varning");
    if (!v) return;
    var text = F.varning(data, nu, Date.now());
    v.hidden = !text;
    if (text) v.innerHTML = text;
  }

  S.topplista = topplista;
  S.kortSagt = kortSagt;
  S.kallor = kallor;
  S.varning = varning;
})();
