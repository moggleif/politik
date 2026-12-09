/* Valresultat per valdistrikt — "Kort sagt". Alla valresultat-filer delar
   läget och hjälparna genom window.VALSIDA (#123). */
(function () {
  "use strict";

  var K = window.KIS;
  var talSv = K.talSv;
  var esc = K.esc;
  var V = window.VALUPPSLAG;
  var VALEN = V.VALEN;
  var distriktSerie = V.distriktSerie;
  var rakna_upp = V.raknaUpp;
  var S = window.VALSIDA;
  var L = S.lage;
  var arStr = S.arStr;
  var tecken = S.tecken;
  var procentenheter = S.procentenheter;
  var partiNamn = S.partiNamn;
  var valtParti = S.valtParti;
  var valtMatt = S.valtMatt;
  var valdOvergang = S.valdOvergang;
  var omradet = S.omradet;
  var partietFanns = S.partietFanns;
  var varde = S.varde;
  var andelen = S.andelen;
  var enhet = S.enhet;
  var valKort = S.valKort;
  var garAttJamforaMellanValen = S.garAttJamforaMellanValen;
  var forandring = S.forandring;

  /* ---------- "Kort sagt" ---------- */

  function kortSagt() {
    var parti = valtParti();
    var serie = omradet();
    var a = arStr();
    var senaste = a[a.length - 1], forra = a[a.length - 2];
    var punkter = [];
    var namn = esc(partiNamn(parti));
    var omr = serie.antalDistrikt
      ? (serie.antalDistrikt === 1 ? esc(serie.namn) : "de markerade distrikten")
      : "hela Kungsbacka";

    /* Ett parti som inte stod på valsedeln i det senaste valet har inget
       tal att öppna med, och då ska rutan säga det i stället för att stå
       tom: Kungsbackaborna ställde upp i regionvalet till och med 2022
       men inte 2026. */
    var medParti = a.filter(function (x) { return partietFanns(parti, x); });
    var sistaMedParti = medParti.length ? medParti[medParti.length - 1] : null;

    var nu = varde(serie, parti, senaste), da = varde(serie, parti, forra);
    if (nu === null && !partietFanns(parti, senaste)) {
      var saknas = "<strong>" + namn + "</strong> fanns inte på " +
        esc(L.data.valKort) + "s valsedel " + senaste;
      var sistaTal = sistaMedParti === null
        ? null : varde(serie, parti, sistaMedParti);
      if (sistaTal !== null) {
        saknas += " – senast partiet ställde upp var " + sistaMedParti +
          ", då det fick " + (valtMatt() === "antal"
            ? talSv(sistaTal) + " röster" : talSv(sistaTal, 1) + " %") +
          " i " + omr;
      }
      punkter.push(saknas + ".");
    }
    if (nu !== null) {
      var text = "<strong>" + namn + "</strong> fick " +
        (valtMatt() === "antal" ? talSv(nu) + " röster" : talSv(nu, 1) + " %") +
        " i " + omr + " i " + esc(L.data.valKort) + " " + senaste;
      if (da !== null) {
        text += ", " + (valtMatt() === "antal"
          ? tecken(nu - da) + " röster" : procentenheter(nu - da)) +
          " mot " + forra;
        if (!serie.jamforbart(L.data.overgangar[L.data.overgangar.length - 1])) {
          text += " (men valdistrikten ritades om mellan valen)";
        }
      }
      punkter.push(text + ".");
    }

    /* Samma parti, samma område, de tre valen. Punkterna ställs bredvid
       varandra och får tala för sig själva: sidan räknar skillnaden men
       säger ingenting om varför den finns. */
    var treVal = !garAttJamforaMellanValen(parti) ? [] : VALEN.map(function (v) {
      var kalla = L.filer[v.nyckel];
      if (!kalla) return null;
      var tal = andelen(omradet(kalla), parti, senaste, kalla);
      return tal === null ? null
        : { etikett: valKort(v.nyckel), v: tal,
            arValt: v.nyckel === L.data.valNyckel };
    }).filter(Boolean);
    if (treVal.length > 1) {
      var valt = treVal.filter(function (x) { return x.arValt; })[0] || treVal[0];
      var andra = treVal.filter(function (x) { return x !== valt; });
      punkter.push("I " + esc(valt.etikett) + " " + senaste + " fick " +
        "<strong>" + namn + "</strong> " + talSv(valt.v, 1) + " % i " + omr +
        ", mot " + rakna_upp(andra.map(function (x) {
          return talSv(x.v, 1) + " % i " + esc(x.etikett);
        })) + ".");
    }

    /* Starkaste och svagaste distriktet i det senaste val partiet ställde
       upp i – som regel det senaste valet. */
    var jamforAr = sistaMedParti === null ? senaste : sistaMedParti;
    var med = L.data.distrikt.map(function (d) {
      return { namn: d.namn, v: varde(distriktSerie(d, true), parti, jamforAr) };
    }).filter(function (p) { return p.v !== null; });
    if (med.length > 1) {
      med.sort(function (x, y) { return y.v - x.v; });
      punkter.push("Starkast " + jamforAr + ": <strong>" + esc(med[0].namn) +
        "</strong> med " + talSv(med[0].v, valtMatt() === "antal" ? 0 : 1) +
        " " + enhet() + ". Svagast: <strong>" +
        esc(med[med.length - 1].namn) + "</strong> med " +
        talSv(med[med.length - 1].v, valtMatt() === "antal" ? 0 : 1) +
        " " + enhet() + ".");
    }

    /* Största rörelsen i den valda övergången. */
    var overgang = valdOvergang();
    var rorelser = L.data.distrikt.map(function (d) {
      return { namn: d.namn, v: forandring(d, overgang, parti) };
    }).filter(function (p) { return p.v !== null; });
    if (rorelser.length > 1) {
      rorelser.sort(function (x, y) { return y.v - x.v; });
      var upp = rorelser[0], ner = rorelser[rorelser.length - 1];
      /* Övergången kommer ur reglaget, som i sin tur kan sättas ur
         adressraden. Reglaget släpper bara igenom värden som redan finns
         som alternativ, men "Kort sagt" skrivs som HTML och ska inte vila
         på det antagandet – escapa. */
      punkter.push("Mellan " + esc(overgang.replace("-", " och ")) +
        " gick partiet mest fram i <strong>" + esc(upp.namn) + "</strong> (" +
        (valtMatt() === "antal" ? tecken(upp.v) + " röster" : procentenheter(upp.v)) +
        ") och mest bakåt i <strong>" + esc(ner.namn) + "</strong> (" +
        (valtMatt() === "antal" ? tecken(ner.v) + " röster" : procentenheter(ner.v)) +
        "). " + rorelser.length + " av " + L.data.distrikt.length +
        " distrikt gick att jämföra.");
    }

    K.visaKortSagt(punkter);
  }

  S.kortSagt = kortSagt;
})();
