/* Prognoskollen — källorna, noten om årgångar och metadataraden. Alla
   prognos-filer delar läget och hjälparna genom window.PROGNOSSIDA. */
(function () {
  "use strict";

  var K = window.KIS;
  var el = K.el;
  var esc = K.esc;
  var S = window.PROGNOSSIDA;
  var TOTALSIDA = S.TOTALSIDA;
  var ANNAN_INDELNING = S.ANNAN_INDELNING;

  /* ---------- Källor ---------- */

  function initKallor(data) {
    var html = data.prognoser.map(function (p) {
      return K.kallpost({
        titel: p.rapportTitel,
        detalj: p.sidhanvisning ? "Siffrorna hämtade ur: " + p.sidhanvisning : "",
        lankar: [[p.lokalPdf, "Läs rapporten (PDF)"],
                 [p.kallaUrl, "Original hos källan"],
                 [p.arkivUrl, "Arkiverad kopia"]]
      });
    }).join("");
    var scb = data.utfallMeta;
    html += K.kallpost({
      titel: "Faktisk folkmängd: " + scb.kalla,
      detalj: scb.matt + ". Hämtad " + scb.hamtad + ".",
      lankar: [[scb.kallaUrl, "Öppna tabellen hos SCB"]]
    });
    el("lista-kallor").innerHTML = html;
    el("sektion-kallor").hidden = false;
    el("om-uppdaterad").textContent =
      "Utfallssiffrorna hämtades från SCB " + data.utfallMeta.hamtad + ".";
  }

  /* Årgångar som finns för hela befolkningen men inte i den här serien –
     på 16–19-sidan är det 2021 års rapport, som redovisar en annan
     åldersindelning. Räknas fram ur de två filerna i stället för att
     hårdkodas. */
  function initNotArgangar(data, jamfor) {
    if (!jamfor) return;
    var egna = {};
    data.prognoser.forEach(function (p) { egna[p.prognosAr] = true; });
    var saknade = jamfor.prognoser
      .map(function (p) { return p.prognosAr; })
      .filter(function (a) { return !egna[a]; });
    if (!saknade.length) return;
    K.sattDataNot("not-argangar",
      "<p>Prognosrapporten från <strong>" + esc(saknade.join(", ")) + "</strong> " +
      "ingår inte på den här sidan: den redovisar åldersgrupperna på ett " +
      "annat sätt" + (ANNAN_INDELNING ? " (" + esc(ANNAN_INDELNING) + ")" : "") +
      " och går därför inte att jämföra rakt av. Den finns med på " +
      "<a href=\"" + esc(TOTALSIDA) + "\">sidan för hela befolkningen</a>.</p>");
  }

  function initMeta(data) {
    var prognosAr = data.prognoser.map(function (p) { return p.prognosAr; });
    var utfallAr = Object.keys(data.utfall).map(Number);
    K.visaMeta({
      kalla: K.kommunGenitiv(data.kommun) + " kommuns prognosrapporter och SCB",
      period: "prognoser " + Math.min.apply(null, prognosAr) + "–" +
        Math.max.apply(null, prognosAr),
      senaste: "utfall t.o.m. " + Math.max.apply(null, utfallAr),
      hamtad: data.utfallMeta.hamtad
    });
  }

  S.initKallor = initKallor;
  S.initNotArgangar = initNotArgangar;
  S.initMeta = initMeta;
})();
