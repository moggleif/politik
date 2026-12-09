/* Kommunfullmäktiges möten — inlägg per parti ur Screen9-sändningarnas
   kapitelmarkeringar. */
(function () {
  "use strict";

  var K = window.KIS;
  var S = window.FMSIDA;
  var FARG = K.FARG;
  var el = K.el;
  var talSv = K.talSv;
  var esc = K.esc;
  var visa = K.visaTal;

  function period(p) { return p.ar[0] + "–" + p.ar[p.ar.length - 1]; }

  function partierOptions(p) {
    var rader = p.totalt;
    var opt = K.diagramStomme({
      legend: { display: false },
      tooltip: {
        title: function (it) { return it[0].label; },
        label: function (it) {
          var r = rader[it.dataIndex];
          return [talSv(r.totalt) + " inlägg", talSv(r.anforanden) + " anföranden, " +
            talSv(r.repliker) + " repliker, " + talSv(r.ordningsfragor) + " ordningsfrågor"];
        }
      }
    });
    opt.indexAxis = "y";
    opt.scales = {
      x: K.mattAxel({ titel: "Antal inlägg " + period(p), franNoll: true }),
      y: K.kategoriAxel({ ticks: { autoSkip: false } })
    };
    return opt;
  }

  function ritaPartiDiagram(p) {
    var rader = p.totalt;
    K.rita("diagram-partier", {
      type: "bar",
      data: {
        labels: rader.map(function (r) { return r.parti; }),
        datasets: [{
          label: "Inlägg",
          data: rader.map(function (r) { return r.totalt; }),
          backgroundColor: FARG.bla,
          borderRadius: 3,
          maxBarThickness: 24
        }]
      },
      options: partierOptions(p)
    }, Math.max(260, rader.length * 34 + 80));
    el("kalla-partier").textContent = "Källa: kapitelmarkeringarna i Screen9-sändningarna " +
      period(p) + ".";
  }

  /* Partiets inlägg ett år; null (en lucka) när partiet inte finns det året. */
  function arsInlagg(p, parti, ar) {
    var t = (p.perAr[String(ar)] || []).filter(function (x) { return x.parti === parti; })[0];
    return t ? t.totalt : null;
  }

  function partirad(p, r) {
    return "<tr><th scope=\"row\">" + esc(r.parti) + "</th>" +
      p.ar.map(function (a) { return "<td>" + visa(arsInlagg(p, r.parti, a)) + "</td>"; }).join("") +
      "<td>" + visa(r.anforanden) + "</td><td>" + visa(r.repliker) + "</td><td>" +
      visa(r.ordningsfragor) + "</td><td>" + visa(r.totalt) + "</td></tr>";
  }

  function ritaPartier() {
    var p = S.data.partier;
    ritaPartiDiagram(p);
    K.sattDataNot("not-partier",
      "Beteckningarna står som i kapitelmarkeringarna och har inte ändrats här. " +
      "Samma parti kan därför förekomma under två beteckningar. Ett inlägg utan " +
      "partibeteckning räknas för sig.");
    el("tabell-partier").innerHTML =
      S.huvud(["Parti"].concat(p.ar.map(esc), ["Anföranden", "Repliker", "Ordningsfrågor", "Totalt"])) +
      "<tbody>" + p.totalt.map(function (r) { return partirad(p, r); }).join("") + "</tbody>";
  }

  S.arsInlagg = arsInlagg;
  S.ritaPartier = ritaPartier;
})();
