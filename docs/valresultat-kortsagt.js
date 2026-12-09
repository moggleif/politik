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

  /* Det alla punkter utgår från: partiet, området och de två senaste
     valåren. Ett parti som inte stod på valsedeln i det senaste valet
     har inget tal att öppna med, och då ska rutan säga det i stället för
     att stå tom: Kungsbackaborna ställde upp i regionvalet till och med
     2022 men inte 2026. */
  function kortLage() {
    var parti = valtParti();
    var serie = omradet();
    var a = arStr();
    var medParti = a.filter(function (x) { return partietFanns(parti, x); });
    return {
      parti: parti,
      serie: serie,
      senaste: a[a.length - 1],
      forra: a[a.length - 2],
      sistaMedParti: medParti.length ? medParti[medParti.length - 1] : null,
      namn: esc(partiNamn(parti)),
      omr: serie.antalDistrikt
        ? (serie.antalDistrikt === 1 ? esc(serie.namn) : "de markerade distrikten")
        : "hela Kungsbacka",
      antal: valtMatt() === "antal"
    };
  }

  function talet(l, v) { return l.antal ? talSv(v) + " röster" : talSv(v, 1) + " %"; }

  function andringen(l, v) { return l.antal ? tecken(v) + " röster" : procentenheter(v); }

  function punktSaknas(l) {
    if (varde(l.serie, l.parti, l.senaste) !== null || partietFanns(l.parti, l.senaste)) return null;
    var text = "<strong>" + l.namn + "</strong> fanns inte på " +
      esc(L.data.valKort) + "s valsedel " + l.senaste;
    var sistaTal = l.sistaMedParti === null
      ? null : varde(l.serie, l.parti, l.sistaMedParti);
    if (sistaTal !== null) {
      text += " – senast partiet ställde upp var " + l.sistaMedParti +
        ", då det fick " + talet(l, sistaTal) + " i " + l.omr;
    }
    return text + ".";
  }

  function punktSenaste(l) {
    var nu = varde(l.serie, l.parti, l.senaste), da = varde(l.serie, l.parti, l.forra);
    if (nu === null) return null;
    var text = "<strong>" + l.namn + "</strong> fick " + talet(l, nu) +
      " i " + l.omr + " i " + esc(L.data.valKort) + " " + l.senaste;
    if (da === null) return text + ".";
    text += ", " + andringen(l, nu - da) + " mot " + l.forra;
    if (!l.serie.jamforbart(L.data.overgangar[L.data.overgangar.length - 1])) {
      text += " (men valdistrikten ritades om mellan valen)";
    }
    return text + ".";
  }

  /* Samma parti, samma område, de tre valen. Punkterna ställs bredvid
     varandra och får tala för sig själva: sidan räknar skillnaden men
     säger ingenting om varför den finns. */
  function treValen(l) {
    if (!garAttJamforaMellanValen(l.parti)) return [];
    return VALEN.map(function (v) {
      var kalla = L.filer[v.nyckel];
      if (!kalla) return null;
      var tal = andelen(omradet(kalla), l.parti, l.senaste, kalla);
      return tal === null ? null
        : { etikett: valKort(v.nyckel), v: tal, arValt: v.nyckel === L.data.valNyckel };
    }).filter(Boolean);
  }

  function punktTreVal(l) {
    var treVal = treValen(l);
    if (treVal.length < 2) return null;
    var valt = treVal.filter(function (x) { return x.arValt; })[0] || treVal[0];
    var andra = treVal.filter(function (x) { return x !== valt; });
    return "I " + esc(valt.etikett) + " " + l.senaste + " fick " +
      "<strong>" + l.namn + "</strong> " + talSv(valt.v, 1) + " % i " + l.omr +
      ", mot " + rakna_upp(andra.map(function (x) {
        return talSv(x.v, 1) + " % i " + esc(x.etikett);
      })) + ".";
  }

  /* Distrikten med sitt tal, störst först, utan dem som saknar tal. */
  function rangordnade(talFor) {
    return L.data.distrikt.map(function (d) {
      return { namn: d.namn, v: talFor(d) };
    }).filter(function (p) { return p.v !== null; })
      .sort(function (x, y) { return y.v - x.v; });
  }

  /* Starkaste och svagaste distriktet i det senaste val partiet ställde
     upp i – som regel det senaste valet. */
  function punktStarkast(l) {
    var jamforAr = l.sistaMedParti === null ? l.senaste : l.sistaMedParti;
    var med = rangordnade(function (d) {
      return varde(distriktSerie(d, true), l.parti, jamforAr);
    });
    if (med.length < 2) return null;
    var decimaler = l.antal ? 0 : 1;
    return "Starkast " + jamforAr + ": <strong>" + esc(med[0].namn) +
      "</strong> med " + talSv(med[0].v, decimaler) + " " + enhet() +
      ". Svagast: <strong>" + esc(med[med.length - 1].namn) + "</strong> med " +
      talSv(med[med.length - 1].v, decimaler) + " " + enhet() + ".";
  }

  /* Största rörelsen i den valda övergången. Övergången kommer ur
     reglaget, som i sin tur kan sättas ur adressraden. Reglaget släpper
     bara igenom värden som redan finns som alternativ, men "Kort sagt"
     skrivs som HTML och ska inte vila på det antagandet – escapa. */
  function punktRorelse(l) {
    var overgang = valdOvergang();
    var rorelser = rangordnade(function (d) { return forandring(d, overgang, l.parti); });
    if (rorelser.length < 2) return null;
    var upp = rorelser[0], ner = rorelser[rorelser.length - 1];
    return "Mellan " + esc(overgang.replace("-", " och ")) +
      " gick partiet mest fram i <strong>" + esc(upp.namn) + "</strong> (" +
      andringen(l, upp.v) + ") och mest bakåt i <strong>" + esc(ner.namn) +
      "</strong> (" + andringen(l, ner.v) + "). " + rorelser.length + " av " +
      L.data.distrikt.length + " distrikt gick att jämföra.";
  }

  var PUNKTER = [punktSaknas, punktSenaste, punktTreVal, punktStarkast, punktRorelse];

  function kortSagt() {
    var l = kortLage();
    K.visaKortSagt(PUNKTER.map(function (punkt) { return punkt(l); })
      .filter(function (p) { return p !== null; }));
  }

  S.kortSagt = kortSagt;
})();
