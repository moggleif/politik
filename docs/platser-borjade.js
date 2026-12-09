/* Platser på gymnasieprogrammen — avsnitt 2, hur många som började. Alla
   platser-filer delar läget och hjälparna genom window.PLATSSIDA. */
(function () {
  "use strict";

  var K = window.KIS;
  var el = K.el;
  var talSv = K.talSv;
  var esc = K.esc;
  var S = window.PLATSSIDA;
  var elevar = S.elevar;
  var lasaret = S.lasaret;
  var lasarsspann = S.lasarsspann;
  var programmen = S.programmen;
  var programSerier = S.programSerier;
  var programDiagram = S.programDiagram;
  var stapelDiagram = S.stapelDiagram;
  var arsTabell = S.arsTabell;
  var toningsrad = S.toningsrad;

  /* ---------- Avsnitt 2: hur många som började ----------

     Samma programlista som platsdiagrammet, av ett skäl: frågan är hur det
     gick för de utbildningar kommunen faktiskt har. Skolverket redovisar
     också ett par program på de kommunala skolorna som aldrig står i
     nämndens utbud – de hör inte hit, och tabellens fot säger att de
     finns. */

  function borjadeSumma(a) {
    var summa = 0, fanns = false;
    programmen().forEach(function (p) {
      var v = p.borjade[a];
      if (v !== undefined) { summa += v; fanns = true; }
    });
    return fanns ? summa : null;
  }

  var elevEtikett = function (it) {
    return it.dataset.label + ": " + talSv(it.parsed.y) +
      (it.parsed.y === 1 ? " elev" : " elever") + " i årskurs 1";
  };

  function borjadeTabell(ar) {
    arsTabell("tabell-borjade", {
      rubrik: "Antal elever i årskurs 1 per program och läsår, kommunens " +
        "båda gymnasieskolor. Tomt fält betyder att programmet inte fanns " +
        "på någon av skolorna det läsåret.",
      kolumner: ["Program"],
      ar: ar,
      rader: programmen().map(function (p) {
        return { celler: [p.namn], tal: function (a) { return p.borjade[a]; } };
      }),
      summa: borjadeSumma
    });
    K.sattDataNot("not-borjade",
      "Summan är programmen i tabellen. Skolverket redovisar en del år " +
      "därutöver enstaka elever på program som inte står i nämndens " +
      "utbudsbeslut – de ingår inte här.");
  }

  /* Elevstatistiken saknas när den inte är hämtad; då hoppas avsnittet
     över i stället för att ritas tomt. */
  function ritaBorjade() {
    var ar = elevar();
    if (!ar) return;
    var rader = programDiagram("diagram-borjade", {
      ar: ar,
      rader: programSerier(ar, function (p, a) {
        var v = p.borjade[a];
        return v === undefined ? null : v;
      }),
      ytitel: "Antal elever i årskurs 1",
      etikett: elevEtikett
    });
    if (!rader.length) return;
    el("sektion-borjade").hidden = false;
    el("kalla-borjade").textContent =
      "Antal elever i årskurs 1 den 15 oktober på Aranäsgymnasiet och Elof " +
      "Lindälvs gymnasium, läsåren " + lasarsspann(ar) +
      ". Källa: Skolverkets utbildningsstatistik." + toningsrad(rader);
    ritaBorjadeSlutsats(ar);
    borjadeTabell(ar);
  }

  /* Programmen som har elever både första och sista läsåret, med
     förändringen däremellan, störst ökning först. */
  function elevforandringar(ar) {
    var forsta = String(ar[0]), sista = String(ar[ar.length - 1]);
    return programmen().filter(function (p) {
      return p.borjade[forsta] !== undefined && p.borjade[sista] !== undefined;
    }).map(function (p) {
      return { namn: p.namn, diff: p.borjade[sista] - p.borjade[forsta] };
    }).sort(function (a, b) { return b.diff - a.diff; });
  }

  function ritaBorjadeSlutsats(ar) {
    var andrade = elevforandringar(ar);
    if (!andrade.length) { el("slutsats-borjade").innerHTML = ""; return; }
    var upp = andrade[0], ner = andrade[andrade.length - 1];
    el("slutsats-borjade").innerHTML =
      "<p>Mellan läsåren " + esc(lasaret(ar[0])) + " och " +
      esc(lasaret(ar[ar.length - 1])) + " växte <strong>" + esc(upp.namn) +
      "</strong> mest (" + K.medTecken(upp.diff) +
      " elever i årskurs 1) och <strong>" + esc(ner.namn) +
      "</strong> krympte mest (" + talSv(ner.diff) + " elever).</p>";
  }

  function ritaBorjadeTotal() {
    var ar = elevar();
    if (!ar) return;
    var varden = ar.map(function (a) { return borjadeSumma(String(a)); });
    if (!varden.some(function (v) { return v !== null; })) return;

    el("sektion-borjade-total").hidden = false;
    stapelDiagram("diagram-borjade-total", {
      ar: ar,
      varden: varden,
      etikettSerie: "Elever i årskurs 1 på kommunens gymnasieprogram",
      ytitel: "Antal elever i årskurs 1",
      etikett: function (it) {
        return talSv(it.parsed.y) + " elever i årskurs 1";
      }
    });
    el("kalla-borjade-total").textContent =
      "Summan av eleverna i årskurs 1 på de program som finns i nämndens " +
      "utbud, båda skolorna, läsåren " + lasarsspann(ar) +
      ". Introduktionsprogrammen och den anpassade gymnasieskolan ingår " +
      "inte. Källa: Skolverkets utbildningsstatistik.";
  }

  S.borjadeSumma = borjadeSumma;
  S.elevforandringar = elevforandringar;
  S.ritaBorjade = ritaBorjade;
  S.ritaBorjadeTotal = ritaBorjadeTotal;
})();
