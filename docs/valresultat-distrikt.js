/* Valresultat per valdistrikt — diagram 4, partierna i vart och ett av
   distrikten. Alla valresultat-filer delar läget och hjälparna genom
   window.VALSIDA (#123). */
(function () {
  "use strict";

  var K = window.KIS;
  var el = K.el;
  var esc = K.esc;
  var V = window.VALUPPSLAG;
  var distriktSerie = V.distriktSerie;
  var S = window.VALSIDA;
  var L = S.lage;
  var MAX_LINJER = S.MAX_LINJER;
  var TJOCK_HUVUD = S.TJOCK_HUVUD;
  var TUNN_OVRIG = S.TUNN_OVRIG;
  var ar = S.ar;
  var arStr = S.arStr;
  var tonad = S.tonad;
  var distriktFor = S.distriktFor;
  var valdaSlugar = S.valdaSlugar;
  var partiNamn = S.partiNamn;
  var valtParti = S.valtParti;
  var valtMatt = S.valtMatt;
  var partiStil = S.partiStil;
  var varde = S.varde;
  var linje = S.linje;
  var yTitel = S.yTitel;
  var basOptions = S.basOptions;
  var formateraVarde = S.formateraVarde;
  var brottsNoter = S.brottsNoter;

  /* ---------- Diagram 4: partierna i vart och ett av distrikten ----------
     Diagram 3 svarar på hur partierna gått i det markerade området, och
     summerar då ihop distrikten till ett. Den här frågan är den motsatta:
     hur ser partifältet ut i varje distrikt för sig? Distrikten är därför
     inte ett eget reglage utan samma markering som resten av sidan – en
     kryssruta mer ger ett diagram mer, och den som vill jämföra två
     distrikt kryssar i två.

     Små diagram bredvid varandra jämförs med ögat, och då måste de dela
     y-axel: annars betyder samma linjehöjd sju procent i ett distrikt och
     tjugo i nästa. Skalan räknas över alla visade distrikt och alla
     ikryssade partier tillsammans.

     Teckenförklaringen står en gång över rutnätet i stället för en gång
     per diagram: färgerna är desamma i alla diagrammen, och tolv
     teckenförklaringar hade tagit mer plats än diagrammen de förklarar.

     Det valda partiet är sidans ämne också här: det ritas tjockt och i
     full färg, de andra blekt och tunt. Punkterna behåller sin fulla
     färg – en linje på trettio procents opacitet går att se men inte att
     peka ut, och det är punkterna teckenförklaringen visar. Tjocklekarna
     står bland de andra formkonstanterna högst upp. */

  /* Samma tak som för linjerna i diagram 1, och av samma skäl som gäller
     där: över tolv distrikt är markeringen inte längre en grupp man läser
     distrikt för distrikt. Här är bilderna visserligen skilda åt, men ett
     rutnät med 46 diagram är en sida ingen läser – och 46 diagram ritas
     om vid varje kryss. */
  var MAX_SMADIAGRAM = MAX_LINJER;
  var SMA_HOJD = 250;

  /* Diagrammen skapas och rivs med markeringen, så deras id:n måste
     sparas: Chart.js-instansen lever kvar i registret även när canvasen
     tagits ur DOM:en. */
  var smadiagram = [];

  /* Teckenförklaringens markörer ritas som SVG i samma former som
     Chart.js punkter, så att förklaringen och diagrammen visar samma
     sak. Formen bär information här – det nionde partiet har palettens
     första färg – och får därför inte vara en färgruta. */
  var PUNKT_SVG = {
    circle: '<circle cx="7" cy="7" r="5.4"/>',
    rect: '<rect x="1.9" y="1.9" width="10.2" height="10.2"/>',
    triangle: '<polygon points="7,1.2 12.9,12 1.1,12"/>',
    rectRot: '<polygon points="7,0.8 13.2,7 7,13.2 0.8,7"/>',
    star: '<polygon points="7,0.5 8.6,5.3 13.6,5.3 9.5,8.3 11.1,13.1 7,10.1 2.9,13.1 4.5,8.3 0.4,5.3 5.4,5.3"/>'
  };

  function punktMarke(stil) {
    return '<svg class="teckenmarke" width="14" height="14" viewBox="0 0 14 14" ' +
      'aria-hidden="true" focusable="false" fill="' + esc(stil.farg) + '">' +
      (PUNKT_SVG[stil.punkt] || PUNKT_SVG.circle) + "</svg>";
  }

  function ritaTeckenforklaring(koder, visa) {
    var plats = el("teckenforklaring-enskilt");
    var huvud = valtParti();
    plats.innerHTML = !visa ? "" : koder.map(function (kod, i) {
      return '<span class="teckenpost' +
        (kod === huvud ? " teckenpost-huvud" : "") + '">' +
        punktMarke(partiStil(i)) + esc(partiNamn(kod)) + "</span>";
    }).join("");
    plats.hidden = !visa || !koder.length;
  }

  /* Gemensam y-axel för alla de små diagrammen. Ändarna rundas utåt till
     ett jämnt tal i stället för att läggas precis vid den högsta och den
     lägsta punkten: annars står "51,4" som översta gradering i alla tolv
     diagrammen, och avläsningen blir svårare än den behöver vara. I
     antalsläget börjar axeln som annars på noll. */
  function jamntSteg(spann) {
    if (!(spann > 0)) return 1;
    var tiopotens = Math.pow(10, Math.floor(Math.log(spann) / Math.LN10));
    var kvot = spann / tiopotens;
    return kvot > 5 ? tiopotens : (kvot > 2 ? tiopotens / 2 : tiopotens / 5);
  }

  function gemensamSkala(serier, koder) {
    var min = Infinity, max = -Infinity;
    serier.forEach(function (serie) {
      koder.forEach(function (kod) {
        arStr().forEach(function (a) {
          var v = varde(serie, kod, a);
          if (v === null) return;
          if (v < min) min = v;
          if (v > max) max = v;
        });
      });
    });
    if (min === Infinity) return null;
    var steg = jamntSteg(max - min || Math.abs(max) || 1);
    return {
      min: valtMatt() === "antal" ? 0
        : Math.max(0, Math.floor(min / steg) * steg),
      max: Math.ceil((max + steg / 4) / steg) * steg
    };
  }

  /* Basdiagrammets inställningar, nedskalade: ingen teckenförklaring (den
     står över rutnätet), inga axelrubriker (de står i brödtexten, och i
     ett litet diagram tar de plats från bilden) och mindre tickar. */
  function smaOptions(skala) {
    var opt = basOptions(yTitel(), formateraVarde);
    opt.plugins.legend.display = false;
    opt.scales.x.title.display = false;
    opt.scales.y.title.display = false;
    opt.scales.x.ticks = { font: { size: 11 } };
    opt.scales.y.ticks.font = { size: 11 };
    if (skala) {
      opt.scales.y.min = skala.min;
      opt.scales.y.max = skala.max;
    }
    return opt;
  }

  function smaDatasets(serie, koder) {
    var huvud = valtParti();
    return koder.map(function (kod, i) {
      var stil = partiStil(i);
      var arHuvud = kod === huvud;
      var rad = linje(serie, kod,
        { farg: stil.farg, punkt: stil.punkt, tjock: arHuvud ? TJOCK_HUVUD : TUNN_OVRIG });
      rad.label = partiNamn(kod);
      rad.pointRadius = arHuvud ? 4 : 2;
      if (!arHuvud) rad.borderColor = tonad(stil.farg);
      return rad;
    });
  }

  function smaEtikett(d) {
    return "Diagram: partiernas " +
      (valtMatt() === "antal" ? "antal röster" : "andel av rösterna") +
      " i " + d.namn + ", " + ar()[0] + " till " + ar()[ar().length - 1];
  }

  function enskildaRubrik(huvud, lista) {
    el("rubrik-enskilt").textContent = lista.length === 1
      ? "Hur står " + partiNamn(huvud) + " mot de andra partierna i " +
        lista[0].namn + "?"
      : "Hur står " + partiNamn(huvud) +
        " mot de andra partierna, distrikt för distrikt?";
  }

  /* Ett diagram per distrikt i `lista`, på samma skala. Ger noterna. */
  function ritaSmadiagrammen(lista, koder, huvud) {
    /* Inte lista.map(distriktSerie): map skickar med indexet som
       andra argument, och det hade blivit distriktSerie(d, 1) för det
       andra distriktet – alltså "bara egna siffror", och inga
       indikatorer i något diagram utom det första. */
    var serier = lista.map(function (d) { return distriktSerie(d); });
    var skala = gemensamSkala(serier, koder);
    el("smadiagram-rutnat").innerHTML = lista.map(function (d) {
      return '<div class="kort smadiagram"><h3>' + esc(d.namn) + "</h3>" +
        '<div class="diagram-wrap"><canvas id="diagram-enskilt-' +
        esc(d.slug) + '" aria-label="' + esc(smaEtikett(d)) +
        '" role="img"></canvas></div></div>';
    }).join("");
    lista.forEach(function (d, i) {
      var id = "diagram-enskilt-" + d.slug;
      var chart = K.rita(id, {
        type: "line",
        data: { labels: arStr(), datasets: smaDatasets(serier[i], koder) },
        options: smaOptions(skala)
      }, SMA_HOJD);
      smadiagram.push(id);
      K.aktiveraToning(chart, false);
    });
    var noter = brottsNoter(lista.map(function (d) { return d.slug; }), false);
    if (!L.valdaPartier[huvud]) {
      noter.unshift(esc(partiNamn(huvud)) + " är urkryssat i diagrammet " +
        "ovanför och ritas därför inte heller här.");
    }
    return noter;
  }

  function utanSmadiagram(slugar) {
    if (!slugar.length) {
      el("smadiagram-rutnat").innerHTML = '<p class="forklaring">Inget valdistrikt är ' +
        "markerat. Kryssa i ett eller flera distrikt ovanför, så får " +
        "vart och ett av dem ett eget diagram här.</p>";
      return [];
    }
    el("smadiagram-rutnat").innerHTML = "";
    return ["Med " + slugar.length + " markerade distrikt ritas inga " +
      "diagram här. Markera högst " + MAX_SMADIAGRAM +
      " distrikt för att se partifältet i vart och ett av dem."];
  }

  function ritaEnskilda() {
    var slugar = valdaSlugar();
    var huvud = valtParti();
    var koder = L.data.partier.map(function (p) { return p.kod; })
      .filter(function (k) { return L.valdaPartier[k]; });
    var forManga = slugar.length > MAX_SMADIAGRAM;
    var lista = (slugar.length && !forManga)
      ? slugar.map(function (s) { return distriktFor(s); }).filter(Boolean) : [];

    /* Rita om från grunden: diagrammen är lika många som markeringarna. */
    smadiagram.forEach(K.taBortDiagram);
    smadiagram = [];
    enskildaRubrik(huvud, lista);
    ritaTeckenforklaring(koder, lista.length > 0);
    var noter = (!slugar.length || forManga)
      ? utanSmadiagram(slugar) : ritaSmadiagrammen(lista, koder, huvud);
    K.sattDataNot("not-enskilt", noter.join(" "));
  }

  S.ritaEnskilda = ritaEnskilda;
})();
