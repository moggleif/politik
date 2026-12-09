/* Valresultat per valdistrikt — diagram 2, förändringen mellan två val,
   och tabellen. Alla valresultat-filer delar läget och hjälparna genom
   window.VALSIDA (#123). */
(function () {
  "use strict";

  var K = window.KIS;
  var FARG = K.FARG;
  var el = K.el;
  var talSv = K.talSv;
  var esc = K.esc;
  var V = window.VALUPPSLAG;
  var distriktSerie = V.distriktSerie;
  var S = window.VALSIDA;
  var L = S.lage;
  var arStr = S.arStr;
  var tecken = S.tecken;
  var procentenheter = S.procentenheter;
  var tonad = S.tonad;
  var valdaSlugar = S.valdaSlugar;
  var partiNamn = S.partiNamn;
  var valtParti = S.valtParti;
  var valtMatt = S.valtMatt;
  var valdOvergang = S.valdOvergang;
  var visaOvergang = S.visaOvergang;
  var varde = S.varde;

  /* ---------- Diagram 2: förändringen mellan två val ---------- */

  /* Liggande staplar: här är x måttaxeln. Nollinjen ritas mörkare än
     rutnätet, eftersom det är den staplarna växer ut från åt båda hållen. */
  function forandringsAxel() {
    var axel = K.mattAxel({
      titel: valtMatt() === "antal"
        ? "Förändring i antal röster" : "Förändring i procentenheter"
    });
    axel.grid.color = function (c) {
      return c.tick.value === 0 ? FARG.ink2 : FARG.grid;
    };
    return axel;
  }

  function forandring(d, overgang, parti) {
    var delar = overgang.split("-");
    var fore = delar[0], efter = delar[1];
    if (!d.jamforbart[overgang]) return null;
    var serie = distriktSerie(d, true);
    var a = varde(serie, parti, fore), b = varde(serie, parti, efter);
    if (a === null || b === null) return null;
    return b - a;
  }

  /* Distrikten som går att jämföra, störst förändring först, och
     namnen på dem som inte gör det. */
  function forandringar(parti, overgang) {
    var poster = [];
    var utelamnade = [];
    L.data.distrikt.forEach(function (d) {
      var f = forandring(d, overgang, parti);
      if (f === null) utelamnade.push(d.namn);
      else poster.push({ namn: d.namn, slug: d.slug, v: f });
    });
    poster.sort(function (a, b) { return b.v - a.v; });
    return { poster: poster, utelamnade: utelamnade };
  }

  function forandringsFarger(poster) {
    var nagraValda = valdaSlugar().length > 0;
    return poster.map(function (p) {
      var stark = p.v >= 0 ? FARG.bla : FARG.rod;
      return (!nagraValda || L.valda[p.slug]) ? stark : tonad(stark);
    });
  }

  function forandringsOptions() {
    return {
      indexAxis: "y",
      responsive: true,
      maintainAspectRatio: false,
      plugins: {
        legend: { display: false },
        tooltip: {
          callbacks: {
            label: function (it) {
              return valtMatt() === "antal"
                ? tecken(it.parsed.x) + " röster"
                : procentenheter(it.parsed.x);
            }
          }
        }
      },
      scales: {
        x: forandringsAxel(),
        y: K.kategoriAxel({ ticks: { autoSkip: false, font: { size: 11 } } })
      }
    };
  }

  function forandringsData(poster, etikett) {
    var farger = forandringsFarger(poster);
    return {
      labels: poster.map(function (p) { return p.namn; }),
      datasets: [{
        label: etikett,
        data: poster.map(function (p) { return p.v; }),
        backgroundColor: farger,
        borderColor: farger,
        borderWidth: 1
      }]
    };
  }

  function ritaForandring() {
    var parti = valtParti();
    var overgang = valdOvergang();
    var urval = forandringar(parti, overgang);
    var chart = K.rita("diagram-forandring", {
      type: "bar",
      data: forandringsData(urval.poster, partiNamn(parti) + ", " + visaOvergang(overgang)),
      options: forandringsOptions()
    }, Math.max(320, 22 * urval.poster.length + 90));

    el("rubrik-forandring").textContent =
      "Var gick " + partiNamn(parti) + " fram, och var backade det?";
    K.sattDataNot("not-forandring", urval.utelamnade.length
      ? "Utelämnade, eftersom valdistriktet ritades om eller inte fanns " +
        "båda åren: " + esc(urval.utelamnade.join(", ")) + "."
      : "");
    return chart;
  }

  /* ---------- Tabellen ---------- */

  function tabellRad(d, parti, overgang) {
    var serie = distriktSerie(d, true);
    var celler = arStr().map(function (a) {
      var v = varde(serie, parti, a);
      return v === null ? "–"
        : (valtMatt() === "antal" ? talSv(v) : talSv(v, 1));
    });
    var f = forandring(d, overgang, parti);
    celler.push(f === null ? "–"
      : (valtMatt() === "antal" ? tecken(f) : tecken(f, 1)));
    var markerad = L.valda[d.slug] ? ' class="rad-markerad"' : "";
    return "<tr" + markerad + "><th scope=\"row\">" + esc(d.namn) + "</th>" +
      celler.map(function (c) { return "<td>" + c + "</td>"; }).join("") +
      "</tr>";
  }

  function ritaTabell() {
    var parti = valtParti();
    var overgang = valdOvergang();
    var rubriker = ["Valdistrikt"].concat(arStr().map(function (a) {
      return a + (valtMatt() === "antal" ? "" : " %");
    })).concat(["Förändring " + visaOvergang(overgang)]);
    var kropp = L.data.distrikt.map(function (d) {
      return tabellRad(d, parti, overgang);
    }).join("");

    el("tabell-distrikt").innerHTML =
      "<caption>" + esc(partiNamn(parti)) + " i " + esc(L.data.valKort) +
      ", per valdistrikt. " +
      "– betyder att distriktet inte fanns eller inte går att jämföra. " +
      "Tabellen visar distriktens egna röster; indikatorerna för de år ett " +
      "distrikt inte fanns finns bara i diagrammen." +
      "</caption><thead><tr>" +
      rubriker.map(function (r) {
        return '<th scope="col">' + esc(r) + "</th>";
      }).join("") + "</tr></thead><tbody>" + kropp + "</tbody>";
  }

  S.forandring = forandring;
  S.ritaForandring = ritaForandring;
  S.ritaTabell = ritaTabell;
})();
