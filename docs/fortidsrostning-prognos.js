/* Förtidsröstningen — den ställda prognosen. Alla fortidsrostning-filer
   delar läget och hjälparna genom window.FORTIDSSIDA. */
(function () {
  "use strict";

  var K = window.KIS;
  var FARG = K.FARG;
  var el = K.el;
  var talSv = K.talSv;
  var esc = K.esc;
  var F = window.FORTIDSLAGE;
  var datumSv = F.datumSv;
  var teckenPct = F.teckenPct;
  var kvarText = F.kvarText;
  var iOmradet = F.iOmradet;
  var S = window.FORTIDSSIDA;
  var FARG_PROGNOS = S.FARG_PROGNOS;
  var FARG_PROGNOS_BAND = S.FARG_PROGNOS_BAND;
  var STRECK_PROGNOS = S.STRECK_PROGNOS;

  /* ---------- Den ställda prognosen ----------
     Prognosen räknas inte här. Den ställdes en gång, av
     scripts/gor_prognos.py, vid den dag som står i datafilen, och ligger
     frusen i data/fortidsroster/prognos.json – tal för tal, dag för dag.
     Sidan ritar ut den som den är.

     Det är själva poängen: en prognos som räknas om vid varje sidvisning
     följer med datat och kan aldrig ha fel. Den här står kvar och går att
     jämföra med utfallet, både medan perioden pågår och efteråt. Därför
     försvinner den inte heller när valdagen är passerad.

     Modellen och dess svagheter står i filen och på metodsidan; här
     finns bara utritningen. */

  /* Två värdesiffror. Ett framskrivet tal ska inte se uppmätt ut. */
  function grovt(n) {
    if (!isFinite(n) || n <= 0) return 0;
    var storlek = Math.pow(10, Math.floor(Math.log(n) / Math.LN10) - 1);
    return Math.round(n / storlek) * storlek;
  }

  /* Prognosen gäller bara det val och det område den ställdes för. */
  function prognosFor(data, nu) {
    var P = data.prognos;
    if (!P || !P.bana || !P.bana.length) return null;
    if (P.val !== nu.ar || P.kod && P.kod !== data.kod) return null;
    return P;
  }

  function banVarde(P, kvar, falt) {
    for (var i = 0; i < P.bana.length; i++) {
      if (P.bana[i].kvar === kvar) return P.bana[i][falt];
    }
    return null;
  }

  /* Hur det har gått sedan prognosen ställdes: utfallet vid senaste
     avslutade dag mot den kurva som ritades då. */
  function utfallMot(P, L, nu) {
    if (nu.klart && nu.total) {
      return { klart: true, faktiskt: nu.total, vantat: P.modell,
               avvikelse: 100 * (nu.total - P.modell) / P.modell,
               inomOmfang: nu.total >= P.lag && nu.total <= P.hog };
    }
    if (!L.sista || L.sista.kvar >= P.brytpunkt.kvar) return null;
    var vantat = banVarde(P, L.sista.kvar, "modell");
    if (!vantat) return null;
    return { klart: false, kvar: L.sista.kvar, faktiskt: L.sista.ack, vantat: vantat,
             avvikelse: 100 * (L.sista.ack - vantat) / vantat,
             inomOmfang: L.sista.ack >= banVarde(P, L.sista.kvar, "lag") &&
                         L.sista.ack <= banVarde(P, L.sista.kvar, "hog") };
  }

  /* Bandet mellan ytterlägena plus den prickade mittlinjen, båda hämtade
     rakt ur den frusna banan. Bandets kanter ritas utan egen linje:
     omfånget är en yta, inte tre kurvor. `fill: "-1"` fyller mot närmast
     föregående dataset, alltså mot den låga kanten – de två måste därför
     ligga intill varandra. */
  function banSerie(P, kvar, falt, till) {
    return kvar.map(function (k) {
      var v = banVarde(P, k, falt);
      return v === null ? null : till({ ack: v });
    });
  }

  function bandkant(etikett, data) {
    return {
      label: etikett, data: data,
      borderColor: FARG_PROGNOS_BAND, backgroundColor: FARG_PROGNOS_BAND,
      borderWidth: 0, pointRadius: 0, pointHoverRadius: 0,
      spanGaps: false, tension: 0.1, order: 3, $utanLegend: true
    };
  }

  function prognosDatasets(P, kvar, varde, nu) {
    var till = varde(nu);
    var lag = bandkant("Prognos, lägre utfall", banSerie(P, kvar, "lag", till));
    var hog = bandkant("Prognos, högre utfall", banSerie(P, kvar, "hog", till));
    hog.fill = "-1";
    return [lag, hog, {
      label: "Prognos " + nu.ar,
      data: banSerie(P, kvar, "modell", till),
      borderColor: FARG_PROGNOS, backgroundColor: FARG_PROGNOS,
      borderWidth: 2.5, borderDash: STRECK_PROGNOS,
      pointRadius: kvar.map(function (k) { return k === 0 ? 4 : 0; }),
      pointHoverRadius: 6,
      pointBackgroundColor: FARG.surface,
      pointBorderColor: FARG_PROGNOS, pointBorderWidth: 2,
      pointStyle: "circle", spanGaps: false, tension: 0.1, order: 3
    }];
  }

  /* ---------- Rutan med prognosen ----------
     Tre tal – ytterlägena och prognosen – och sedan vad de vilar på och
     hur det har gått sedan den ställdes. Rutan är orange, inte blå som
     "Kort sagt", för att det ska synas på en meters håll att talen är
     räknade och inte mätta. */

  function prognosTal(etikett, tal, klass) {
    return "<div" + (klass ? ' class="' + klass + '"' : "") +
      '><span class="prognos-etikett">' + etikett +
      '</span><span class="prognos-tal">' + talSv(tal) + "</span></div>";
  }

  function prognosGrund(data, P) {
    var ar = P.punkter.map(function (p) { return p.ar; });
    var mot = P.forraValetVid
      ? ", " + teckenPct(100 * (P.ack - P.forraValetVid) / P.forraValetVid) +
        " mot " + esc(P.forraValet) + " vid samma punkt"
      : "";
    return "<p>Vid <strong>" + esc(kvarText(P.brytpunkt.kvar)) + "</strong> hade " +
      talSv(P.ack) + " förtidsröster tagits emot " + esc(iOmradet(data)) + mot +
      ". I " + (ar.length === 1 ? "valet " + esc(ar[0]) : "valen " + esc(ar.join(", "))) +
      " var i snitt " + talSv(P.snittAndel * 100, 0) + "&nbsp;% av slutsumman inne " +
      "så här långt in. Håller det mönstret slutar " + esc(P.val) + " på omkring <strong>" +
      talSv(grovt(P.modell)) + "</strong> förtidsröster.</p>" +
      "<p>Osäkerheten sitter i tolkningen, inte i räkningen: siffrorna kan " +
      "inte skilja fler förtidsröstare från samma väljare tidigare. Ger resten av " +
      "perioden lika många röster som " + esc(P.forraValet) + " gav efter samma punkt " +
      "stannar det vid <strong>" + talSv(grovt(P.somForra)) + "</strong>. Håller " +
      "försprånget hela vägen blir det <strong>" + talSv(grovt(P.hog)) + "</strong>.</p>";
  }

  /* Facit så långt. Prognosen står kvar och kan därför ha fel öppet. */
  function prognosUtfall(U) {
    if (!U) return "";
    var av = Math.abs(U.avvikelse);
    var hall = K.riktning(U.avvikelse, 1, { upp: "över", ner: "under", noll: "från" });
    if (U.klart) {
      return '<p class="prognos-facit"><strong>Facit:</strong> ' + talSv(U.faktiskt) +
        " förtidsröster. Prognosen låg " + talSv(av, 1) + "&nbsp;% " +
        K.riktning(U.avvikelse, 1, { upp: "för lågt", ner: "för högt", noll: "från utfallet" }) +
        (U.inomOmfang ? ", inom omfånget." : ", utanför omfånget.") + "</p>";
    }
    return '<p class="prognos-facit"><strong>Så här har det gått:</strong> vid ' +
      esc(kvarText(U.kvar)) + " hade " + talSv(U.faktiskt) + " röster tagits emot, " +
      talSv(av, 1) + "&nbsp;% " + hall + " prognosens kurva" +
      (U.inomOmfang ? " och inom omfånget." : " och utanför omfånget.") + "</p>";
  }

  function prognosHuvud(P) {
    return "<h3>Var landar det? En prognos</h3>" +
      '<p class="prognos-stalld">Ställd ' + esc(datumSv(P.brytpunkt.datum)) +
      " " + esc(P.val) + ", vid " + esc(kvarText(P.brytpunkt.kvar)) +
      ". Den räknas inte om &ndash; talen nedan är desamma varje gång sidan " +
      "laddas, ända till valdagen och efter den.</p>" +
      '<div class="prognos-spann">' +
      prognosTal("Lägre utfall", grovt(P.lag)) +
      prognosTal("Prognos", grovt(P.modell), "prognos-mitt") +
      prognosTal("Högre utfall", grovt(P.hog)) +
      "</div>";
  }

  function prognosNot(P) {
    return '<p class="prognos-not">Prognos, inte mätning &ndash; och den säger ' +
      "ingenting om vilka partier rösterna går till." +
      (P.prov ? " Samma modell prövad på de val som redan är avgjorda här, vid " +
        "samma punkt, har legat i snitt " + talSv(P.prov.medel, 1) + "&nbsp;% fel och " +
        "som mest " + talSv(P.prov.storsta, 1) + "&nbsp;% (" + P.prov.antal +
        " jämförelser). Inget av de valen bytte mönster på vägen, så det felet är " +
        "ett golv för osäkerheten, inte ett tak." : "") +
      ' <a href="metod.html#sektion-regler">Så räknades den.</a></p>';
  }

  function prognosRuta(data, L, nu, P) {
    var plats = el("prognos");
    if (!plats) return;
    if (!P) { plats.innerHTML = ""; plats.hidden = true; return; }
    plats.innerHTML = '<div class="prognos-ruta" role="note">' + prognosHuvud(P) +
      prognosGrund(data, P) + prognosUtfall(utfallMot(P, L, nu)) +
      prognosNot(P) + "</div>";
    plats.hidden = false;
  }

  S.prognosFor = prognosFor;
  S.prognosDatasets = prognosDatasets;
  S.prognosRuta = prognosRuta;
})();
