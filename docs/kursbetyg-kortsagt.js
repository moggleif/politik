/* Kursbetygen i gymnasiet — "Kort sagt", räknat ur datafilen för det
   senaste läsåret. */
(function () {
  "use strict";

  var K = window.KIS;
  var esc = K.esc;
  var talSv = K.talSv;
  var S = window.KURSSIDA;
  var L = S.lage;

  /* De (program, kurs)-par som har ett värde läsåret, lägst först. */
  function varden(program, ar) {
    var ut = [];
    program.forEach(function (p) {
      L.data.kurser.forEach(function (k) {
        var v = S.andel(p, ar, k.id, false);
        if (v !== null && v !== undefined) ut.push({ p: p, k: k, v: v });
      });
    });
    return ut.sort(function (x, y) { return x.v - y.v; });
  }

  function lagstIGrupp(namn, ar) {
    var p = S.program(namn);
    var l = varden([p], ar)[0];
    return "På <strong>" + esc(namn.toLowerCase()) + "</strong> i kommunens skolor var " +
      esc(l.k.namn) + " den kurs där lägst andel nådde minst E läsåret " +
      esc(S.lasar(ar)) + ": <strong>" + talSv(l.v, 1) + " %</strong> av " +
      talSv(S.antal(p, ar, false), 0) + " elever, mot " +
      K.visaTal(S.andel(p, ar, l.k.id, true), 1) + " % i riket.";
  }

  function lagstProgram(ar) {
    var enskilda = L.data.program.filter(function (p) { return p.typ !== "grupp"; });
    var l = varden(enskilda, ar)[0];
    var n = S.antal(l.p, ar, false);
    return "Lägst av alla program och kurser: " + esc(l.p.namn) + " i " + esc(l.k.namn) +
      ", " + talSv(l.v, 1) + " % av " + talSv(n, 0) + " elever. Där flyttar en elev " +
      "andelen " + talSv(100 / n, 1) + " procentenheter.";
  }

  function smaProgram(ar) {
    var med = L.data.program.filter(function (p) {
      return p.typ !== "grupp" && p.varden[String(ar)];
    });
    var sma = med.filter(function (p) {
      var n = S.antal(p, ar, false);
      return n === null || n < 20;
    });
    return talSv(sma.length, 0) + " av " + talSv(med.length, 0) + " program hade färre " +
      "än 20 avgångselever läsåret " + esc(S.lasar(ar)) + ". Där flyttar en enda elev " +
      "andelen mer än fem procentenheter.";
  }

  function kortSagt() {
    var ar = S.sistaAr();
    K.visaKortSagt([lagstIGrupp("Yrkesprogram", ar),
      lagstIGrupp("Högskoleförberedande program", ar), lagstProgram(ar), smaProgram(ar)]);
  }

  S.kortSagt = kortSagt;
})();
