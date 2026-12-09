/* Från nian till gymnasiet — avsnitt 4, pendlingen. Alla nian-filer delar
   läget och hjälparna genom window.NIANSIDA. */
(function () {
  "use strict";

  var K = window.KIS;
  var el = K.el;
  var talSv = K.talSv;
  var esc = K.esc;
  var rita = K.rita;
  var S = window.NIANSIDA;
  var L = S.lage;
  var pct = S.pct;
  var num = S.num;
  var linjeOptions = S.linjeOptions;
  var linje = S.linje;
  var hojd = S.hojd;

  /* ---------- 4. Pendlingen ---------- */

  /* Urvalet: läsåren som har gymnasiets pendlingstal. Ett läsår utan dem
     står inte med alls. Ett tal som saknas (prickat i källan) eller ett
     läsår utan grundskolans tal blir null, en lucka i kurvan, aldrig noll. */
  function pendlingsurval(pendling) {
    var serie = pendling.filter(function (p) { return p.gymnasiet; });
    function gymnasiet(falt) {
      return serie.map(function (p) {
        var v = p.gymnasiet[falt];
        return v === undefined ? null : v;
      });
    }
    return {
      serie: serie,
      etiketter: serie.map(function (p) { return p.lasar; }),
      folkbokforda: gymnasiet("folkbokforda"),
      studerarHar: gymnasiet("studerarHar"),
      inpendling: gymnasiet("inpendling"),
      utpendling: gymnasiet("utpendling"),
      andelUt: gymnasiet("andelUt"),
      andelUtGrundskolan: serie.map(function (p) {
        return p.grundskolan ? p.grundskolan.andelUt : null;
      })
    };
  }

  function ritaElever(U) {
    hojd("diagram-pendling", 340);
    rita("diagram-pendling", {
      type: "line",
      data: {
        labels: U.etiketter,
        datasets: [
          linje("Folkbokförda i Kungsbacka", U.folkbokforda, 0, 3),
          linje("Studerar i Kungsbacka", U.studerarHar, 1, 3),
          linje("Pendlar in från annan kommun", U.inpendling, 2, 2),
          linje("Pendlar ut till annan kommun", U.utpendling, 3, 2)
        ]
      },
      options: linjeOptions("Antal elever", true,
        function (v) { return talSv(v) + " elever"; })
    });
  }

  function ritaUtpendling(U) {
    hojd("diagram-utpendling", 340);
    rita("diagram-utpendling", {
      type: "line",
      data: {
        labels: U.etiketter,
        datasets: [
          linje("Gymnasiet", U.andelUt, 0, 3),
          linje("Grundskolan", U.andelUtGrundskolan, 2, 2)
        ]
      },
      options: linjeOptions("Andel som läser i annan kommun (%)", true,
        function (v) { return talSv(v, 1) + " %"; })
    });
  }

  /* Läsåret med störst (eller minst) värde i ett av gymnasiets fält. */
  function ytterst(serie, falt, storst) {
    return serie.reduce(function (a, b) {
      return (storst ? b.gymnasiet[falt] > a.gymnasiet[falt]
                     : b.gymnasiet[falt] < a.gymnasiet[falt]) ? b : a;
    });
  }

  function senasteStycket(s) {
    return "<p>Läsåret " + esc(s.lasar) + " var <strong>" +
      num(s.gymnasiet.folkbokforda, 0) + "</strong> gymnasieelever " +
      "folkbokförda i Kungsbacka. Av dem läste <strong>" +
      num(s.gymnasiet.utpendling, 0) + "</strong> (" + pct(s.gymnasiet.andelUt) +
      ") i en annan kommun. Samtidigt kom <strong>" +
      num(s.gymnasiet.inpendling, 0) + "</strong> av eleverna i kommunens " +
      "gymnasieskolor utifrån &ndash; " + pct(s.gymnasiet.andelInAvEleverna) +
      " av alla som läser här. Inpendling minus utpendling ger " +
      K.medTecken(s.gymnasiet.netto) + " elever.</p>";
  }

  function grundskolestycket(s) {
    return "<p>Samma läsår läste " + pct(s.grundskolan.andelUt) + " av kommunens " +
      "grundskoleelever i en annan kommun, mot " + pct(s.gymnasiet.andelUt) +
      " av gymnasieeleverna. Uppgifterna avser folkbokförda elever i " +
      "Kungsbacka; sidans övriga mått avser i stället skolor som ligger i " +
      "kommunen.</p>";
  }

  function periodstycket(serie) {
    var f = serie[0], s = serie[serie.length - 1];
    var mestIn = ytterst(serie, "inpendling", true);
    var bastNetto = ytterst(serie, "netto", true);
    var minAndel = ytterst(serie, "andelUt", false);
    var maxAndel = ytterst(serie, "andelUt", true);
    return "<p>Över läsåren " + esc(f.lasar) + "&ndash;" + esc(s.lasar) +
      " ligger andelen utpendlare på gymnasiet mellan " +
      pct(minAndel.gymnasiet.andelUt) + " (" + esc(minAndel.lasar) + ") och " +
      pct(maxAndel.gymnasiet.andelUt) + " (" + esc(maxAndel.lasar) +
      "). Inpendlingens högsta värde är " +
      num(mestIn.gymnasiet.inpendling, 0) + " elever (" + esc(mestIn.lasar) +
      "), mot " + num(s.gymnasiet.inpendling, 0) + " läsåret " + esc(s.lasar) +
      ". Nettots högsta värde är " + K.medTecken(bastNetto.gymnasiet.netto) +
      " elever (" + esc(bastNetto.lasar) + "), mot " +
      num(s.gymnasiet.netto, 0) + " sista läsåret.</p>";
  }

  function visaPendlingstext(serie) {
    var f = serie[0], s = serie[serie.length - 1];
    el("kalla-pendling").textContent =
      "Källa: Skolverket, pendling mellan hem- och skolkommun, läsåren " +
      f.lasar + "–" + s.lasar + ". Elevantalen är avrundade till närmaste " +
      "tiotal av Skolverket.";
    K.sattDataNot("not-pendling",
      "Rapporten säger <strong>hur många</strong> som pendlar, inte " +
      "<strong>vart</strong> eller <strong>varifrån</strong>. Vilka kommuner " +
      "eleverna rör sig mellan går inte att läsa ur den här statistiken.");
    el("slutsats-pendling").innerHTML =
      senasteStycket(s) + grundskolestycket(s) + periodstycket(serie);
    el("grav-vidare").innerHTML =
      "<strong>Urvalet är skolkommun.</strong> De tre mätpunkterna ovanför " +
      "redovisar skolor som ligger i Kungsbacka, inte kommunens folkbokförda " +
      "elever. Att i stället följa de folkbokförda eleverna genom gymnasiet " +
      "kräver en källa som redovisar hemkommun mot skolkommun; " +
      "pendlingsrapporten redovisar bara summorna per läsår.";
  }

  /* En tabellrad. Ett prickat tal skrivs "..", ett läsår utan
     grundskolans tal "–". */
  function pendlingsrad(p) {
    var g = p.gymnasiet, b = p.grundskolan;
    return "<tr><th scope=\"row\">" + esc(p.lasar) + "</th><td>" +
      num(g.folkbokforda, 0) + "</td><td>" + num(g.studerarHar, 0) +
      "</td><td>" + num(g.inpendling, 0) + "</td><td>" +
      num(g.utpendling, 0) + "</td><td>" + pct(g.andelUt) + "</td><td>" +
      (b ? pct(b.andelUt) : "–") + "</td></tr>";
  }

  function visaPendlingstabell(serie) {
    el("tabell-pendling").innerHTML =
      "<thead><tr><th scope=\"col\">Läsår</th>" +
      "<th scope=\"col\">Folkbokförda</th><th scope=\"col\">Studerar här</th>" +
      "<th scope=\"col\">Inpendling</th><th scope=\"col\">Utpendling</th>" +
      "<th scope=\"col\">Andel ut, gymnasiet</th>" +
      "<th scope=\"col\">Andel ut, grundskolan</th></tr></thead><tbody>" +
      serie.map(pendlingsrad).join("") + "</tbody>";
  }

  function ritaPendling() {
    var U = pendlingsurval(L.data.pendling);
    ritaElever(U);
    ritaUtpendling(U);
    visaPendlingstext(U.serie);
    visaPendlingstabell(U.serie);
  }

  S.pendlingsurval = pendlingsurval;
  S.pendlingsrad = pendlingsrad;
  S.ritaPendling = ritaPendling;
})();
