/* Valresultat per valdistrikt — konstanterna, sidans läge
   (window.VALSIDA.lage) och de små hjälparna. Läses in först av sidans
   egna filer, efter valresultat-uppslag.js (#65) och valresultat-
   adress.js. Alla valresultat-filer delar läget och hjälparna genom
   window.VALSIDA (#123). */
(function () {
  "use strict";

  var K = window.KIS;
  var FARG = K.FARG;
  var el = K.el;
  var V = window.VALUPPSLAG;

  /* Sidans läge, som alla valresultat-filer läser och skriver.

     filer: alla tre valens datafiler, inlästa: { kommun: …, region: …, riksdag: … }.
     De hämtas på en gång vid start – tillsammans är de knappt femtio
     kilobyte packade – och det ger två saker: bytet i väljaren sker utan
     hämtning, och diagrammet som ställer de tre valen mot varandra har
     alltid alla tre att rita. */
  var S = window.VALSIDA = {
    lage: {
      filer: {},
      data: null,
      valda: {},        /* slug -> true, de markerade distrikten */
      valdaPartier: {}  /* partikod -> true, i partidiagrammet */
    }
  };
  var L = S.lage;

  /* Så många distriktslinjer går att läsa i samma bild. Över det ritas
     bara gruppen och kommunen — 46 linjer är ingen bild, det är ett
     garnnystan. Gränsen går vid tolv och inte vid palettens åtta färger:
     den som följer en hel ort kryssar i tio eller elva distrikt, och ska
     då se tio eller elva linjer. Se distriktStil för hur det nionde till
     tolfte distriktet skiljs från de åtta första. */
  var MAX_LINJER = 12;

  /* Nio partier har någon gång nått över tre procent i Kungsbacka, och
     alla nio ska kunna ritas samtidigt: att som förval utelämna det
     nionde vore ett godtyckligt val om vilket parti som är värt att se.
     Paletten har åtta färger, så den nionde serien får svart – samma
     lösning som den kontrast- och färgblindhetsvaliderade paletten
     själv använder för sin nionde kategori.

     Streckning används inte för att skilja serierna åt här. En streckad
     linje har på den här sidan en enda innebörd, "går inte att jämföra",
     och får inte också betyda "nionde serien". */
  var MAX_PARTIER = 9;

  /* Tre nivåer, tre uttryck: grå tunn linje är hela kommunen som
     referens, svart tjock linje är den markerade gruppen, och de enskilda
     distrikten får den kategoriska paletten. Gruppen kan inte ta sajtens
     blå – det är också palettens första färg, och gruppen hade då fått
     samma färg som det första markerade distriktet. */
  var FARG_KOMMUN = FARG.referens;
  var FARG_GRUPP = FARG.ink;
  var STRECK_BROTT = [6, 4];

  /* Ett diagram som visar flera serier av samma slag lyfter fram den som
     är vald och lägger de andra tunt bakom: det valda partiet bland de
     små distriktsdiagrammen, och det valda valet bland de tre valen.
     Samma grepp, samma tjocklekar. */
  var TJOCK_HUVUD = 4;
  var TJOCK_VALT = 3.5;
  var TUNN_OVRIG = 1.5;

  /* ---------- Små hjälpare ---------- */

  function ar() { return L.data.ar; }
  function arStr() { return L.data.ar.map(String); }

  var tecken = K.medTecken;

  function procentenheter(n) { return tecken(n, 1) + " pe"; }

  /* Omarkerade staplar tonas ned men ska fortfarande gå att se och läsa
     av; gemensam-diagram.js egen blek() är gjord för bakgrundslinjer och för
     svag här. */
  function tonad(farg) {
    if (typeof farg !== "string" || farg.charAt(0) !== "#") return farg;
    return "rgba(" + parseInt(farg.slice(1, 3), 16) + "," +
      parseInt(farg.slice(3, 5), 16) + "," +
      parseInt(farg.slice(5, 7), 16) + ",0.3)";
  }

  function distriktFor(slug) { return V.distriktFor(L.data, slug); }

  function valdaSlugar() {
    return L.data.distrikt.filter(function (d) { return L.valda[d.slug]; })
      .map(function (d) { return d.slug; });
  }

  function partiNamn(kod) { return V.partiNamn(L.data, kod); }

  function valtParti() { return el("valj-parti").value; }
  function valtMatt() { return el("valj-matt").value; }
  function valdOvergang() { return el("valj-jamfor").value; }

  /* "2022-2026" är nyckeln i datafilen; tankstreck är bara för ögat. */
  function visaOvergang(o) { return o.replace("-", "–"); }

  /* Distriktets stil i andelsdiagrammet: palettens åtta färger, och
     därefter samma åtta färger en gång till med en annan punktform. Det
     är punktformen och inte linjen som skiljer varven åt, för streckning
     är upptagen på den här sidan: en streckad linje betyder "går inte
     att jämföra" och får inte också betyda "andra varvet i paletten".
     Punktformen står i legenden, så ett nionde distrikt går att peka ut
     där även om färgen är samma som det första distriktets. */
  var VARVPUNKT = ["circle", "triangle", "rectRot", "star"];

  function distriktStil(i) {
    return {
      farg: K.PALETT[i % K.PALETT.length],
      punkt: VARVPUNKT[Math.floor(i / K.PALETT.length) % VARVPUNKT.length]
    };
  }

  /* Partiets stil i partidiagrammet: palettens åtta färger, och svart
     med stjärnmarkör som nionde. Aldrig streckning – se MAX_PARTIER. */
  function partiStil(i) {
    if (i < K.PALETT.length) {
      var stil = K.serieStil(i);
      return { farg: stil.farg, punkt: stil.punkt };
    }
    return { farg: FARG.ink, punkt: "star" };
  }

  S.MAX_LINJER = MAX_LINJER;
  S.MAX_PARTIER = MAX_PARTIER;
  S.FARG_KOMMUN = FARG_KOMMUN;
  S.FARG_GRUPP = FARG_GRUPP;
  S.STRECK_BROTT = STRECK_BROTT;
  S.TJOCK_HUVUD = TJOCK_HUVUD;
  S.TJOCK_VALT = TJOCK_VALT;
  S.TUNN_OVRIG = TUNN_OVRIG;
  S.ar = ar;
  S.arStr = arStr;
  S.tecken = tecken;
  S.procentenheter = procentenheter;
  S.tonad = tonad;
  S.distriktFor = distriktFor;
  S.valdaSlugar = valdaSlugar;
  S.partiNamn = partiNamn;
  S.valtParti = valtParti;
  S.valtMatt = valtMatt;
  S.valdOvergang = valdOvergang;
  S.visaOvergang = visaOvergang;
  S.distriktStil = distriktStil;
  S.partiStil = partiStil;
})();
