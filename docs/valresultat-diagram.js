/* Valresultat per valdistrikt — det diagrammen delar: axelrubriker, höjd,
   inställningar, härkomst och noterna om brott i serierna. Alla
   valresultat-filer delar läget och hjälparna genom window.VALSIDA
   (#123). */
(function () {
  "use strict";

  var K = window.KIS;
  var talSv = K.talSv;
  var esc = K.esc;
  var V = window.VALUPPSLAG;
  var harkomst = V.harkomst;
  var egetAr = V.egetAr;
  var rakna_upp = V.raknaUpp;
  var S = window.VALSIDA;
  var L = S.lage;
  var arStr = S.arStr;
  var distriktFor = S.distriktFor;
  var valtMatt = S.valtMatt;
  var visaOvergang = S.visaOvergang;

  /* ---------- Diagram 1: andelen per valår ---------- */

  function enhet() { return valtMatt() === "antal" ? "röster" : "%"; }

  function yTitel() {
    return valtMatt() === "antal"
      ? "Antal röster" : "Andel av de giltiga rösterna (%)";
  }

  /* Legenden ligger under diagrammet och tar sin plats ur ritytan. Med
     tolv markerade distrikt blir den flera rader hög – på en smal skärm
     ännu fler – och ritytan hade då tryckts ihop tills linjerna låg på
     varandra. Diagrammet växer i stället med legenden, så att bilden är
     lika hög oavsett hur många distrikt som är markerade.

     Legendens höjd går inte att räkna ut i förväg: den beror på
     skärmbredden och på hur långa distriktsnamnen är. Den läses därför
     av efter första ritningen. En höjdändring flyttar inga rader i
     legenden – den är lika bred som förut – så en omläsning räcker. */
  var HOJD = 420;
  var LEGEND_EN_RAD = 34;

  function vaxMedLegend(chart, bashojd) {
    if (!chart.legend) return;
    var wrap = chart.canvas.parentElement;
    var onskad = bashojd +
      Math.max(0, Math.round(chart.legend.height) - LEGEND_EN_RAD);
    if (parseInt(wrap.style.height, 10) === onskad) return;
    wrap.style.height = onskad + "px";
    chart.resize();
  }

  /* `matt` är normalt måttväljarens värde. Diagrammet över de tre valen
     skickar med "andel" i stället: det visar alltid andelar, och skulle
     annars få heltalsformaterade tickar så fort väljaren står på antal.

     Axlarna går genom K.kategoriAxel och K.mattAxel, så att sidan ser ut
     som de andra (#72). Tickarna lämnas som de var – valåren är få nog
     att alla får plats. */
  /* Legenden ritar punktformen och inte bara en färgruta. Med fler
     serier än paletten har färger är formen det som skiljer det nionde
     distriktet från det första, och då måste den synas också i
     legenden. */
  function basLegend() {
    return {
      display: true,
      position: "bottom",
      labels: {
        usePointStyle: true,
        pointStyleWidth: 14,
        generateLabels: function (chart) {
          var etiketter =
            Chart.defaults.plugins.legend.labels.generateLabels(chart);
          etiketter.forEach(function (e) {
            var ds = chart.data.datasets[e.datasetIndex];
            if (ds && ds.legendFarg) {
              e.fillStyle = ds.legendFarg;
              e.strokeStyle = ds.legendFarg;
            }
          });
          return etiketter;
        }
      }
    };
  }

  function tooltipRad(formatera) {
    return function (it) {
      if (it.parsed.y === null) return it.dataset.label + ": –";
      var rad = it.dataset.label + ": " + formatera(it.parsed.y);
      var text = it.dataset.indikatorText
        && it.dataset.indikatorText[it.dataIndex];
      return text ? rad + " (" + text + ")" : rad;
    };
  }

  function basAxlar(ytitel, matt) {
    return {
      x: K.kategoriAxel({ titel: "Valår" }),
      y: K.mattAxel({
        titel: ytitel,
        franNoll: matt === "antal",
        ticks: {
          callback: function (v) {
            return matt === "antal" ? talSv(v) : talSv(v, 1);
          }
        }
      })
    };
  }

  function basOptions(ytitel, formatera, matt) {
    var opt = K.diagramStomme({
      pekar: "nearest",
      legend: basLegend(),
      tooltip: { label: tooltipRad(formatera) }
    });
    opt.scales = basAxlar(ytitel, matt || valtMatt());
    return opt;
  }

  function formateraVarde(v) {
    return valtMatt() === "antal"
      ? talSv(v) + " röster" : talSv(v, 1) + " %";
  }

  /* Två skilda skäl till att en linje bryts, och de får inte blandas
     ihop: antingen fanns valdistriktet inte det året, eller så fanns det
     men Valmyndigheten anser inte att det går att jämföra. Gruppregeln
     hör bara hemma där flera distrikt summeras. */

  /* De distrikt en indikator vilar på, som "Kolla Norra före 2022:
     Kolla (2018), Västra Villastaden/Kolla (2010–2014)". Ett distrikt
     kan byta ursprung på vägen bakåt, och då ska båda stå där. */
  function harkomstText(d) {
    var perNamn = {}, ordning = [];
    arStr().forEach(function (a) {
      var h = egetAr(d, a) ? null : harkomst(d, a);
      if (!h) return;
      var namn = rakna_upp(h.fran.map(function (f) { return f.namn; }));
      if (!perNamn[namn]) { perNamn[namn] = []; ordning.push(namn); }
      perNamn[namn].push(a);
    });
    if (!ordning.length) return null;
    return d.namn + ": " + ordning.map(function (namn) {
      var a = perNamn[namn];
      return namn + " (" + (a.length > 1 ? a[0] + "–" + a[a.length - 1] : a[0]) + ")";
    }).join(", ");
  }

  /* Ett markerat distrikt kan vara ursprung för ett annat markerat
     distrikt. Då ligger den delen av rösterna i gruppens summa två
     gånger, och det ska stå i klartext i stället för att tigas ihjäl. */
  function dubbelraknade(lista) {
    var koder = {};
    lista.forEach(function (d) {
      arStr().forEach(function (a) {
        if (d.kod[a]) koder[a + ":" + d.kod[a]] = d.namn;
      });
    });
    var trassel = [];
    lista.forEach(function (d) {
      arStr().forEach(function (a) {
        var h = egetAr(d, a) ? null : harkomst(d, a);
        if (!h) return;
        h.fran.forEach(function (f) {
          var annat = koder[a + ":" + f.kod];
          if (annat && trassel.indexOf(annat) < 0) trassel.push(annat);
        });
      });
    });
    return trassel;
  }

  function saknas(d, a) { return d.giltiga[a] === null || d.giltiga[a] === undefined; }

  /* Åren distriktet varken fanns eller har en härkomst. */
  function saknadeAr(d) {
    return arStr().filter(function (a) { return !egetAr(d, a) && !harkomst(d, a); })
      .map(function (a) { return d.namn + " " + a; });
  }

  /* Övergångarna där distriktet fanns båda åren men inte går att jämföra. */
  function omritadeOvergangar(d) {
    return L.data.overgangar.filter(function (o) {
      var delar = o.split("-");
      return !d.jamforbart[o] && !saknas(d, delar[0]) && !saknas(d, delar[1]);
    }).map(function (o) { return d.namn + " " + visaOvergang(o); });
  }

  function harkomstNot(harkomster) {
    return "Streckad linje med ihålig punkt: valdistriktet fanns inte " +
      "det året, och talet är i stället områdets &ndash; siffrorna för det " +
      "distrikt marken låg i då (" + esc(harkomster.join("; ")) + "). Det " +
      "är en indikator för området och inte distriktets resultat" +
      (valtMatt() === "antal"
        ? "; antalet röster är dessutom vägt efter yta och därför grovt"
        : "") + ".";
  }

  function saknadNot(saknade, medGrupp) {
    return "Avbrott i linjen: valdistriktet fanns inte det året, och " +
      "ingen källa anger vilket distrikt marken låg i (" +
      esc(saknade.join(", ")) + ")." +
      (medGrupp ? " Gruppens linje ritas bara de år alla markerade " +
        "distrikt har ett tal, eftersom summan annars inte är gruppen." : "");
  }

  function omritadNot(omritade) {
    return "Streckad linje: Valmyndigheten anser inte att distriktet " +
      "går att jämföra mellan de två valen, eftersom gränserna ritades om (" +
      esc(omritade.join(", ")) + ").";
  }

  function dubbelNot(lista) {
    var trassel = dubbelraknade(lista);
    return trassel.length
      ? "Observera: " + esc(trassel.join(", ")) + " är också " +
        "ursprung för ett annat markerat distrikt, så gruppens " +
        "indikatorår innehåller de rösterna två gånger."
      : null;
  }

  function samla(lista, del) {
    return lista.reduce(function (alla, d) { return alla.concat(del(d)); }, []);
  }

  function brottsNoter(slugar, medGrupp) {
    var lista = slugar.map(function (s) { return distriktFor(s); }).filter(Boolean);
    var harkomster = lista.map(harkomstText).filter(Boolean);
    var saknade = samla(lista, saknadeAr);
    var omritade = samla(lista, omritadeOvergangar);
    var noter = [];
    if (harkomster.length) noter.push(harkomstNot(harkomster));
    if (saknade.length) noter.push(saknadNot(saknade, medGrupp));
    if (omritade.length) noter.push(omritadNot(omritade));
    var dubbel = medGrupp ? dubbelNot(lista) : null;
    if (dubbel) noter.push(dubbel);
    return noter;
  }

  S.enhet = enhet;
  S.yTitel = yTitel;
  S.HOJD = HOJD;
  S.vaxMedLegend = vaxMedLegend;
  S.basOptions = basOptions;
  S.formateraVarde = formateraVarde;
  S.brottsNoter = brottsNoter;
})();
