/* Grundskolorna i årskurs 9 — sidans läge, måtten och uppslagen. Alla
   grundskolor-filer delar läget och hjälparna genom window.SKOLSIDA. */
(function () {
  "use strict";

  var K = window.KIS;
  var el = K.el;
  var talSv = K.talSv;

  /* Sidans läge, som alla grundskolor-filer delar: datafilen, skolorna
     per id, varje skolas plats i den alfabetiska listan (ger fast färg
     och form) och linjerna som besökaren klickat bort (id -> true). */
  var S = window.SKOLSIDA = {
    lage: {
      data: null,
      skola: {},
      stilnr: {},
      dolda: {}
    }
  };
  var L = S.lage;

  var DATAFIL = "data-grundskolor.json";

  var NBSP = " ";
  var CIRKA = "≈";

  var MATT = [
    { id: "behorighet-yrkesprogram", falt: "behorigYrkes", andel: true,
      namn: "Behöriga till yrkesprogram",
      lang: "Andel (%) behöriga till yrkesprogram" },
    { id: "behorighet-estetiskt", falt: "behorigEstetiskt", andel: true,
      namn: "Behöriga till estetiskt program",
      lang: "Andel (%) behöriga till estetiskt program" },
    { id: "behorighet-ekonomi-humanistiska-samhall", falt: "behorigEkoHumSam", andel: true,
      namn: "Behöriga till ekonomi-, humanistiska och samhällsvetenskapsprogrammen",
      lang: "Andel (%) behöriga till ekonomi-, humanistiska och samhällsvetenskapsprogrammen" },
    { id: "behorighet-naturvetenskap-teknik", falt: "behorigNaturTeknik", andel: true,
      namn: "Behöriga till naturvetenskaps- och teknikprogrammen",
      lang: "Andel (%) behöriga till naturvetenskaps- och teknikprogrammen" },
    { id: "meritvarde", falt: "meritvarde", andel: false,
      namn: "Genomsnittligt meritvärde",
      lang: "Genomsnittligt meritvärde (högst 340)" }
  ];

  var VISA = [
    { id: "nuvarande", namn: "Skolor som finns i dag, med föregångare" },
    { id: "alla", namn: "Alla skolor, även de som inte längre har årskurs 9" },
    { id: "kommunala", namn: "Kommunala skolor" },
    { id: "fristaende", namn: "Fristående skolor" }
  ];

  function sistaAr() { return L.data.ar[L.data.ar.length - 1]; }
  function lasar(a) { return L.data.lasar[String(a)] || String(a); }

  /* Måttet för en skola och ett år: { v, mark } eller null när skolan
     inte har någon rad det året (något annat än ett dolt värde). */
  function punkt(skola, ar, falt) {
    var post = skola.varden[String(ar)];
    return post ? post[falt] : null;
  }

  function vardet(skola, ar, falt) {
    var p = punkt(skola, ar, falt);
    return p ? p.v : null;
  }

  /* Ett mått som text. Tomt är inte noll: dolt skrivs "..", ett år utan
     rad skrivs som tankstreck. ≈100 skrivs som Skolverket menar det, inte
     som det 99 diagrammet ritar. */
  function text(p, matt) {
    if (p === null) return "–";
    if (p.mark === "dolt") return "..";
    if (p.mark === "ca100") return CIRKA + "100" + NBSP + "%";
    var t = talSv(p.v, 1) + (matt.andel ? NBSP + "%" : "");
    return p.mark === "ungefar" ? CIRKA + t : t;
  }

  function huvudmannaNamn(s) {
    return s.huvudman === "Enskild" ? "Fristående" : "Kommunal";
  }

  function valdMatt() {
    var id = el("matt-valjare").value;
    for (var i = 0; i < MATT.length; i++) if (MATT[i].id === id) return MATT[i];
    return MATT[0];
  }

  /* Vilka skolor som visas. "Nuvarande" tar med föregångarna till de
     skolor som finns i dag, så att en streckad koppling aldrig pekar på
     en linje som inte ritas. */
  function synliga() {
    var val = el("visa-valjare").value;
    var ut = L.data.skolor.filter(function (s) {
      if (val === "kommunala") return s.huvudman === "Kommunal";
      if (val === "fristaende") return s.huvudman === "Enskild";
      return true;
    });
    if (val === "nuvarande") {
      var med = {};
      var lagg = function (s) {
        if (med[s.id]) return;
        med[s.id] = true;
        s.foregangare.forEach(function (f) { lagg(L.skola[f.id]); });
      };
      L.data.skolor.forEach(function (s) { if (s.aktuell) lagg(s); });
      ut = L.data.skolor.filter(function (s) { return med[s.id]; });
    }
    return ut;
  }

  /* Senaste värdet en skola har, för att ordna teckenförklaringen i
     samma ordning som linjerna slutar i diagrammets högerkant. */
  function senasteVarde(s, falt) {
    for (var i = L.data.ar.length - 1; i >= 0; i--) {
      var v = vardet(s, L.data.ar[i], falt);
      if (v !== null) return v;
    }
    return -1;
  }

  S.DATAFIL = DATAFIL;
  S.MATT = MATT;
  S.VISA = VISA;
  S.sistaAr = sistaAr;
  S.lasar = lasar;
  S.punkt = punkt;
  S.vardet = vardet;
  S.text = text;
  S.huvudmannaNamn = huvudmannaNamn;
  S.valdMatt = valdMatt;
  S.synliga = synliga;
  S.senasteVarde = senasteVarde;
})();
