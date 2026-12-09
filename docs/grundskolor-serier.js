/* Grundskolorna i årskurs 9 — diagrammets serier. Alla grundskolor-filer
   delar läget och hjälparna genom window.SKOLSIDA. */
(function () {
  "use strict";

  var K = window.KIS;
  var FARG = K.FARG;
  var S = window.SKOLSIDA;
  var L = S.lage;
  var punkt = S.punkt;
  var vardet = S.vardet;
  var senasteVarde = S.senasteVarde;

  /* Elever i årskurs 9 per år, null för ett år utan rad. */
  function antalet(s) {
    return L.data.ar.map(function (a) {
      var post = s.varden[String(a)];
      return post ? post.antal : null;
    });
  }

  /* En skolas linje i måttet. Ett dolt värde och ett år utan rad blir
     båda null, en lucka; punkter bär markeringen för pekrutan. */
  function skolSerie(s, matt) {
    var stil = K.serieStilPunkt(L.stilnr[s.id]);
    return {
      label: s.namn,
      skolId: s.id,
      data: L.data.ar.map(function (a) { return vardet(s, a, matt.falt); }),
      punkter: L.data.ar.map(function (a) { return punkt(s, a, matt.falt); }),
      antal: antalet(s),
      borderColor: stil.farg,
      backgroundColor: stil.farg,
      pointStyle: stil.punkt,
      borderWidth: 2,
      pointRadius: 4,
      pointHoverRadius: 7,
      pointBorderColor: FARG.surface,
      pointBorderWidth: 1,
      spanGaps: false,
      tension: 0,
      hidden: !!L.dolda[s.id],
      sist: senasteVarde(s, matt.falt)
    };
  }

  /* Skolornas linjer, i den ordning de slutar i diagrammets högerkant. */
  function skolserier(skolor, matt) {
    return skolor.map(function (s) { return skolSerie(s, matt); })
      .sort(function (x, y) { return y.sist - x.sist; });
  }

  /* Kopplingen från en föregångare till efterträdaren: en streckad linje
     i efterträdarens färg mellan föregångarens sista och efterträdarens
     första år. Utan värde i någon av ändarna ritas ingen – hellre ingen
     linje än en över ett dolt tal. */
  function koppling(fore, s, matt) {
    var v1 = vardet(fore, fore.sistaAr, matt.falt);
    var v2 = vardet(s, s.forstaAr, matt.falt);
    if (v1 === null || v2 === null) return null;
    var stil = K.serieStilPunkt(L.stilnr[s.id]);
    return {
      label: fore.namn + " → " + s.namn,
      koppling: true,
      fran: fore.id,
      till: s.id,
      skolId: s.id + "/" + fore.id,
      data: L.data.ar.map(function (a) {
        return a === fore.sistaAr ? v1 : (a === s.forstaAr ? v2 : null);
      }),
      borderColor: stil.farg,
      backgroundColor: stil.farg,
      borderDash: [6, 4],
      borderWidth: 2,
      pointRadius: 0,
      pointHoverRadius: 0,
      spanGaps: true,
      tension: 0,
      hidden: !!(L.dolda[fore.id] || L.dolda[s.id])
    };
  }

  /* Kopplingarna mellan de visade skolorna; en föregångare som inte
     visas får ingen. */
  function kopplingar(skolor, matt) {
    var finns = {};
    skolor.forEach(function (x) { finns[x.id] = true; });
    var ut = [];
    skolor.forEach(function (s) {
      s.foregangare.forEach(function (f) {
        var k = finns[f.id] ? koppling(L.skola[f.id], s, matt) : null;
        if (k) ut.push(k);
      });
    });
    return ut;
  }

  /* Kommunsnitten är Skolverkets egna tal för Kungsbacka som helhet. De
     ritas tjockare, i neutrala toner och med egna punktformer, så att de
     går att skilja från skolorna på form och inte bara på färg. Streckning
     används inte: den är reserverad för kopplingarna mellan skolor. */
  function snittStil(i) {
    return [
      { farg: FARG.ink, punkt: "crossRot" },
      { farg: FARG.ink2, punkt: "cross" },
      { farg: FARG.muted, punkt: "star" }
    ][i];
  }

  function snittSerie(s, i, matt) {
    var stil = snittStil(i);
    return {
      label: s.namn,
      skolId: s.id,
      snitt: true,
      data: L.data.ar.map(function (a) { return vardet(s, a, matt.falt); }),
      punkter: L.data.ar.map(function (a) { return punkt(s, a, matt.falt); }),
      antal: antalet(s),
      borderColor: stil.farg,
      backgroundColor: stil.farg,
      pointStyle: stil.punkt,
      borderWidth: 3,
      pointRadius: 6,
      pointHoverRadius: 9,
      /* Korsen och stjärnan är streckfigurer: en ljus kant skulle äta upp
         dem, så kanten har linjens egen färg. */
      pointBorderColor: stil.farg,
      pointBorderWidth: 2,
      spanGaps: false,
      tension: 0,
      hidden: !!L.dolda[s.id]
    };
  }

  S.snittStil = snittStil;
  S.snittSerie = snittSerie;
  S.skolserier = skolserier;
  S.kopplingar = kopplingar;
})();
