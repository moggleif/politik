/* Valresultat per valdistrikt i Kungsbacka — de tre valen 2010–2026.
   Läser docs/data-kommunval.json, docs/data-regionval.json eller
   docs/data-riksdagsval.json, byggda av scripts/build_valresultat.py ur
   Valmyndighetens öppna data.

   Samma valdistrikt röstar i tre val samma dag, och väljaren högst upp
   byter vilket av dem sidan visar. De tre datafilerna är byggda likadant
   och har samma valdistrikt med samma slugar, så en markerad grupp
   distrikt följer med över bytet – det är hela poängen med att lägga de
   tre valen på en sida i stället för tre. Partierna kan däremot skilja
   sig: ett lokalt parti finns i kommunvalet men inte på
   riksdagsvalsedeln, och det valda partiet faller då tillbaka på
   förvalet. Varje fil bär sitt eget namn på valet, och all text som
   nämner valet läses därifrån.

   Alla tre filerna läses in vid start, inte en i taget. Det gör bytet i
   väljaren till en omritning i stället för en hämtning, och det ger
   diagrammet som ställer de tre valen mot varandra alla tre att rita.
   Det diagrammet visar alltid andel: valen har inte samma väljarkår, och
   antalet röster i tre val säger lika mycket om hur många som fick rösta
   i vilket val.

   Datafilen innehåller antal röster, aldrig andelar. Andelarna räknas
   i webbläsaren, eftersom användaren kryssar i en fritt vald grupp
   distrikt och rösterna då måste summeras först; hur står i
   valresultat-uppslag.js.

   Valdistrikten ritas om mellan valen. Valmyndighetens egen bedömning av
   vilka distrikt som går att jämföra följer med i datafilen, och en
   övergång som de underkänner ritas med streckad linje i stället för att
   döljas: talen är riktiga, men rörelsen mellan dem behöver inte vara en
   opinionsrörelse.

   Sidan visar valresultat. Den drar inga slutsatser och säger ingenting
   om nästa val.

   Skriptet är delat i en fil per avsnitt (#123), från
   valresultat-grund.js till valresultat-valbyte.js, som läses in i
   ordning före den här. Här står bara starten. */
(function () {
  "use strict";

  var K = window.KIS;
  var el = K.el;
  var V = window.VALUPPSLAG;
  var VALEN = V.VALEN;
  var valetFor = V.valetFor;
  var S = window.VALSIDA;
  var L = S.lage;
  var laesUrlDistrikt = S.laesUrlDistrikt;
  var urlDistriktVarde = S.urlDistriktVarde;
  var laesUrlPartier = S.laesUrlPartier;
  var ritaAllt = S.ritaAllt;
  var visaValet = S.visaValet;
  var byteAvVal = S.byteAvVal;

  /* ---------- Start ---------- */

  /* Sidans egen datafil är den som K.starta hämtat; de andra två kom
     med som sidofiler. En som inte gick igenom blir null, och då ritas
     den inte i diagrammet över de tre valen – resten av sidan är sig
     lik. */
  function sparaFilerna(hamtat, extra) {
    L.filer[hamtat.valNyckel] = hamtat;
    VALEN.forEach(function (v) {
      if (v.nyckel !== hamtat.valNyckel) L.filer[v.nyckel] = extra[v.nyckel];
    });
  }

  /* En enda lyssnare för bakåt/framåt: byter adressraden val måste
     datafilen hämtas om innan något ritas, och då ska markeringarna
     inte hinna ritas med det gamla valets siffror först. */
  function kopplaValet() {
    K.fyllValjare(el("valj-val"),
      VALEN.map(function (v) { return v.nyckel; }),
      function (n) { return valetFor(n).etikett; });
    el("valj-val").addEventListener("change", function () {
      byteAvVal(el("valj-val").value, true);
    });
    K.urlLyssna(function (p) {
      var nyckel = valetFor(p.get("val")).nyckel;
      if (nyckel !== L.data.valNyckel) {
        el("valj-val").value = nyckel;
        byteAvVal(nyckel, false);
        return;
      }
      laesUrlDistrikt();
      laesUrlPartier();
      ritaAllt();
    });
  }

  function kopplaDistriktknapparna() {
    el("distriktval-fall").addEventListener("toggle", function () {
      this.dataset.rord = "1";
    });
    el("valj-alla").addEventListener("click", function () {
      L.data.distrikt.forEach(function (d) { L.valda[d.slug] = true; });
      K.urlSatt({ distrikt: urlDistriktVarde() });
      ritaAllt();
    });
    el("valj-inga").addEventListener("click", function () {
      L.valda = {};
      K.urlSatt({ distrikt: null });
      ritaAllt();
    });
  }

  var SEKTIONER = ["valjarrad", "sektion-distrikt", "sektion-andel", "sektion-tre-val",
    "sektion-forandring", "sektion-partier", "sektion-enskilt", "sektion-tabell",
    "sektion-kallor", "sektion-om"];

  function init(hamtat, _jamfor, extra) {
    sparaFilerna(hamtat, extra);
    kopplaValet();
    kopplaDistriktknapparna();
    SEKTIONER.forEach(function (id) { el(id).hidden = false; });
    visaValet(hamtat, null);

    /* Reglagen kopplas till adressraden när de väl har sina alternativ:
       kopplingen läser adressraden en gång vid start, och ett tomt
       reglage hade inte haft något att matcha mot. */
    K.kopplaValjare(el("valj-parti"), "parti", ritaAllt);
    K.kopplaValjare(el("valj-matt"), "matt", ritaAllt);
    K.kopplaValjare(el("valj-jamfor"), "jamfor", ritaAllt);
    ritaAllt();
  }

  /* Vilket val sidan börjar i står i adressraden, så att en delad länk
     ger samma vy. */
  K.starta(valetFor(K.urlLas("val")).fil, {
    init: init,
    /* De två valen sidan inte börjar i hämtas parallellt, så att
       diagrammet över de tre valen har alla tre från första ritningen
       och bytet i väljaren sker utan hämtning. */
    extrafiler: (function () {
      var start = valetFor(K.urlLas("val")).nyckel, ut = {};
      VALEN.forEach(function (v) {
        if (v.nyckel !== start) ut[v.nyckel] = v.fil;
      });
      return ut;
    })(),
    tomt: function (d) { return !d || !d.distrikt || !d.distrikt.length; },
    tomtText: "Valresultatet per valdistrikt är inte inläst ännu."
  });
})();
