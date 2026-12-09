/* Startsidan — korten om befolkningsprognoserna (Kungsbacka och Varberg)
   och barnen 0–15 år. Alla index-filer delar funktionerna genom
   window.STARTSIDA. */
(function () {
  "use strict";

  var K = window.KIS;
  var talSv = K.talSv;
  var esc = K.esc;
  var S = window.STARTSIDA;
  var rad = S.rad;

  function prognosFakta(data) {
    var ar = data.prognoser.map(function (p) { return p.prognosAr; });
    var jamforda = {};
    data.prognoser.forEach(function (p) {
      Object.keys(p.avvikelser).forEach(function (a) { jamforda[a] = true; });
    });
    var jamfordaAr = Object.keys(jamforda).map(Number);
    return {
      argangar: data.prognoser.length,
      forsta: Math.min.apply(null, ar),
      sista: Math.max.apply(null, ar),
      jamforFrom: Math.min.apply(null, jamfordaAr),
      jamforTom: Math.max.apply(null, jamfordaAr),
      antalOver: data.skevhet ? data.skevhet.antalOver : null,
      antal: data.skevhet ? data.skevhet.antal : null
    };
  }

  /* Genomsnittligt absolut prognosfel vid en fast horisont, ur perAvstand.
     Ett enda snitt över alla horisonter (skevhet.medelAbsPct) blandar
     prognoser på allt från noll till femton års sikt och låter gamla
     årgångar väga tyngre, eftersom de hunnit få facit för fler år.
     Bara felet vid samma horisont går att tolka som ett kvalitetsmått. */
  function felVidHorisont(data, avstand) {
    var traff = (data.perAvstand || []).filter(function (r) {
      return r.avstand === avstand;
    })[0];
    var v = traff ? traff.medelAbsPct : null;
    return v === undefined ? null : v;
  }

  /* Felet ett, tre och fem år framåt; null när ingen horisont har ett. */
  function felPerHorisont(data) {
    if (!data) return null;
    var delar = [1, 3, 5].map(function (k) {
      var v = felVidHorisont(data, k);
      return v === null ? null : k + " år framåt " + talSv(v, 1) + " %";
    }).filter(function (d) { return d !== null; });
    return delar.length ? delar.join(" · ") : null;
  }

  /* Kohortframskrivningen: vad som redan är fött, utan någon modell. */
  function kohortRad(k, grupp) {
    if (!k || k.framskrivning[String(k.sistaAr)] === undefined) return null;
    return rad(esc(grupp.replace(/\s*år$/, "")) + "-åringar " + esc(k.sistaAr) +
      " av dem som redan bor här",
      talSv(k.framskrivning[String(k.sistaAr)]) + " (mot " +
      talSv(k.framskrivning[String(k.basAr + 1)]) + " år " + esc(k.basAr + 1) + ")");
  }

  function prognosRader(total, unga, grupp) {
    var t = prognosFakta(total);
    var tFel = felPerHorisont(total);
    var uFel = felPerHorisont(unga);
    return [
      rad("Prognosårgångar", t.argangar + " (" + t.forsta + "–" + t.sista + ")"),
      rad("Jämförs mot utfallet", t.jamforFrom + "–" + t.jamforTom),
      tFel === null ? null : rad("Absolut prognosfel i snitt, hela befolkningen", tFel),
      uFel === null ? null : rad("Absolut prognosfel i snitt, " + esc(grupp), uFel),
      kohortRad(unga && unga.kohort, grupp)
    ].filter(function (r) { return r !== null; });
  }

  /* Åt vilket håll prognoserna oftast missat, eller null utan underlag. */
  function hallText(t) {
    if (!t.antal || t.antalOver === null) return null;
    var over = t.antalOver, under = t.antal - over;
    var hall = over >= under
      ? over + " av " + t.antal + " prognosvärden låg över utfallet"
      : under + " av " + t.antal + " prognosvärden låg under utfallet";
    return "I de år som kan jämföras: " + hall + ".";
  }

  function gymnasieText(unga) {
    var k = unga && unga.kohort;
    if (k) {
      return "Kommunens prognoser mot utfallet – och en ren framskrivning av de " +
        "barn som redan bor i kommunen, fram till " + k.sistaAr + ".";
    }
    return unga ? "Kommunens prognoser för åldersgruppen jämförda med utfallet." : null;
  }

  /* Samma kort för Kungsbacka och Varberg: `ids` pekar ut kortets
     undertexter, åldersgruppens namn ("16–19 år" / "16–18 år") läses ur
     åldersgruppsfilen. */
  function befolkningsKort(total, unga, ids) {
    var grupp = unga && unga.serie ? unga.serie : "16–19 år";
    var texter = {};
    var hall = hallText(prognosFakta(total));
    var gymnasie = gymnasieText(unga);
    if (hall !== null) texter[ids.total] = hall;
    if (gymnasie !== null) texter[ids.gymnasie] = gymnasie;
    return { rader: prognosRader(total, unga, grupp), texter: texter };
  }

  /* Barnen 0–15 år: bara undertexten. */
  function barnKort(data, id) {
    var s = data && data.serier ? data.serier.filter(function (x) {
      return x.nyckel === "0-15";
    }).pop() : null;
    if (!s) return null;
    var texter = {};
    texter[id] = "Faktiskt utfall " + s.forstaAr + "–" + s.sistaAr + ", störst " +
      s.hogstaAr + " (" + talSv(s.hogsta) + ").";
    return { rader: [], texter: texter };
  }

  S.felPerHorisont = felPerHorisont;
  S.befolkningsKort = befolkningsKort;
  S.barnKort = barnKort;
})();
