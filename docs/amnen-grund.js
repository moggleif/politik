/* Slutbetyg per ämne i årskurs 9 — sidans läge, uppslagen och diagrammens
   inställningar. Alla amnen-filer delar läget och hjälparna genom
   window.AMNESSIDA. */
(function () {
  "use strict";

  var K = window.KIS;
  var talSv = K.talSv;

  /* Sidans läge, som alla amnen-filer delar: datafilen och de två
     diagram som ritas om när besökaren byter ämne eller visar alla. */
  var S = window.AMNESSIDA = {
    lage: {
      data: null,
      amneChart: null,
      allaChart: null
    }
  };
  var L = S.lage;

  /* Läsåret 2022/23 är det första med Lgr22: nya kursplaner, betygs-
     kriterier i stället för kunskapskrav och nya regler för hur betygen
     D–A sätts. Markeras, men serien delas inte – till skillnad från
     meritvärdets 16 respektive 17 ämnen, som är ett byte i sidans eget
     mått. Här är det det som mäts som ändrats, och datat kan inte skilja
     reformens verkan från elevernas resultat. */
  var LGR22 = [{ vid: 2023, text: "Lgr22" }];

  var DATAFIL = "data-amnesbetyg.json";

  function sistaAr() { return L.data.ar[L.data.ar.length - 1]; }
  function lasar(a) { return L.data.lasar[String(a)] || String(a); }

  function cell(amne, ar, falt) {
    var r = amne.varden[String(ar)];
    return r ? r[falt] : null;
  }

  /* Ämnen som har minst ett år med värde — de helt dubbelprickade
     (teckenspråk m.fl.) hör hemma i noten, inte i diagrammen. */
  function redovisade() {
    return L.data.amnen.filter(function (a) { return a.redovisas; });
  }

  /* Ämnessidan ritar samma mått både stående och liggande. Axlarna byter
     då plats, men de är i övrigt desamma – därför byggs de en gång och
     placeras efter riktningen. Ämnesnamnen får aldrig gallras bort, så
     kategoriaxeln säger autoSkip: false. */
  function basOptions(ytitel, tooltipEtikett, vagrat) {
    var matt = K.mattAxel({ titel: ytitel });
    var kat = K.kategoriAxel({ ticks: { autoSkip: false } });
    var opt = K.diagramStomme({
      pekar: vagrat ? "nearest" : "index",
      legend: { display: false },
      tooltip: { label: tooltipEtikett }
    });
    opt.indexAxis = vagrat ? "y" : "x";
    opt.scales = vagrat ? { x: matt, y: kat } : { x: kat, y: matt };
    return opt;
  }

  function hittaAmne(namn) {
    for (var i = 0; i < L.data.amnen.length; i++) {
      if (L.data.amnen[i].namn === namn) return L.data.amnen[i];
    }
    return null;
  }

  /* Ämnena med ett värde i fältet året, som { namn, v }, högst först.
     Ett ämne som inte redovisas (färre än tio elever) står inte med. */
  function rangordnadeAmnen(ar, falt) {
    return redovisade()
      .filter(function (a) { return cell(a, ar, falt) !== null; })
      .map(function (a) { return { namn: a.namn, v: cell(a, ar, falt) }; })
      .sort(function (x, y) { return y.v - x.v; });
  }

  /* Ett tal i tabellen; ett prickat värde skrivs "..". */
  function prickat(v, dec) { return v === null ? ".." : talSv(v, dec); }

  function andelText(v) { return v === null ? ".." : talSv(v, 1) + "&nbsp;%"; }

  S.LGR22 = LGR22;
  S.DATAFIL = DATAFIL;
  S.sistaAr = sistaAr;
  S.lasar = lasar;
  S.cell = cell;
  S.redovisade = redovisade;
  S.basOptions = basOptions;
  S.hittaAmne = hittaAmne;
  S.rangordnadeAmnen = rangordnadeAmnen;
  S.prickat = prickat;
  S.andelText = andelText;
})();
