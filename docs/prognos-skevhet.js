/* Prognoskollen — sektion 2b, systematisk skevhet. Alla prognos-filer
   delar läget och hjälparna genom window.PROGNOSSIDA. */
(function () {
  "use strict";

  var K = window.KIS;
  var FARG = K.FARG;
  var el = K.el;
  var esc = K.esc;
  var talSv = K.talSv;
  var S = window.PROGNOSSIDA;
  var avstandsetikett = S.avstandsetikett;
  var avstandsaxel = S.avstandsaxel;
  var harEttAr = S.harEttAr;

  /* ---------- Sektion 2b: Systematisk skevhet ---------- */

  function skevhetPekruta(rader) {
    return {
      callbacks: {
        label: function (it) {
          var r = rader[it.dataIndex];
          return [
            "Genomsnittligt fel med riktning: " + K.medTecken(r.medelPct, 1) + " %",
            r.antalOver + " av " + r.antal + " prognoser låg för högt"
          ];
        }
      }
    };
  }

  function riktningsaxel() {
    return {
      title: { display: true, text: "Genomsnittligt fel, med riktning", color: FARG.muted },
      grid: { color: FARG.grid },
      border: { color: FARG.baseline },
      ticks: {
        callback: function (v) { return K.medTecken(v, 1) + " %"; }
      }
    };
  }

  function ritaSkevhetsdiagram(rader) {
    var ctx = el("diagram-skevhet");
    ctx.parentElement.style.height = "340px";
    new Chart(ctx, {
      type: "bar",
      data: {
        labels: rader.map(avstandsetikett),
        datasets: [{
          data: rader.map(function (r) { return r.medelPct; }),
          backgroundColor: rader.map(function (r) {
            return r.medelPct >= 0 ? FARG.rod : FARG.bla;
          }),
          borderRadius: 4,
          borderSkipped: "start",
          maxBarThickness: 24
        }]
      },
      options: {
        maintainAspectRatio: false,
        responsive: true,
        plugins: { legend: { display: false }, tooltip: skevhetPekruta(rader) },
        scales: { x: avstandsaxel(), y: riktningsaxel() }
      }
    });
  }

  /* Åt vilket håll de flesta jämförelserna ligger. Tröskeln är en
     läshjälp för att avgöra om obalansen är värd att kommentera – inte
     ett statistiskt test. Se brasklappen i texten. */
  function obalans(sk) {
    var over = sk.antalOver, under = sk.antal - over;
    return {
      dominans: Math.max(over, under),
      hall: over >= under ? "för högt" : "för lågt",
      tydlig: Math.max(over, under) >= Math.ceil(sk.antal * 0.75)
    };
  }

  function obalansText(sk) {
    var o = obalans(sk);
    return "<p><strong>" + o.dominans + " av " + esc(sk.antal) + "</strong> jämförelser " +
      "ligger " + o.hall + ".</p>" +
      "<p>Genomsnittet över alla jämförelser är <strong>" +
      K.medTecken(sk.medelPct, 1) + " %</strong>.</p>" +
      (o.tydlig
        ? "<p>Övervikten åt ett håll är alltså tydlig i materialet. " +
          "Hur mycket den säger går däremot inte att avgöra härifrån: " +
          "jämförelserna är inte oberoende av varandra. Samma utfallsår ingår " +
          "i flera prognosårgångar, och alla prognoshorisonter är " +
          "sammanräknade. Läs siffran som en beskrivning av det här " +
          "materialet, inte som ett fastställt systematiskt fel.</p>"
        : "<p>Felen fördelar sig åt båda håll utan någon tydlig övervikt. " +
          "Notera att jämförelserna inte är oberoende: samma utfallsår ingår " +
          "i flera prognosårgångar, och alla prognoshorisonter är " +
          "sammanräknade.</p>");
  }

  function argangarDar(arg, villkor) {
    return esc(arg.filter(villkor).map(function (r) { return r.prognosAr; }).join(", "));
  }

  /* Har skevheten bytt riktning över tid? Det är ett annat fel än en
     konstant lutning, och kräver en annan åtgärd. */
  function riktningsbyte(sk, arg) {
    if (!sk.bytterRiktning || arg.length < 2) return "";
    return "<p><strong>Riktningen skiljer sig mellan årgångar.</strong> " +
      "Prognoserna från " +
      argangarDar(arg, function (r) { return r.medelPct < 0; }) +
      " låg i genomsnitt för lågt, medan de från " +
      argangarDar(arg, function (r) { return r.medelPct > 0; }) +
      " låg för högt. Vad skillnaden beror på går inte att avgöra ur de " +
      "här siffrorna. Den kan spegla något i modellen, men lika gärna att " +
      "åren i sig varit olika svåra att förutsäga &ndash; och med så få " +
      "årgångar kan enstaka teckenbyten vara slumpmässiga.</p>";
  }

  /* Har modellen blivit bättre? Bara samma horisont går att jämföra
     mellan årgångar – en gammal årgång har prövats många år framåt, en
     ny bara på kort sikt. Serien redovisas som den är: att ställa den
     senaste årgången mot den sämsta någonsin vore inget mått på
     utveckling över tid, för nästan vilket värde som helst slår ett
     rekordfel. */
  function blivitBattre(arg) {
    var ett = arg.filter(harEttAr);
    if (ett.length < 4) return "";
    var absfel = ett.map(function (r) { return Math.abs(r.ettArPct); });
    var senast = ett[ett.length - 1];
    return "<p><strong>Har det blivit bättre?</strong> Frågan kräver att " +
      "årgångarna jämförs på samma sikt &ndash; en gammal prognos har " +
      "hunnit prövas många år framåt, en ny bara på kort sikt. Mätt " +
      "<em>ett år framåt</em> har felet i de " + esc(ett.length) +
      " årgångar som går att mäta legat mellan " +
      talSv(Math.min.apply(null, absfel), 1) + " och " +
      talSv(Math.max.apply(null, absfel), 1) + " procent, och den senaste mätbara (" +
      esc(senast.prognosAr) + ") hamnade på " + K.medTecken(senast.ettArPct, 1) + " %" +
      ". Värdena hoppar upp och ned mellan årgångarna. Så få mätpunkter " +
      "räcker inte för att avgöra om prognoserna blivit bättre eller " +
      "sämre över tid &ndash; hela serien står i tabellen nedan.</p>";
  }

  function avstandsrader(rader) {
    return "<thead><tr><th scope=\"col\">Kalenderår före målåret</th>" +
      "<th scope=\"col\">Genomsnittligt fel med riktning</th>" +
      "<th scope=\"col\">Antal för höga</th>" +
      "<th scope=\"col\">Antal prognosvärden</th></tr></thead><tbody>" +
      rader.map(function (r) {
        return "<tr><td>" + avstandsetikett(r) +
          "</td><td>" + K.medTecken(r.medelPct, 1) +
          " %</td><td>" + esc(r.antalOver) + "</td><td>" + esc(r.antal) + "</td></tr>";
      }).join("") + "</tbody>";
  }

  function argangsrader(arg) {
    if (!arg.length) return "";
    return "<thead><tr><th scope=\"col\">Prognos gjord år</th>" +
      "<th scope=\"col\">Fel ett år framåt</th>" +
      "<th scope=\"col\">Genomsnitt, alla år</th>" +
      "<th scope=\"col\">Prövad t.o.m.</th></tr></thead><tbody>" +
      arg.map(function (r) {
        return "<tr><td>" + esc(r.prognosAr) + "</td><td>" +
          (harEttAr(r) ? K.medTecken(r.ettArPct, 1) + " %" : "–") + "</td><td>" +
          K.medTecken(r.medelPct, 1) +
          " %</td><td>" + (r.maxAvstand === 0 ? "samma år" : esc(r.maxAvstand) + " år framåt") +
          "</td></tr>";
      }).join("") + "</tbody>";
  }

  function initSkevhet(data) {
    var sk = data.skevhet, rader = data.perAvstand;
    if (!sk || !rader || !rader.length) return;
    var arg = data.perArgang || [];
    ritaSkevhetsdiagram(rader);
    el("kalla-skevhet").textContent =
      "Staplar över nollstrecket = prognosen låg för högt, under = för lågt. " +
      "Slumpmässiga fel skulle ge staplar på båda sidor, nära noll.";
    el("slutsats-skevhet").innerHTML = obalansText(sk) + riktningsbyte(sk, arg) +
      blivitBattre(arg) + "<p>Fördelningen bygger på " + esc(sk.antal) + " jämförelser.</p>";
    el("tabell-skevhet").innerHTML =
      "<caption>Genomsnittligt fel med riktning, per antal år i förväg. " +
      "Plus betyder att prognosen låg för högt.</caption>" +
      avstandsrader(rader) + argangsrader(arg);
    el("sektion-skevhet").hidden = false;
  }

  S.obalans = obalans;
  S.initSkevhet = initSkevhet;
})();
