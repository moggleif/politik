/* Grundskolorna i årskurs 9 — "Kort sagt" och noterna. Alla grundskolor-
   filer delar läget och hjälparna genom window.SKOLSIDA. */
(function () {
  "use strict";

  var K = window.KIS;
  var talSv = K.talSv;
  var esc = K.esc;
  var S = window.SKOLSIDA;
  var L = S.lage;
  var sistaAr = S.sistaAr;
  var lasar = S.lasar;
  var punkt = S.punkt;
  var vardet = S.vardet;

  /* ---------- Kort sagt, noter och källor ---------- */

  /* Skolorna med ett värde i fältet året, högst först. En skola utan
     rad det året och ett dolt värde (färre än tio elever) står inte med. */
  function rangordnade(skolor, ar, falt) {
    return skolor.filter(function (s) { return vardet(s, ar, falt) !== null; })
      .sort(function (x, y) { return vardet(y, ar, falt) - vardet(x, ar, falt); });
  }

  /* Skolorna med exakt redovisad behörighet (inte ≈100), högst först. */
  function exaktaBehoriga(skolor, ar) {
    return rangordnade(skolor.filter(function (s) {
      var p = punkt(s, ar, "behorigYrkes");
      return p && p.mark === null;
    }), ar, "behorigYrkes");
  }

  function cirkaHundra(skolor, ar) {
    return skolor.filter(function (s) {
      var p = punkt(s, ar, "behorigYrkes");
      return p && p.mark === "ca100";
    });
  }

  /* Upphörda skolor som någon annan skola har som föregångare. */
  function kopplade(upphorda) {
    return upphorda.filter(function (s) {
      return L.data.skolor.some(function (t) {
        return t.foregangare.some(function (f) { return f.id === s.id; });
      });
    });
  }

  function punktSnitt(ar) {
    var sn = {};
    L.data.snitt.forEach(function (s) { sn[s.id] = s.varden[String(ar)]; });
    if (!sn["kommun-alla"]) return null;
    return "Skolverkets snitt för Kungsbacka läsåret " + esc(lasar(ar)) +
      ": meritvärdet var <strong>" + talSv(sn["kommun-alla"].meritvarde.v, 1) +
      "</strong> för alla skolor, <strong>" + talSv(sn["kommun-kommunala"].meritvarde.v, 1) +
      "</strong> för de kommunala och <strong>" +
      talSv(sn["kommun-fristaende"].meritvarde.v, 1) + "</strong> för de fristående. " +
      "Andelen behöriga till yrkesprogram var " +
      talSv(sn["kommun-alla"].behorigYrkes.v, 1) + "&nbsp;%, " +
      talSv(sn["kommun-kommunala"].behorigYrkes.v, 1) + "&nbsp;% respektive " +
      talSv(sn["kommun-fristaende"].behorigYrkes.v, 1) + "&nbsp;%.";
  }

  function punktMerit(nu, ar) {
    var merit = rangordnade(nu, ar, "meritvarde");
    if (!merit.length) return null;
    var lagst = merit[merit.length - 1], hogst = merit[0];
    return "Läsåret " + esc(lasar(ar)) + " hade <strong>" + nu.length +
      " skolor</strong> elever i årskurs 9. Meritvärdet låg mellan <strong>" +
      talSv(vardet(lagst, ar, "meritvarde"), 1) + "</strong> (" +
      esc(lagst.namn) + ") och <strong>" +
      talSv(vardet(hogst, ar, "meritvarde"), 1) + "</strong> (" +
      esc(hogst.namn) + ") av högst " + esc(L.data.maxMerit) + ".";
  }

  function punktBehorighet(nu, ar) {
    var exakta = exaktaBehoriga(nu, ar);
    if (!exakta.length) return null;
    var lagst = exakta[exakta.length - 1], hogst = exakta[0];
    return "Andelen behöriga till yrkesprogram var bland skolorna med exakt " +
      "redovisat tal som lägst <strong>" +
      talSv(vardet(lagst, ar, "behorigYrkes"), 1) + "&nbsp;%</strong> (" +
      esc(lagst.namn) + ") och som högst <strong>" +
      talSv(vardet(hogst, ar, "behorigYrkes"), 1) + "&nbsp;%</strong> (" +
      esc(hogst.namn) + "). " + cirkaHundra(nu, ar).length + " skolor redovisas som " +
      "&asymp;100&nbsp;%: 1&ndash;4 elever klarade inte behörigheten.";
  }

  function punktOmfattning(nu) {
    var upphorda = L.data.skolor.filter(function (s) { return !s.aktuell; });
    return "Datat omfattar <strong>" + L.data.skolor.length + " skolor</strong>: " +
      nu.length + " med årskurs 9 senaste läsåret och " + upphorda.length +
      " som inte längre har det. " + kopplade(upphorda).length + " av de senare har en " +
      "efterträdare och kopplas till den med en streckad linje.";
  }

  function kortSagt() {
    var ar = sistaAr();
    var nu = L.data.skolor.filter(function (s) { return !!s.varden[String(ar)]; });
    var punkter = [punktSnitt(ar), punktMerit(nu, ar), punktBehorighet(nu, ar),
      punktOmfattning(nu)];
    K.visaKortSagt(punkter.filter(function (p) { return p !== null; }));
  }

  function noter() {
    K.sattDataNot("not-ca100",
      "<strong>Om &rdquo;&asymp;100&nbsp;%&rdquo;:</strong> när 1&ndash;4 elever " +
      "inte klarade behörigheten skriver Skolverket inte ut något tal. Sidan " +
      "skriver &asymp;100&nbsp;% men <strong>ritar punkten som 99&nbsp;%</strong>. " +
      "Det verkliga värdet ligger under 100 och kan för en liten skola vara " +
      "klart lägre än 99.");
    var gissade = [];
    L.data.skolor.forEach(function (s) {
      s.foregangare.forEach(function (f) {
        if (!f.bekraftad) gissade.push(L.skola[f.id].namn + " → " + s.namn);
      });
    });
    K.sattDataNot("not-gissning", gissade.length
      ? "<strong>Kopplingar som inte är belagda:</strong> " + esc(gissade.join("; ")) +
        ". De är en gissning ur årtalen."
      : "");
  }

  S.kortSagt = kortSagt;
  S.rangordnade = rangordnade;
  S.exaktaBehoriga = exaktaBehoriga;
  S.kopplade = kopplade;
  S.noter = noter;
})();
