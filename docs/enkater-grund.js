/* Elevenkäter i Kungsbackas skolor — sidans läge och uppslagen i datat.
   Alla enkater-filer delar läget och hjälparna genom window.ENKATSIDA. */
(function () {
  "use strict";

  var K = window.KIS;
  var talSv = K.talSv;

  /* Sidans läge, som alla enkater-filer delar: datafilen och uppslagen
     i den (grupperna, skolorna och områdena per id), årsskalan, skolorna
     i jämförelsens kryssrutor ({ id, namn } i rutornas ordning) och
     canvas-id:n som skolsidan ritat, för att kunna ta bort dem. */
  var S = window.ENKATSIDA = {
    lage: {
      data: null,
      grupp: {},
      skola: {},
      omrade: {},
      ar: [],
      jamforRuta: [],
      skolPaneler: []
    }
  };
  var L = S.lage;

  var DATAFIL = "data-enkater.json";

  /* Områdena som får en egen kolumn i översiktstabellen. Bemötande utelämnas:
     det är två områden (elever och lärare) som inte går att slå ihop. */
  var OVERSIKT = ["trygghet", "studiero", "stöd", "stimulans", "inflytande",
    "elevhälsa", "kränkningar", "information_bedömning", "nöjdhet"];

  var BROTT_TEXT = {
    skala: "skalbyte",
    fragor: "nya frågor eller ny beräkning",
    glapp: "mer än två år utan mätning"
  };

  /* ---------- Uppslag i datat ---------- */

  function serierFor(enhet, grupp, kalla) {
    var lista = (L.data.serier[enhet] && L.data.serier[enhet][grupp]) || [];
    return kalla ? lista.filter(function (s) { return s.kalla === kalla; }) : lista;
  }

  function senaste(serie) {
    for (var i = serie.punkter.length - 1; i >= 0; i--) {
      if (serie.punkter[i][1] !== null) return serie.punkter[i];
    }
    return null;
  }

  function punktI(serie, ar) {
    for (var i = 0; i < serie.punkter.length; i++) {
      if (serie.punkter[i][0] === ar) return serie.punkter[i];
    }
    return null;
  }

  function senasteAr(serier) {
    var ar = null;
    serier.forEach(function (s) {
      var p = senaste(s);
      if (p && (ar === null || p[0] > ar)) ar = p[0];
    });
    return ar;
  }

  /* Den serie i ett område som ska stå i en tabellcell: bland de som har ett
     värde det året föredras den som heter som området. */
  function valjSerie(serier, omrade, ar) {
    var namn = L.omrade[omrade] ? L.omrade[omrade].toLowerCase() : "";
    var kand = serier.filter(function (s) {
      if (s.omrade !== omrade) return false;
      var p = punktI(s, ar);
      return p && p[1] !== null;
    });
    if (!kand.length) return null;
    kand.sort(function (a, b) {
      var ma = a.serie.toLowerCase() === namn ? 0 : 1;
      var mb = b.serie.toLowerCase() === namn ? 0 : 1;
      return ma - mb || a.serie.localeCompare(b.serie, "sv");
    });
    return kand[0];
  }

  function vard(v) { return v === null ? ".." : talSv(v, 1); }

  function grupperMedData() {
    return L.data.grupper.filter(function (g) {
      return Object.keys(L.data.serier).some(function (e) {
        return L.data.serier[e][g.id] && L.data.serier[e][g.id].length;
      });
    });
  }

  function gruppNamn(g) {
    return g.namn + (g.svagare ? " – mindre tillförlitligt" : "");
  }

  function svagNot(grupp) {
    return L.grupp[grupp] && L.grupp[grupp].svagare
      ? "<strong>Vårdnadshavarnas svar är mindre tillförlitliga.</strong> Alla " +
        "vårdnadshavare på en skolenhet har samma inloggning, så svarsfrekvensen " +
        "är bara uppskattad och samma person kan ha svarat flera gånger. " +
        "Svarsfrekvensen är dessutom låg. Läs siffrorna med försiktighet."
      : "";
  }

  S.DATAFIL = DATAFIL;
  S.OVERSIKT = OVERSIKT;
  S.BROTT_TEXT = BROTT_TEXT;
  S.serierFor = serierFor;
  S.senaste = senaste;
  S.punktI = punktI;
  S.senasteAr = senasteAr;
  S.valjSerie = valjSerie;
  S.vard = vard;
  S.grupperMedData = grupperMedData;
  S.gruppNamn = gruppNamn;
  S.svagNot = svagNot;
})();
