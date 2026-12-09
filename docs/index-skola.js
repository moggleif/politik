/* Startsidan — korten om gymnasiet, grundskolans ämnesbetyg och vägen
   från nian till gymnasiet. Alla index-filer delar funktionerna genom
   window.STARTSIDA. */
(function () {
  "use strict";

  var K = window.KIS;
  var talSv = K.talSv;
  var esc = K.esc;
  var S = window.STARTSIDA;
  var rad = S.rad;
  var sistaMed = S.sistaMed;

  /* ---------- Gymnasiet ---------- */

  /* Platserna nämnden beslutat om: ett beslut, inte ett utfall, och
     därför en egen rad med sin egen period. */
  function platsKort(data) {
    if (!data || !data.ar || !data.ar.length) return null;
    function lasar(ar) { return ar + "/" + (Number(ar) + 1); }
    return { rader: [], texter: { "undertext-platser":
      "Nämndens utbudsbeslut, läsåren " + lasar(data.ar[0]) + "–" +
      lasar(data.ar[data.ar.length - 1]) + "." } };
  }

  function meritRader(merit) {
    if (!merit || !merit.program || !merit.program.length) return [];
    var namn = {};
    merit.program.forEach(function (p) { namn[p.namn] = true; });
    var rader = [rad("Program vid antagningen", Object.keys(namn).length + " (" +
      esc(merit.ar[0]) + "–" + esc(merit.ar[merit.ar.length - 1]) + ")")];
    var sm = sistaMed(merit.sammanfattning, "medel");
    if (sm) {
      rader.push(rad("Medelmeritvärde " + esc(sm.ar) + ", ovägt snitt över utbildningarna",
        talSv(sm.medel, 1) + " av 340"));
    }
    return rader;
  }

  /* Sammanfattningen räknar på nationella program vid Aranäs och Elof
     Lindälv – inte kommunens alla gymnasieelever. */
  function slutRader(slut) {
    if (!slut || !slut.sammanfattning || !slut.sammanfattning.length) return [];
    var examen = sistaMed(slut.sammanfattning, "andelExamen");
    var poang = sistaMed(slut.sammanfattning, "betygspoang");
    return [
      rad("Slutbetyg", slut.ar.length + " läsår (" +
        esc(slut.ar[0]) + "–" + esc(slut.ar[slut.ar.length - 1]) + ")"),
      examen ? rad("Andel med examen " + esc(examen.ar) + ", de två skolorna",
        talSv(examen.andelExamen, 1) + " % av " + talSv(examen.antal) + " elever") : null,
      poang ? rad("Betygspoäng " + esc(poang.ar) + ", nationella program på de två skolorna",
        talSv(poang.betygspoang, 1) + " av 20") : null
    ].filter(function (r) { return r !== null; });
  }

  /* Kullarna med både antagning och examen: { kullar, program }. */
  function kompletta(kull) {
    var kan = kull && kull.program
      ? kull.program.filter(function (p) { return p.antalKompletta > 0; }) : [];
    return { kullar: kan.reduce(function (n, p) { return n + p.antalKompletta; }, 0),
      program: kan.length };
  }

  function gymnasieTexter(merit, slut, k) {
    var texter = {};
    if (k.kullar) {
      texter["undertext-kull"] = "Antagningen år X mot examen år X + 3, " + k.kullar +
        " jämförbara kullar (grupper, inte samma individer).";
    }
    if (merit && merit.ar) {
      texter["undertext-meritvarden"] = "Aranäsgymnasiet och Elof Lindälvs gymnasium, " +
        "slutantagningen " + merit.ar[0] + "–" + merit.ar[merit.ar.length - 1] + ".";
    }
    if (slut && slut.ar && slut.skolor) {
      texter["undertext-slutbetyg"] =
        slut.skolor.map(function (s) { return s.namn; }).join(" och ") +
        ", avgångseleverna " + slut.ar[0] + "–" + slut.ar[slut.ar.length - 1] + ".";
    }
    return texter;
  }

  function gymnasieKort(merit, slut, kull) {
    var k = kompletta(kull);
    var rader = meritRader(merit).concat(slutRader(slut));
    if (k.kullar) {
      rader.push(rad("Kullar med både antagning och examen",
        esc(k.kullar) + " på " + k.program + " program"));
    }
    return { rader: rader, texter: gymnasieTexter(merit, slut, k) };
  }

  /* ---------- Grundskolan ---------- */

  /* Sammanfattningens snitt räknas över de ämnen som redovisas alla
     läsår (karnamnen), inte över samtliga ämnen. */
  function amnesKort(data) {
    if (!data || !data.sammanfattning || !data.sammanfattning.length) return null;
    var sista = data.sammanfattning[data.sammanfattning.length - 1];
    var forsta = data.sammanfattning[0];
    var redovisade = data.amnen.filter(function (a) { return a.redovisas; });
    var antalKarnamnen = data.karnamnen ? data.karnamnen.length : null;
    return { rader: [
      rad("Ämnen som redovisas", redovisade.length + " (" +
        esc(forsta.lasar) + "–" + esc(sista.lasar) + ")"),
      rad("Betygspoäng " + esc(sista.lasar) + ", ovägt snitt över de " +
        esc(antalKarnamnen) + " ämnen som följs alla läsår",
        talSv(sista.betygspoang, 1) + " av " + esc(data.maxPoang)),
      rad("Andel med godkänt " + esc(sista.lasar) + ", snitt över samma ämnen",
        talSv(sista.andelAE, 1) + " %")
    ], texter: { "undertext-amnesbetyg": "Hela kommunen, " + data.ar.length +
      " läsår (" + forsta.lasar + "–" + sista.lasar + ")." } };
  }

  /* ---------- Från nian till gymnasiet ---------- */

  function nianRader(data) {
    var n = data.nian[data.nian.length - 1];
    var s = sistaMed(data.start, "examen3");
    var e = data.examen.length ? data.examen[data.examen.length - 1] : null;
    var p = data.pendling.length ? data.pendling[data.pendling.length - 1].gymnasiet : null;
    return [
      rad("Behöriga till yrkesprogram i nian " + esc(n.lasar),
        talSv(n.andelBehorigYrkes, 1) + " %"),
      s ? rad("Examen inom 3 år, började " + esc(s.ar), talSv(s.examen3, 1) + " %") : null,
      e && e.betygspoang !== null ? rad("Betygspoäng vid examen " + esc(e.ar),
        talSv(e.betygspoang, 1) + " av " + esc(data.poangMax)) : null,
      p ? rad("Läser gymnasiet i en annan kommun",
        talSv(p.andelUt, 1) + " % av de folkbokförda gymnasieeleverna") : null
    ].filter(function (r) { return r !== null; });
  }

  function nianKort(data) {
    if (!data || !data.nian || !data.nian.length) return null;
    var hela = data.kullar.filter(function (k) {
      return k.start.status === "ok" && k.examen.status === "ok";
    });
    return { rader: nianRader(data), texter: { "undertext-nian": hela.length
      ? hela.length + " årskullar har alla tre mätpunkterna: de som gick ut " +
        "nian " + hela[0].ar + "–" + hela[hela.length - 1].ar + "."
      : "Slutbetyget i nian, genomströmningen och avgångsbetygen." } };
  }

  S.platsKort = platsKort;
  S.gymnasieKort = gymnasieKort;
  S.amnesKort = amnesKort;
  S.nianKort = nianKort;
})();
