/* Valresultat per valdistrikt — diagram 1, andelen per valår, diagram 1b,
   samma parti i de tre valen, och diagram 3, partierna i samma område.
   Alla valresultat-filer delar läget och hjälparna genom window.VALSIDA
   (#123). */
(function () {
  "use strict";

  var K = window.KIS;
  var FARG = K.FARG;
  var el = K.el;
  var talSv = K.talSv;
  var esc = K.esc;
  var V = window.VALUPPSLAG;
  var VALEN = V.VALEN;
  var valetFor = V.valetFor;
  var distriktSerie = V.distriktSerie;
  var rakna_upp = V.raknaUpp;
  var S = window.VALSIDA;
  var L = S.lage;
  var MAX_LINJER = S.MAX_LINJER;
  var FARG_KOMMUN = S.FARG_KOMMUN;
  var FARG_GRUPP = S.FARG_GRUPP;
  var TJOCK_VALT = S.TJOCK_VALT;
  var TUNN_OVRIG = S.TUNN_OVRIG;
  var arStr = S.arStr;
  var tonad = S.tonad;
  var distriktFor = S.distriktFor;
  var valdaSlugar = S.valdaSlugar;
  var partiNamn = S.partiNamn;
  var valtParti = S.valtParti;
  var distriktStil = S.distriktStil;
  var partiStil = S.partiStil;
  var kommunSerie = S.kommunSerie;
  var gruppSerie = S.gruppSerie;
  var omradet = S.omradet;
  var partietFanns = S.partietFanns;
  var linje = S.linje;
  var yTitel = S.yTitel;
  var HOJD = S.HOJD;
  var vaxMedLegend = S.vaxMedLegend;
  var basOptions = S.basOptions;
  var formateraVarde = S.formateraVarde;
  var brottsNoter = S.brottsNoter;

  function andelsLinjer(parti, slugar) {
    var kommun = kommunSerie();
    /* Utan markering är kommunen inte längre en referens i bakgrunden
       utan sidans ämne, och ritas då i sajtens blå. */
    if (!slugar.length) return [linje(kommun, parti, { farg: FARG.blaMork, punkt: "circle", tjock: 3 })];
    /* Kommunen som grå referens bakom de markerade distrikten. */
    var datasets = [linje(kommun, parti, { farg: FARG_KOMMUN, punkt: "rectRot" })];
    if (slugar.length <= MAX_LINJER) {
      slugar.forEach(function (s, i) {
        datasets.push(linje(distriktSerie(distriktFor(s)), parti, distriktStil(i)));
      });
    }
    if (slugar.length > 1) {
      datasets.push(linje(gruppSerie(slugar), parti,
        { farg: FARG_GRUPP, punkt: "circle", tjock: 3.5 }));
    }
    return datasets;
  }

  function andelsNoter(slugar) {
    var noter = [];
    if (slugar.length > MAX_LINJER) {
      noter.push("Med " + slugar.length + " markerade distrikt ritas bara " +
        "gruppen och kommunen. Markera högst " + MAX_LINJER +
        " distrikt för att se dem var för sig.");
    }
    return noter.concat(brottsNoter(slugar, true));
  }

  function ritaAndel() {
    var parti = valtParti();
    var slugar = valdaSlugar();
    var chart = K.rita("diagram-andel", {
      type: "line",
      data: { labels: arStr(), datasets: andelsLinjer(parti, slugar) },
      options: basOptions(yTitel(), formateraVarde)
    }, HOJD);
    vaxMedLegend(chart, HOJD);
    K.aktiveraToning(chart, true);
    el("rubrik-andel").textContent =
      "Hur har " + partiNamn(parti) + " gått i distrikten?";
    K.sattDataNot("not-andel", andelsNoter(slugar).join(" "));
  }

  /* ---------- Diagram 1b: samma parti i de tre valen ----------
     Sidan visar ett val i taget, och frågan som då infinner sig är om
     området röstar likadant i de andra två. Diagrammet är spegelbilden
     av partidiagrammet längre ned: där är serierna partier i ett val,
     här är de val för ett parti. Området är detsamma som resten av sidan
     handlar om, och de tre filerna har samma valdistrikt, så en markerad
     grupp betyder samma sak i alla tre.

     Det val som är valt högst upp ritas tjockt och i full färg, de andra
     två tunnare bakom – samma grepp som de små distriktsdiagrammen
     använder för det valda partiet, så att man ser var man står. */

  /* "kommunvalet", "regionvalet", "riksdagsvalet" – varje datafil bär
     sitt eget namn, och prosan ska använda det och inte väljarens
     etikett, som är gjord för en rullgardin ("Kommunfullmäktige"). */
  function valKort(nyckel) {
    var kalla = L.filer[nyckel];
    return kalla ? kalla.valKort : valetFor(nyckel).etikett.toLowerCase();
  }

  /* Jämförelsen gäller de partier som ställer upp i alla tre valen – i
     Kungsbacka de åtta riksdagspartierna. Ett lokalt parti har inget att
     jämföras med: Kungsbackaborna står på kommunvalets och regionvalets
     valsedlar men inte på riksdagens, och en bild med en linje som slutar
     i luften svarar inte på frågan diagrammet ställer.

     Vilka partierna är läses ur filerna och står inte som en uppräkning
     här: ett parti som redovisas för sig i alla tre valen ställde upp i
     alla tre. Restposten ÖVR undantas – den rymmer olika partier i de tre
     valen, så en jämförelse av den mäter inte samma sak i de tre ändarna. */
  function valenMedPartiet(parti) {
    return VALEN.filter(function (v) {
      var kalla = L.filer[v.nyckel];
      if (!kalla) return false;
      for (var i = 0; i < kalla.partier.length; i++) {
        if (kalla.partier[i].kod === parti) return true;
      }
      return false;
    });
  }

  function garAttJamforaMellanValen(parti) {
    return parti !== "ÖVR" && valenMedPartiet(parti).length === VALEN.length;
  }

  /* Vilka år partiet inte stod på valsedeln i ett visst val. Tomt betyder
     att det fanns med hela vägen. */
  function utanValsedel(parti, kalla) {
    return arStr().filter(function (a) {
      return !partietFanns(parti, a, kalla);
    });
  }

  /* Utan alla tre valen finns ingen jämförelse att rita. Diagrammet
     plockas då bort i stället för att stå kvar med gamla siffror, och
     noten säger varför. */
  function tomtTreVal(parti) {
    K.taBortDiagram("diagram-tre-val");
    el("kort-tre-val").hidden = true;
    var med = valenMedPartiet(parti).map(function (v) {
      return valKort(v.nyckel);
    });
    K.sattDataNot("not-tre-val", parti === "ÖVR"
      ? "<strong>Övriga partier</strong> går inte att jämföra mellan " +
        "valen: restposten rymmer olika partier i de tre valen, så de " +
        "tre talen mäter inte samma sak. Välj ett parti för sig ovanför."
      : "Jämförelsen gäller de partier som ställer upp i alla tre valen " +
        "&ndash; i Kungsbacka de åtta riksdagspartierna. " +
        esc(partiNamn(parti)) + " finns " +
        (med.length ? "bara i " + esc(rakna_upp(med))
          : "inte i något av valen") + ".");
  }

  function treValLinje(v, i, parti) {
    var kalla = L.filer[v.nyckel];
    var stil = partiStil(i);
    var arValt = v.nyckel === L.data.valNyckel;
    var rad = linje(omradet(kalla), parti,
      { farg: stil.farg, punkt: stil.punkt, tjock: arValt ? TJOCK_VALT : TUNN_OVRIG }, kalla);
    rad.label = v.etikett;
    rad.pointRadius = arValt ? 4 : 2;
    if (!arValt) rad.borderColor = tonad(stil.farg);
    return rad;
  }

  function treValNoter(parti) {
    var luckor = [];
    VALEN.forEach(function (v) {
      var utan = utanValsedel(parti, L.filer[v.nyckel]);
      if (utan.length) luckor.push(valKort(v.nyckel) + "s valsedel " + utan.join(", "));
    });
    var noter = [];
    if (luckor.length) {
      noter.push("Avbrott i linjen: " + esc(partiNamn(parti)) +
        " fanns inte på " + esc(rakna_upp(luckor)) + ".");
    }
    return noter.concat(brottsNoter(valdaSlugar(), true));
  }

  function ritaTreVal() {
    var parti = valtParti();
    var serie = omradet();
    el("rubrik-tre-val").textContent = "Röstar " +
      (serie.antalDistrikt ? "det markerade området" : "Kungsbacka") +
      " olika i de tre valen?";
    if (!garAttJamforaMellanValen(parti)) {
      tomtTreVal(parti);
      return;
    }
    el("kort-tre-val").hidden = false;
    K.rita("diagram-tre-val", {
      type: "line",
      data: {
        labels: arStr(),
        datasets: VALEN.map(function (v, i) { return treValLinje(v, i, parti); })
      },
      options: basOptions("Andel av de giltiga rösterna (%)", function (v) {
        return talSv(v, 1) + " %";
      }, "andel")
    }, HOJD);
    K.sattDataNot("not-tre-val", treValNoter(parti).join(" "));
  }

  /* ---------- Diagram 3: partierna i samma område ---------- */

  function ritaPartier() {
    var serie = omradet();
    var koder = L.data.partier.map(function (p) { return p.kod; })
      .filter(function (k) { return L.valdaPartier[k]; });
    var datasets = koder.map(function (kod, i) {
      var d = linje(serie, kod, partiStil(i));
      d.label = partiNamn(kod);
      return d;
    });

    vaxMedLegend(K.rita("diagram-partier", {
      type: "line",
      data: { labels: arStr(), datasets: datasets },
      options: basOptions(yTitel(), formateraVarde)
    }, HOJD), HOJD);

    el("rubrik-partier").textContent =
      "Hur har partierna gått i " +
      (serie.antalDistrikt ? "det markerade området" : "hela kommunen") + "?";

    K.sattDataNot("not-partier", brottsNoter(valdaSlugar(), true).join(" "));
  }

  S.ritaAndel = ritaAndel;
  S.valKort = valKort;
  S.garAttJamforaMellanValen = garAttJamforaMellanValen;
  S.ritaTreVal = ritaTreVal;
  S.ritaPartier = ritaPartier;
})();
