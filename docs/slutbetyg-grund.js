/* Slutbetyg från Kungsbackas gymnasieskolor — måtten, talformaten och
   sidans läge och hjälpare. Alla slutbetyg-filer delar läget och
   hjälparna genom window.SLUTBETYGSIDA. */
(function () {
  "use strict";

  var K = window.KIS;
  var TYPNAMN = K.TYPNAMN;
  var el = K.el;
  var talSv = K.talSv;

  /* Sidans läge, som alla slutbetyg-filer delar: datafilen när den är
     inläst, och skolornas fulla namn -> kortform. */
  var S = window.SLUTBETYGSIDA = {
    lage: {
      data: null,
      kort: {}
    }
  };
  var L = S.lage;

  /* Färger, kategorisk palett (validerad för färgblindhet), talformat
     och diagraminställningar delas med de andra sidorna via gemensam-*.js.
     Serierna skiljs inte bara med färg utan också med punktform, och
     efter åtta serier med streckning. */

  /* De fyra talen rapporten redovisar. Betygspoängen är sidans huvudmått
     och styr rangordning och förändring; utvecklingen över tid går att
     följa för vilket som helst av dem. */
  var MATT = [
    {
      id: "betygspoang",
      namn: "Genomsnittlig betygspoäng",
      axel: "Betygspoäng (0–20)",
      forklaring: "Genomsnittet av avgångselevernas slutbetyg. Skalan går " +
        "till 20: E ger 10 poäng, C ger 15 och A ger 20.",
      max: 20, dec: 1, suffix: ""
    },
    {
      id: "betygspoangExamen",
      namn: "Betygspoäng, elever med examen",
      axel: "Betygspoäng (0–20)",
      forklaring: "Samma mått, men bara för de elever som fick en " +
        "gymnasieexamen.",
      max: 20, dec: 1, suffix: ""
    },
    {
      id: "andelExamen",
      namn: "Andel med gymnasieexamen",
      axel: "Andel av avgångseleverna (%)",
      forklaring: "Hur stor andel av avgångseleverna som klarade " +
        "examenskraven. Övriga fick studiebevis.",
      max: 100, dec: 1, suffix: " %"
    },
    {
      id: "andelGrundlBehorighet",
      namn: "Andel med grundläggande högskolebehörighet",
      axel: "Andel av avgångseleverna (%)",
      forklaring: "Hur stor andel som kom ut med rätt att söka till " +
        "högskolan.",
      max: 100, dec: 1, suffix: " %"
    }
  ];
  var HUVUDMATT = MATT[0];

  function mattMed(id) {
    for (var i = 0; i < MATT.length; i++) {
      if (MATT[i].id === id) return MATT[i];
    }
    return HUVUDMATT;
  }

  function visaTal(v, matt) {
    return v === null || v === undefined
      ? "–" : talSv(v, matt.dec) + matt.suffix;
  }

  /* Saknade värden i tabellerna, med orsaken utskriven: ".." är
     Skolverkets dubbelprickning (sekretess), "–" betyder att utbildningen
     inte redovisas alls det året. */
  var SEKRETESS_CELL = '<abbr class="sekretess" title="Färre än tio ' +
    'avgångselever – Skolverket redovisar inte värdet">..</abbr>';
  var FANNS_EJ_CELL = '<span class="fanns-ej" title="Utbildningen ' +
    'redovisas inte det året – den fanns inte, eller hade inga ' +
    'avgångselever">–</span>';

  function visaTalMedOrsak(u, ar, matt) {
    var v = u.varden[String(ar)];
    if (!v) return FANNS_EJ_CELL;
    var tal = v[matt.id];
    if (tal === null || tal === undefined) return SEKRETESS_CELL;
    return talSv(tal, matt.dec) + matt.suffix;
  }

  var TECKENFORKLARING =
    "<strong>..</strong> = färre än tio avgångselever; Skolverket " +
    "dubbelprickar uppgiften så att enskilda elever inte ska gå att räkna " +
    "ut (sekretess). <strong>–</strong> = utbildningen redovisas inte det " +
    "året: den fanns inte, eller hade inga avgångselever. En redovisad " +
    "nolla skrivs ut som 0.";

  /* ---------- Gemensamt tillstånd ---------- */

  /* Årsskalan och de år som saknar rapport delas med meritvärdessidan via
     gemensam-*.js; wrapparna skickar in sidans egen årslista. */
  function arsskala() { return K.arsskala(L.data.ar); }

  function saknadeArText() { return K.saknadeArText(L.data.ar); }

  /* Programmen som filtret släpper fram. Tomt filter = alla. */
  function valdGrupp() { return el("grupp-valjare").value; }

  function synligaProgram() {
    var grupp = valdGrupp();
    return L.data.utbildningar.filter(function (u) {
      return !grupp || u.typ === grupp;
    });
  }

  function gruppText() {
    var grupp = valdGrupp();
    return grupp ? TYPNAMN[grupp].toLowerCase() : "nationella program";
  }

  function varde(u, ar, matt) {
    var v = u.varden[String(ar)];
    return v && v[matt.id] !== null && v[matt.id] !== undefined ? v[matt.id] : null;
  }

  function antalElever(u, ar) {
    var v = u.varden[String(ar)];
    return v && v.antal !== null ? v.antal : null;
  }

  function skolaAr(u, ar) {
    var v = u.varden[String(ar)];
    return v ? v.skola : null;
  }

  function kort(skola) { return L.kort[skola] || skola; }

  /* Var programmet legat. Ett delat program hör till en skola; ett som
     flyttat får sin väg utskriven, eftersom linjen då spänner över flera. */
  function skolText(u) {
    if (!u.skolhistorik.length) return kort(u.skola);
    return u.skolhistorik.map(function (h) {
      return kort(h.skola) + " " +
        (h.forstaAr === h.sistaAr ? h.forstaAr : h.forstaAr + "–" + h.sistaAr);
    }).join(" → ");
  }

  function harFlyttat(u) { return u.skolhistorik.length > 1; }

  /* De år något av de synliga programmen redovisar betygspoäng. */
  function arMedProgram() {
    var ar = {};
    synligaProgram().forEach(function (u) {
      Object.keys(u.varden).forEach(function (a) {
        if (u.varden[a].betygspoang !== null) ar[a] = true;
      });
    });
    return Object.keys(ar).map(Number).sort(function (a, b) { return b - a; });
  }

  S.MATT = MATT;
  S.HUVUDMATT = HUVUDMATT;
  S.mattMed = mattMed;
  S.visaTal = visaTal;
  S.visaTalMedOrsak = visaTalMedOrsak;
  S.TECKENFORKLARING = TECKENFORKLARING;
  S.arsskala = arsskala;
  S.saknadeArText = saknadeArText;
  S.valdGrupp = valdGrupp;
  S.synligaProgram = synligaProgram;
  S.gruppText = gruppText;
  S.varde = varde;
  S.antalElever = antalElever;
  S.skolaAr = skolaAr;
  S.kort = kort;
  S.skolText = skolText;
  S.harFlyttat = harFlyttat;
  S.arMedProgram = arMedProgram;
})();
