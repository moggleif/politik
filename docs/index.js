/* Startsidan – fyller ämneskorten med beräknade sammanfattningar, så att
   en besökare redan här ser vad materialet innehåller. Allting räknas
   fram ur samma datafiler som analyssidorna använder; inga siffror är
   hårdkodade. Utan JavaScript, eller om en fil inte kan läsas, står
   kortens beskrivande text kvar som den är.

   Korten räknas fram i index-befolkning.js, index-skola.js,
   index-pengar.js och index-val.js (#135), som läses in före den här
   tillsammans med index-grund.js. Här hämtas filerna och korten skrivs. */
(function () {
  "use strict";

  var K = window.KIS;
  var el = K.el;
  var S = window.STARTSIDA;
  var visaKort = S.visaKort;

  function hamta(fil) {
    return fetch(fil).then(function (r) {
      if (!r.ok) throw new Error("HTTP " + r.status);
      return r.json();
    });
  }

  function hamtaEllerNull(fil) {
    return hamta(fil).catch(function () { return null; });
  }

  /* Ett kort ur en fil: när filen är läst skrivs kortet i faktalistan. */
  function kortUr(fil, faktaId, kort) {
    hamta(fil).then(function (d) { visaKort(faktaId, kort(d)); }).catch(function () {});
  }

  function enkelaKort() {
    kortUr("data-platser.json", null, S.platsKort);
    kortUr("data-amnesbetyg.json", "fakta-amnesbetyg", S.amnesKort);
    kortUr("data-befolkning.json", null,
      function (d) { return S.barnKort(d, "undertext-barn"); });
    kortUr("data-varberg-befolkning.json", null,
      function (d) { return S.barnKort(d, "undertext-varberg-barn"); });
    kortUr("data-nian-gymnasiet.json", "fakta-nian", S.nianKort);
    kortUr("data-kostnader.json", "fakta-kostnader", S.kostnadsKort);
    kortUr("data-resurser.json", "fakta-resurser", S.resursKort);
    kortUr("data-fortidsroster/" + (el("fakta-val").getAttribute("data-omrade") || "1384") +
      ".json", "fakta-val", function (d) { return S.valKort(d, K.idagSv()); });
  }

  /* Kungsbacka och Varberg: samma tre sidor, byggda av samma skript. */
  function befolkningsKort(filer, ids) {
    Promise.all(filer.map(hamtaEllerNull)).then(function (svar) {
      if (svar[0]) visaKort(ids.fakta, S.befolkningsKort(svar[0], svar[1], ids));
    });
  }

  function gymnasieKort() {
    Promise.all(["data-meritvarden.json", "data-slutbetyg.json", "data-kull.json"]
      .map(hamtaEllerNull)).then(function (svar) {
      if (svar[0] || svar[1] || svar[2]) {
        visaKort("fakta-gymnasium", S.gymnasieKort(svar[0], svar[1], svar[2]));
      }
      var kallor = svar[1] && svar[1].kallor;
      if (kallor && kallor.length) {
        el("om-uppdaterad").textContent = "Slutbetygen hämtades senast från " +
          "Skolverket " + kallor[kallor.length - 1].hamtad +
          "; övriga källors hämtningsdatum står på respektive sida.";
      }
    });
  }

  /* Varje kort fylls oberoende: går en fil inte att läsa står kortets
     beskrivande text kvar. */
  enkelaKort();
  befolkningsKort(["data.json", "data-16-19.json"], {
    fakta: "fakta-befolkning", total: "undertext-befolkning",
    gymnasie: "undertext-gymnasiealdern"
  });
  befolkningsKort(["data-varberg.json", "data-varberg-16-18.json"], {
    fakta: "fakta-varberg", total: "undertext-varberg-befolkning",
    gymnasie: "undertext-varberg-gymnasiealdern"
  });
  gymnasieKort();
})();
