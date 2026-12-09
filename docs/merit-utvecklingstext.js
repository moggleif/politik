/* Meritvärden på Kungsbackas gymnasieskolor — avsnitt 1:s slutsatstext
   och tabell. Alla merit-filer delar läget och hjälparna genom
   window.MERITSIDA. */
(function () {
  "use strict";

  var K = window.KIS;
  var el = K.el;
  var talSv = K.talSv;
  var esc = K.esc;
  var S = window.MERITSIDA;
  var L = S.lage;
  var arsskala = S.arsskala;

  /* Bara serier som finns både första och sista året går att jämföra över
     hela perioden. Övriga har startat eller lagts ned däremellan. Störst
     ökning först. */
  function helaPerioden(serier, k) {
    var ar = arsskala();
    var rader = serier.map(function (s) {
      var a = s.varden[ar.indexOf(k.forsta)], b = s.varden[ar.indexOf(k.sista)];
      return (a !== null && b !== null)
        ? { etikett: s.etikett, forsta: a, sista: b, diff: b - a } : null;
    }).filter(Boolean);
    rader.sort(function (a, b) { return b.diff - a.diff; });
    return rader;
  }

  /* Serierna kommer sorterade efter senaste kända värde, så den första
     med ett värde sista året är högst. */
  function hogstOchLagst(serier, k) {
    var ar = arsskala();
    var senast = serier.map(function (s) {
      var v = s.varden[ar.indexOf(k.sista)];
      return v === null ? null : { etikett: s.etikett, v: v };
    }).filter(Boolean);
    if (!senast.length) return "";
    var hogst = senast[0], lagst = senast[senast.length - 1];
    return "<p><strong>" + esc(k.sista) + "</strong> hade " + esc(hogst.etikett) +
      " högst " + k.matt + " (" + talSv(hogst.v, 1) + ")" +
      (senast.length > 1
        ? " och " + esc(lagst.etikett) + " lägst (" + talSv(lagst.v, 1) + ").</p>"
        : ".</p>");
  }

  function antalHogre(rader, k) {
    var stigande = rader.filter(function (r) { return r.diff > 0; }).length;
    if (rader.length === 1) {
      return "<p>" + (k.valt ? "Den enda inriktningen" : "Det enda programmet") +
        " som har värden både " + esc(k.forsta) + " och " + esc(k.sista) + " har " +
        (stigande ? "<strong>högre</strong>" : "<strong>lägre</strong>") +
        " " + k.matt + " " + esc(k.sista) + " än " + esc(k.forsta) + ".";
    }
    return "<p>Av de " + rader.length + " " +
      (k.valt ? "inriktningar" : "program") + " som har värden både " +
      esc(k.forsta) + " och " + esc(k.sista) + " har <strong>" + stigande +
      "</strong> högre " + k.matt + " " + esc(k.sista) + " än " +
      esc(k.forsta) + ".";
  }

  function storstaForandringar(rader) {
    var upp = rader[0], ner = rader[rader.length - 1];
    if (rader.length < 2) return "";
    return (upp.diff > 0
      ? " Störst ökning har " + esc(upp.etikett) + ": " +
        talSv(upp.forsta, 1) + " till " + talSv(upp.sista, 1) + " (+" +
        talSv(upp.diff, 1) + ")."
      : "") +
      (ner.diff < 0
        ? " Störst minskning har " + esc(ner.etikett) + ": " +
          talSv(ner.forsta, 1) + " till " + talSv(ner.sista, 1) + " (−" +
          talSv(Math.abs(ner.diff), 1) + ")."
        : "");
  }

  function forandringsStycke(serier, k) {
    var rader = helaPerioden(serier, k);
    if (!rader.length) return "";
    return antalHogre(rader, k) + storstaForandringar(rader) + "</p>";
  }

  function vadVardetAr(valt) {
    return valt
      ? "<p>Varje värde är medelmeritvärdet för de elever som antogs till " +
        "inriktningen det året. Rapporterna redovisar inte hur många elever " +
        "som antogs, så antalet elever bakom varje punkt framgår inte av " +
        "datat.</p>"
      : "<p>Varje värde är ett ovägt genomsnitt av programmets inriktningars " +
        "medelmeritvärden det året. Rapporterna redovisar inte hur många " +
        "elever som antogs, så inriktningarna kan inte vägas efter storlek: " +
        "en inriktning med få antagna räknas lika mycket som en med många. " +
        "Talet är därför inte elevernas genomsnitt på programmet.</p>";
  }

  /* Utan valt program är varje serie ett programs ovägda snitt av sina
     inriktningar, inte ett medelmeritvärde för en elevgrupp. */
  function ritaSlutsatsUtveckling(serier, valt) {
    var k = {
      valt: valt,
      forsta: L.data.ar[0],
      sista: L.data.ar[L.data.ar.length - 1],
      matt: valt ? "medelmeritvärde" : "ovägt inriktningssnitt"
    };
    el("slutsats-utveckling").innerHTML = hogstOchLagst(serier, k) +
      forandringsStycke(serier, k) + vadVardetAr(valt);
  }

  function tabellhuvud(forsta) {
    return "<thead><tr><th scope=\"col\">" + forsta + "</th>" +
      L.data.ar.map(function (a) {
        return "<th scope=\"col\">" + esc(a) + "</th>";
      }).join("") + "</tr></thead>";
  }

  function tabellrad(etikett, varden, cell) {
    return "<tr><td>" + esc(etikett) + "</td>" +
      L.data.ar.map(function (a) {
        var v = varden[String(a)];
        return "<td>" + (v ? cell(v) : "–") + "</td>";
      }).join("") + "</tr>";
  }

  function medel(v) { return talSv(v.medel, 1); }

  function inriktningstabell(valt) {
    var serie = L.data.program.filter(function (p) { return p.etikett === valt; })[0];
    var bytt = serie.inriktningar.filter(function (i) {
      return i.tidigareNamn.length;
    }).map(function (i) {
      return " " + esc(i.namn) + " hette tidigare " + esc(i.tidigareNamn.join(" och ")) + ".";
    }).join("");
    return "<caption>Medelmeritvärde per inriktning och år, " + esc(valt) +
      ". Tomt fält betyder att inriktningen inte fanns eller att ingen " +
      "antogs det året." + bytt + "</caption>" + tabellhuvud("Inriktning") +
      "<tbody>" + serie.inriktningar.map(function (i) {
        return tabellrad(i.namn, i.varden, medel);
      }).join("") + "</tbody>";
  }

  /* Skolan står redan i etiketten för de program som gått parallellt.
     Bokstaven behövs bara för ett program som bytt hus mitt i serien. */
  function programcell(p) {
    if (p.skolor.length < 2) return medel;
    return function (v) { return medel(v) + " " + esc(v.skola.charAt(0)); };
  }

  function programtabell() {
    var rader = L.data.program;
    var flyttade = rader.filter(function (p) { return p.skolor.length > 1; });
    return "<caption>Ovägt genomsnitt av inriktningarnas medelmeritvärden, " +
      "per program och år." +
      (flyttade.length
        ? " Bokstaven visar vilken skola som hade programmet det året: " +
          "A = Aranäsgymnasiet, E = Elof Lindälvs gymnasium."
        : "") +
      " Tomt fält betyder att programmet inte fanns eller att ingen antogs " +
      "det året." + namnbytesText() + "</caption>" + tabellhuvud("Program") +
      "<tbody>" + rader.map(function (p) {
        return tabellrad(p.etikett, p.varden, programcell(p));
      }).join("") + "</tbody>";
  }

  function ritaTabellUtveckling(valt) {
    el("tabell-utveckling").innerHTML =
      valt ? inriktningstabell(valt) : programtabell();
  }

  /* Program som bytt namn under perioden. Skrivs ut i klartext, med det år
     det gamla namnet användes sista gången. */
  function namnbytesText() {
    var texter = L.data.program.filter(function (p) {
      return p.tidigareNamn && p.tidigareNamn.length;
    }).map(function (p) {
      var sistaAret = Object.keys(p.varden).filter(function (a) {
        return p.varden[a].namn;
      }).sort().pop();
      return " " + esc(p.namn) + " hette " + esc(p.tidigareNamn.join(" och ")) +
        " till och med " + esc(sistaAret) + ".";
    });
    return texter.join("");
  }

  S.ritaSlutsatsUtveckling = ritaSlutsatsUtveckling;
  S.ritaTabellUtveckling = ritaTabellUtveckling;
})();
