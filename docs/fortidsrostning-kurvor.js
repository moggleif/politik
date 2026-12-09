/* Förtidsröstningen — nyckeltalen, kurvorna och staplarna per dag. Alla
   fortidsrostning-filer delar läget och hjälparna genom
   window.FORTIDSSIDA. */
(function () {
  "use strict";

  var K = window.KIS;
  var FARG = K.FARG;
  var el = K.el;
  var talSv = K.talSv;
  var esc = K.esc;
  var F = window.FORTIDSLAGE;
  var datumSv = F.datumSv;
  var kvarText = F.kvarText;
  var dagVid = F.dagVid;
  var S = window.FORTIDSSIDA;
  var FARG_NU = S.FARG_NU;
  var FARG_DA = S.FARG_DA;
  var FARG_PAGAR = S.FARG_PAGAR;
  var FARG_ALDRE = S.FARG_ALDRE;
  var STRECK_ALDRE = S.STRECK_ALDRE;
  var skala = S.skala;
  var etiketter = S.etiketter;
  var basOptions = S.basOptions;
  var prognosDatasets = S.prognosDatasets;

  /* ---------- Nyckeltal ---------- */

  function nyckeltal(data, L, da) {
    el("nyckeltal").innerHTML = F.nyckeltal(data, L, da).join("");
    el("kalla-nyckeltal").textContent = F.nyckeltalKalla(data);
  }

  /* ---------- Kurvor: antal och andel ----------
     `V` är vyn: läget L, valen nu, da och aldre och prognosen P. */

  function linjeSerie(val, dagar, stil) {
    var farg = stil.farg;
    return {
      label: String(val.ar),
      data: dagar.map(function (d) { return d ? stil.varde(d) : null; }),
      borderColor: farg,
      backgroundColor: farg,
      borderWidth: stil.tjock ? 3 : 2,
      borderDash: stil.streck || [],
      pointRadius: dagar.map(function (d) { return d && d.pagar ? 5 : 3; }),
      pointHoverRadius: 6,
      pointBackgroundColor: dagar.map(function (d) { return d && d.pagar ? FARG.surface : farg; }),
      pointBorderColor: farg,
      pointBorderWidth: 2,
      pointStyle: stil.tjock ? "circle" : "rect",
      spanGaps: false,
      tension: 0.1
    };
  }

  function dagarVid(kvar, dagar) {
    return kvar.map(function (k) { return dagVid(dagar, k); });
  }

  /* Äldre val: tunna, utan punkter, skilda med streckning. */
  function aldreSerie(val, i, kvar, varde) {
    var s = linjeSerie(val, dagarVid(kvar, val.dagar), { farg: FARG_ALDRE,
      streck: STRECK_ALDRE[i % STRECK_ALDRE.length], varde: varde(val) });
    s.borderWidth = 1.5;
    s.pointRadius = 0;
    s.pointStyle = "line";
    return s;
  }

  function kurvSerier(kvar, V, kurva) {
    var datasets = [linjeSerie(V.nu, dagarVid(kvar, V.L.dagar),
      { farg: FARG_NU, streck: [], varde: kurva.varde(V.nu), tjock: true })];
    if (V.da) {
      datasets.push(linjeSerie(V.da, dagarVid(kvar, V.da.dagar),
        { farg: FARG_DA, streck: [6, 4], varde: kurva.varde(V.da) }));
    }
    (kurva.aldre || []).forEach(function (val, i) {
      datasets.push(aldreSerie(val, i, kvar, kurva.varde));
    });
    if (V.P) datasets = datasets.concat(prognosDatasets(V.P, kvar, kurva.varde, V.nu));
    return datasets;
  }

  function ritaKurva(id, V, kurva) {
    var kvar = skala(V.nu, V.da);
    var chart = K.rita(id, {
      type: "line",
      data: { labels: etiketter(kvar, V.L, V.da), datasets: kurvSerier(kvar, V, kurva) },
      options: basOptions(V, kurva)
    }, 360);
    chart.$kvar = kvar;
    K.aktiveraToning(chart);
  }

  function ackKalla(V) {
    return "Källa: Valmyndigheten. Valdagen är 0." +
      (V.aldre.length ? " Tunna grå linjer: " + V.aldre.map(function (v) { return v.ar; }).join(", ") + "." : "") +
      (V.L.pagaende ? " Ofylld punkt = pågående dag, ofullständig siffra." : "") +
      (V.P ? " Den prickade orange linjen och det orange fältet är den prognos som" +
           " ställdes " + datumSv(V.P.brytpunkt.datum) + ", vid " +
           kvarText(V.P.brytpunkt.kvar) + "; de är räknade, inte uppmätta." : "");
  }

  function ritaAck(V) {
    ritaKurva("diagram-ack", V, {
      varde: function () { return function (d) { return d.ack; }; },
      ytitel: "Förtidsröster sammanlagt",
      etikett: function (it) { return it.dataset.label + ": " + talSv(it.parsed.y); },
      aldre: V.aldre
    });
    el("kalla-ack").textContent = ackKalla(V);
  }

  function andelAvRostberattigade(val) {
    var rb = val.rostberattigade ? val.rostberattigade.riksdag : null;
    return function (d) { return rb ? 100 * d.ack / rb : null; };
  }

  function ritaAndel(V) {
    var L = V.L, sektion = el("sektion-andel");
    if (!L.rbNu) {
      K.taBortDiagram("diagram-andel");
      sektion.hidden = true;
      return;
    }
    sektion.hidden = false;
    ritaKurva("diagram-andel", V, {
      varde: andelAvRostberattigade,
      ytitel: "Andel av de röstberättigade (%)",
      etikett: function (it) { return it.dataset.label + ": " + talSv(it.parsed.y, 1) + " %"; },
      ytick: function (v) { return talSv(v) + " %"; }
    });
    el("kalla-andel").textContent = "Källa: Valmyndigheten. Röstberättigade i riksdagsvalet: " +
      talSv(L.rbNu) + " (" + V.nu.ar + ")" + (L.rbDa ? ", " + talSv(L.rbDa) + " (" + V.da.ar + ")" : "") + "." +
      (V.P ? " Orange: den ställda prognosen, se rutan ovanför." : "");
  }

  /* ---------- Staplar per dag ---------- */

  function dagStaplar(kvar, V) {
    var nuDagar = dagarVid(kvar, V.L.dagar);
    var datasets = [];
    if (V.da) {
      datasets.push({
        label: String(V.da.ar),
        data: dagarVid(kvar, V.da.dagar).map(function (d) { return d ? d.antal : null; }),
        backgroundColor: FARG_DA, borderWidth: 0, borderRadius: 3, borderSkipped: false,
        grouped: false, barPercentage: 0.9, categoryPercentage: 0.9, order: 2
      });
    }
    datasets.push({
      label: String(V.nu.ar),
      data: nuDagar.map(function (d) { return d ? d.antal : null; }),
      backgroundColor: nuDagar.map(function (d) { return d && d.pagar ? FARG_PAGAR : FARG_NU; }),
      borderColor: FARG_NU,
      borderWidth: nuDagar.map(function (d) { return d && d.pagar ? 2 : 0; }),
      borderRadius: 3, borderSkipped: false,
      grouped: false, barPercentage: 0.9, categoryPercentage: 0.5, order: 1
    });
    return datasets;
  }

  function ritaDag(V) {
    var kvar = skala(V.nu, V.da);
    var opt = basOptions(V, { ytitel: "Förtidsröster per dag", etikett: function (it) {
      return it.dataset.label + ": " + talSv(it.parsed.y);
    } });
    opt.plugins.legend.labels.usePointStyle = false;
    var chart = K.rita("diagram-dag", {
      type: "bar",
      data: { labels: etiketter(kvar, V.L, V.da), datasets: dagStaplar(kvar, V) },
      options: opt
    }, 340);
    chart.$kvar = kvar;
    el("kalla-dag").textContent = "Källa: Valmyndigheten." +
      (V.L.pagaende ? " Ljusblå stapel = pågående dag, ofullständig siffra." : "");
    tabellDagar(V.L, V.nu, V.da);
  }

  function tabellDagar(L, nu, da) {
    var rader = L.dagar.map(function (d) {
      var dd = da && dagVid(da.dagar, d.kvar);
      return "<tr><th scope=\"row\">" + esc(datumSv(d.datum, d.veckodag)) +
        (d.pagar ? " (pågår)" : "") + "</th><td>" + esc(d.kvar) + "</td><td>" +
        talSv(d.antal) + "</td><td>" + talSv(d.ack) + "</td><td>" +
        (L.rbNu ? talSv(100 * d.ack / L.rbNu, 1) + "&nbsp;%" : "&ndash;") + "</td><td>" +
        (dd ? talSv(dd.antal) : "&ndash;") + "</td><td>" +
        (dd ? talSv(dd.ack) : "&ndash;") + "</td></tr>";
    }).join("");
    el("tabell-dagar").innerHTML =
      "<thead><tr><th scope=\"col\">Dag " + esc(nu.ar) + "</th><th scope=\"col\">Dagar kvar</th>" +
      "<th scope=\"col\">Antal</th><th scope=\"col\">Ackumulerat</th><th scope=\"col\">Andel</th>" +
      "<th scope=\"col\">Antal " + (da ? esc(da.ar) : "") + "</th>" +
      "<th scope=\"col\">Ackumulerat " + (da ? esc(da.ar) : "") + "</th></tr></thead>" +
      "<tbody>" + rader + "</tbody>";
  }

  S.nyckeltal = nyckeltal;
  S.ritaAck = ritaAck;
  S.ritaAndel = ritaAndel;
  S.ritaDag = ritaDag;
})();
