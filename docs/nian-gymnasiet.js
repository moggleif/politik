/* Från nian till gymnasiet — avsnitt 2, gymnasiet. Alla nian-filer delar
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
  var sistaMed = S.sistaMed;

  /* ---------- 2. Gymnasiet ---------- */

  function ritaGenomstromning() {
    var serie = L.data.start;
    hojd("diagram-genomstromning", 340);
    rita("diagram-genomstromning", {
      type: "line",
      data: {
        labels: serie.map(function (p) { return String(p.ar); }),
        datasets: [
          linje("Nationella program, inom 3 år",
            serie.map(function (p) { return p.examen3; }), 0, 3),
          linje("Nationella program, inom 4 år",
            serie.map(function (p) { return p.examen4; }), 1, 2),
          linje("Nationella program, inom 5 år",
            serie.map(function (p) { return p.examen5; }), 2, 2),
          linje("Hela gymnasieskolan, inom 3 år",
            serie.map(function (p) {
              return p.totalt ? p.totalt.examen3 : null;
            }), 3, 2)
        ]
      },
      options: linjeOptions("Andel med examen (%)", false,
        function (v) { return talSv(v, 1) + " %"; })
    });
  }

  function ritaPoang() {
    var serie = L.data.examen;
    hojd("diagram-poang", 340);
    rita("diagram-poang", {
      type: "line",
      data: {
        labels: serie.map(function (p) { return String(p.ar); }),
        datasets: [
          linje("Alla avgångselever",
            serie.map(function (p) { return p.betygspoang; }), 0, 3),
          linje("Bara de med examen",
            serie.map(function (p) { return p.betygspoangExamen; }), 1, 2)
        ]
      },
      options: linjeOptions("Betygspoäng (max " + L.data.poangMax + ")", false,
        function (v) { return talSv(v, 1); })
    });
  }

  function ritaExamensdiagram(serie) {
    hojd("diagram-examen", 340);
    rita("diagram-examen", {
      type: "line",
      data: {
        labels: serie.map(function (p) { return String(p.ar); }),
        datasets: [
          linje("Med gymnasieexamen",
            serie.map(function (p) { return p.andelExamen; }), 0, 3),
          linje("Med grundläggande högskolebehörighet",
            serie.map(function (p) { return p.andelGrundlBehorighet; }), 2, 2)
        ]
      },
      options: linjeOptions("Andel av avgångseleverna (%)", false,
        function (v) { return talSv(v, 1) + " %"; })
    });
  }

  function visaGymnasietext(D) {
    var s0 = D.start[0], s1 = sistaMed(D.start, "examen3");
    var e0 = D.examen[0], e1 = D.examen[D.examen.length - 1];
    el("kalla-gymnasiet").textContent =
      "Källa: Skolverket. Genomströmning för startläsåren " + s0.lasar + "–" +
      D.start[D.start.length - 1].lasar + ", avgångselever läsåren " +
      e0.lasar + "–" + e1.lasar + ".";
    el("slutsats-gymnasiet").innerHTML =
      "<p>Av dem som började ett nationellt program hösten " + esc(s0.ar) +
      " hade <strong>" + pct(s0.examen3) + "</strong> examen efter tre år. " +
      "För dem som började " + esc(s1.ar) + " var andelen <strong>" +
      pct(s1.examen3) + "</strong>. Bland avgångseleverna " + esc(e1.ar) +
      " var betygspoängen <strong>" + num(e1.betygspoang) + "</strong> av " +
      esc(D.poangMax) + " och <strong>" + pct(e1.andelExamen) +
      "</strong> fick en gymnasieexamen.</p>";
  }

  /* Ett antal i tabellen; ett år utan serien eller utan antal blir "–". */
  function antal(p) {
    return p && p.antal !== null && p.antal !== undefined ? talSv(p.antal) : "–";
  }

  /* Startseriens tre celler: nybörjare, examen inom 3 och inom 5 år. */
  function startceller(s) {
    return "<td>" + antal(s) +
      "</td><td>" + (s ? pct(s.examen3) : "–") +
      "</td><td>" + (s ? pct(s.examen5) : "–") + "</td>";
  }

  /* Avgångsseriens fyra celler. */
  function examensceller(e) {
    if (!e) return "<td>–</td><td>–</td><td>–</td><td>–</td>";
    return "<td>" + antal(e) + "</td><td>" + num(e.betygspoang) +
      "</td><td>" + pct(e.andelExamen) +
      "</td><td>" + pct(e.andelGrundlBehorighet) + "</td>";
  }

  function gymnasierad(r) {
    return "<tr><th scope=\"row\">" + esc(r.ar) + "</th>" +
      startceller(r.start) + examensceller(r.examen) + "</tr>";
  }

  function visaGymnasietabell(rader) {
    el("tabell-gymnasiet").innerHTML =
      "<thead><tr><th scope=\"col\">År</th>" +
      "<th scope=\"col\">Nybörjare (nationella program)</th>" +
      "<th scope=\"col\">Examen inom 3 år</th><th scope=\"col\">Inom 5 år</th>" +
      "<th scope=\"col\">Avgångselever</th><th scope=\"col\">Betygspoäng</th>" +
      "<th scope=\"col\">Andel med examen</th>" +
      "<th scope=\"col\">Grundl. högskolebehörighet</th></tr></thead><tbody>" +
      rader.map(gymnasierad).join("") + "</tbody>";
  }

  function ritaExamen() {
    ritaExamensdiagram(L.data.examen);
    visaGymnasietext(L.data);
    visaGymnasietabell(arsrader(L.data));
  }

  /* Ett år per rad, med den start- och avgångsserie som hör till året
     självt (inte till kullen) — tabellen under gymnasieavsnittet. */
  function arsrader(D) {
    var ar = {};
    D.start.forEach(function (p) {
      ar[p.ar] = ar[p.ar] || { ar: p.ar }; ar[p.ar].start = p;
    });
    D.examen.forEach(function (p) {
      ar[p.ar] = ar[p.ar] || { ar: p.ar }; ar[p.ar].examen = p;
    });
    return Object.keys(ar).map(Number).sort(function (a, b) { return a - b; })
      .map(function (a) { return ar[a]; });
  }

  S.ritaGenomstromning = ritaGenomstromning;
  S.ritaPoang = ritaPoang;
  S.ritaExamen = ritaExamen;
  S.arsrader = arsrader;
  S.gymnasierad = gymnasierad;
})();
