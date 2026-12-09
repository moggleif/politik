/* Platser på gymnasieprogrammen — avsnitt 1, platserna program för
   program. Alla platser-filer delar läget och hjälparna genom
   window.PLATSSIDA. */
(function () {
  "use strict";

  var K = window.KIS;
  var el = K.el;
  var talSv = K.talSv;
  var esc = K.esc;
  var S = window.PLATSSIDA;
  var L = S.lage;
  var arsskala = S.arsskala;
  var lasaret = S.lasaret;
  var programmen = S.programmen;
  var forstaPlanerade = S.forstaPlanerade;
  var markeringar = S.markeringar;
  var programSerier = S.programSerier;
  var programDiagram = S.programDiagram;
  var arsTabell = S.arsTabell;

  /* ---------- Avsnitt 1: platserna program för program ---------- */

  function valtsProgram(valt) {
    return programmen().filter(function (x) { return x.namn === valt; })[0];
  }

  function inriktningsSerier(program, ar) {
    return program.inriktningar.map(function (i) {
      return {
        etikett: i.namn,
        varden: ar.map(function (a) {
          var v = i.varden[String(a)];
          return v === undefined ? null : v;
        }),
        skola: ar.map(function () { return null; })
      };
    });
  }

  /* Skolan står bara i pekrutan de år programmet fanns på båda skolorna. */
  function skolaOchIMV(serie, p, arLista) {
    serie.skola = arLista.map(function (a) {
      var v = p.varden[String(a)];
      return v && v.antalSkolor > 1 ? v.skola : null;
    });
    serie.varavIMV = arLista.map(function (a) {
      var v = p.varden[String(a)];
      return v ? v.varavIMV : null;
    });
  }

  function serier(valt) {
    var ar = arsskala();
    if (!valt) {
      return programSerier(ar, function (p, a) {
        return p.varden[a] ? p.varden[a].platser : null;
      }, skolaOchIMV);
    }
    var valtProgram = valtsProgram(valt);
    if (!valtProgram || !valtProgram.inriktningar.length) return [];
    return inriktningsSerier(valtProgram, ar);
  }

  var platsEtikett = function (it) {
    var i = it.dataIndex, d = it.dataset;
    var t = [d.label + ": " + talSv(it.parsed.y) + " platser"];
    if (d.skola && d.skola[i]) t.push(d.skola[i]);
    if (d.varavIMV && d.varavIMV[i]) {
      t.push("Varav " + talSv(d.varavIMV[i]) +
        " sökbara via programinriktat val");
    }
    return t;
  };

  function utvecklingsKalla(valt, rader) {
    var planerat = forstaPlanerade();
    return (valt
      ? "Platser per inriktning, " + valt + ". Bara de år handlingen " +
        "redovisar inriktningarna var för sig har värden."
      : "Antal platser som nämnden beslutat att programmet ska erbjuda, " +
        "summerat över kommunens båda gymnasieskolor.") +
      (planerat === null ? ""
        : " Det streckade strecket markerar övergången till läsåret " +
          lasaret(planerat) + ", som ännu bara är planerat.") +
      toningsrad(rader);
  }

  function ritaUtveckling() {
    var valt = el("program-valjare").value;
    var rader = programDiagram("diagram-utveckling", {
      ar: arsskala(),
      rader: serier(valt).filter(function (s) {
        return s.varden.some(function (v) { return v !== null; });
      }),
      ytitel: "Antal platser",
      markeringar: markeringar(),
      etikett: platsEtikett
    });
    el("kalla-utveckling").textContent = utvecklingsKalla(valt, rader);
    el("slutsats-utveckling").innerHTML = valt ? "" : platsSlutsats();
    ritaTabell(valt);
  }

  function toningsrad(rader) {
    return rader.length > 3
      ? " Peka på ett namn i teckenförklaringen så tonas de andra linjerna " +
        "ned; klicka för att dölja linjen."
      : "";
  }

  /* Programmen som har platser både första och sista läsåret, med
     förändringen däremellan, störst ökning först. */
  function platsforandringar() {
    var forsta = String(L.data.ar[0]), sista = String(L.data.ar[L.data.ar.length - 1]);
    return programmen().filter(function (p) {
      return p.varden[forsta] && p.varden[sista];
    }).map(function (p) {
      return { namn: p.namn, diff: p.varden[sista].platser - p.varden[forsta].platser };
    }).sort(function (a, b) { return b.diff - a.diff; });
  }

  function platsSlutsats() {
    var andrade = platsforandringar();
    if (!andrade.length) return "";
    var forsta = L.data.ar[0], sista = L.data.ar[L.data.ar.length - 1];
    var upp = andrade[0], ner = andrade[andrade.length - 1];
    var oforandrade = andrade.filter(function (p) { return p.diff === 0; }).length;
    return "<p>Mellan läsåren " + esc(lasaret(forsta)) + " och " +
      esc(lasaret(sista)) + " ökade <strong>" + esc(upp.namn) + "</strong> mest (" +
      K.medTecken(upp.diff) + " platser) och <strong>" +
      esc(ner.namn) + "</strong> minskade mest (" + talSv(ner.diff) +
      " platser).</p>" +
      (oforandrade
        ? "<p>" + talSv(oforandrade) + " av " + talSv(andrade.length) +
          " program har lika många platser vid periodens slut som vid dess början.</p>"
        : "");
  }

  function inriktningsTabell(valt) {
    arsTabell("tabell-utveckling", {
      rubrik: "Platser per inriktning och läsår, " + esc(valt) +
        ". Tomt fält betyder att handlingen inte redovisar inriktningarna " +
        "var för sig det året.",
      kolumner: ["Inriktning"],
      ar: L.data.ar,
      rader: valtsProgram(valt).inriktningar.map(function (i) {
        return { celler: [i.namn], tal: function (a) { return i.varden[a]; } };
      })
    });
  }

  function ritaTabell(valt) {
    if (valt) { inriktningsTabell(valt); return; }
    arsTabell("tabell-utveckling", {
      rubrik: "Antal platser per program och läsår, summerat över " +
        "kommunens båda gymnasieskolor. Tomt fält betyder att programmet " +
        "inte fanns i utbudet det året.",
      kolumner: ["Program", "Skola"],
      ar: L.data.ar,
      rader: programmen().map(function (p) {
        return {
          celler: [p.namn, p.hem],
          tal: function (a) { return p.varden[a] ? p.varden[a].platser : null; }
        };
      })
    });
  }

  S.platsforandringar = platsforandringar;
  S.ritaUtveckling = ritaUtveckling;
  S.toningsrad = toningsrad;
})();
