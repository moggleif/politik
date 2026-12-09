/* Kohortframskrivningen på 16–19-årssidan — alla kohortårgångar i en
   egen bild. Kommunens prognoser ligger i sitt eget spagettidiagram: två
   linjeknippen med var sin ramp i samma diagram går inte att skilja åt,
   hur bra färgerna än är valda. Alla kohort-filer delar hjälparna genom
   window.KOHORTSIDA. */
(function () {
  "use strict";

  var K = window.KIS;
  var FARG = K.FARG;
  var el = K.el;
  var talSv = K.talSv;
  var esc = K.esc;
  var S = window.KOHORTSIDA;
  var ENHET = S.ENHET;
  var arsintervall = S.arsintervall;
  var arsserie = S.arsserie;
  var linjeSkalor = S.linjeSkalor;
  var talEllerStreck = S.talEllerStreck;

  /* Från den första årgångens basår till den sista årgångens sista år. */
  function argangsAr(argangar) {
    return arsintervall(
      Math.min.apply(null, argangar.map(function (a) { return a.basAr; })),
      Math.max.apply(null, argangar.map(function (a) { return a.sistaAr; })));
  }

  function argangsSerier(data, argangar, ar) {
    var dataset = argangar.map(function (arg, i) {
      return {
        label: "Framskrivning från " + arg.basAr,
        data: arsserie(arg.framskrivning, ar),
        borderColor: K.rampFargOrange(i, argangar.length),
        backgroundColor: K.rampFargOrange(i, argangar.length),
        borderWidth: 2,
        pointRadius: 0,
        pointHoverRadius: 5,
        spanGaps: false,
        tension: 0.1
      };
    });
    dataset.push(K.utfallDataset(data, ar));
    return dataset;
  }

  /* Sammanfatta rampen till sina ändpunkter, som i
     prognosdiagrammet – tolv poster ryms inte. */
  function argangsForklaring(argangar) {
    return {
      display: true,
      labels: {
        generateLabels: function () {
          var n = argangar.length;
          return [
            { text: "Faktiskt utfall (SCB)", strokeStyle: FARG.ink,
              fillStyle: FARG.ink, lineWidth: 3 },
            { text: "Äldsta framskrivningen (" + argangar[0].basAr + ")",
              strokeStyle: K.rampFargOrange(0, n),
              fillStyle: K.rampFargOrange(0, n), lineWidth: 2 },
            { text: "Senaste framskrivningen (" + argangar[n - 1].basAr + ")",
              strokeStyle: K.rampFargOrange(n - 1, n),
              fillStyle: K.rampFargOrange(n - 1, n), lineWidth: 2 }
          ];
        }
      }
    };
  }

  function argangsPekruta() {
    return {
      callbacks: {
        title: function (it) { return "År " + it[0].label; },
        label: function (it) {
          return it.dataset.label + ": " + talSv(it.parsed.y) + " " + ENHET;
        }
      }
    };
  }

  function ritaArgangar(data, argangar, ar) {
    var ctx = el("diagram-kohortalla");
    ctx.parentElement.style.height = "440px";
    var chart = new Chart(ctx, {
      type: "line",
      data: { labels: ar.map(String), datasets: argangsSerier(data, argangar, ar) },
      options: {
        maintainAspectRatio: false,
        responsive: true,
        interaction: { mode: "nearest", intersect: false },
        plugins: { legend: argangsForklaring(argangar), tooltip: argangsPekruta() },
        scales: linjeSkalor()
      }
    });
    K.aktiveraToning(chart, false);
  }

  /* Den träffsäkraste årgången och den som gått att pröva längst, bland
     dem som har ett fel att mäta; null när ingen har det. */
  function bastOchLangst(argangar) {
    var med = argangar.filter(function (arg) { return arg.medelAbsPct !== null; });
    if (!med.length) return null;
    return {
      bast: med.reduce(function (x, y) {
        return y.medelAbsPct < x.medelAbsPct ? y : x;
      }),
      langst: med.reduce(function (x, y) {
        return (y.maxAvstand || 0) > (x.maxAvstand || 0) ? y : x;
      })
    };
  }

  function argangarnasFel(argangar) {
    var b = bastOchLangst(argangar);
    if (!b) return "";
    return "<p><strong>" + argangar.length + "</strong> årgångar, en per " +
      "årsskifte från " + esc(argangar[0].basAr) + " till " +
      esc(argangar[argangar.length - 1].basAr) + ". Den äldsta (" +
      esc(b.langst.basAr) + ") går att pröva " + esc(b.langst.maxAvstand) + " år framåt " +
      "och har då missat med i snitt " + talSv(b.langst.medelAbsPct, 1) +
      " %; " + esc(b.bast.basAr) + " års årgång är den träffsäkraste så här långt (" +
      talSv(b.bast.medelAbsPct, 1) + " %).</p>";
  }

  /* Vad bilden faktiskt visar: årgångarna ligger på rad under varandra,
     eftersom var och en saknar den nettoförändring i kohorterna som hann
     ske efter dess basår. */
  var PA_RAD = "<p>Linjerna ligger på rad under varandra: varje årgång saknar " +
    "det som hann hända med kohorterna efter dess basår. Avståndet mellan " +
    "två årgångar är därför inte modellfel utan den nettoförändring " +
    "framskrivningen utelämnar – flyttning, dödlighet och ändringar i " +
    "folkbokföringen tillsammans, i de proportioner datat inte visar. Ju " +
    "längre höger i diagrammet, desto mer hinner samlas.</p>";

  function argangsTabell(data, argangar, ar) {
    return "<caption>Faktiskt utfall och samtliga kohortframskrivningar, " +
      "antal " + ENHET + ".</caption><thead><tr><th scope=\"col\">År</th>" +
      "<th scope=\"col\">Utfall (SCB)</th>" +
      argangar.map(function (arg) {
        return "<th scope=\"col\">Från " + esc(arg.basAr) + "</th>";
      }).join("") + "</tr></thead><tbody>" +
      ar.map(function (y) {
        return "<tr><th scope=\"row\">" + y + "</th><td>" +
          talEllerStreck(data.utfall[String(y)]) + "</td>" +
          argangar.map(function (arg) {
            return "<td>" + talEllerStreck(arg.framskrivning[String(y)]) + "</td>";
          }).join("") + "</tr>";
      }).join("") + "</tbody>";
  }

  function initKohortAlla(data) {
    if (!data.kohort || !el("diagram-kohortalla")) return;
    var argangar = data.kohort.argangar || [];
    if (argangar.length < 2) return;
    var ar = argangsAr(argangar);
    ritaArgangar(data, argangar, ar);
    el("kalla-kohortalla").textContent =
      "Varje orange linje är dagens åldersklasser ett visst år, framskrivna " +
      "ett år i taget. Årgångarna börjar " + argangar[0].basAr + " – det är " +
      "folkmängden kommunens första prognos hade att utgå från. Peka på en " +
      "linje så tonas de övriga ned.";
    el("slutsats-kohortalla").innerHTML = argangarnasFel(argangar) + PA_RAD;
    el("tabell-kohortalla").innerHTML = argangsTabell(data, argangar, ar);
    el("sektion-kohortalla").hidden = false;
  }

  S.argangsAr = argangsAr;
  S.bastOchLangst = bastOchLangst;
  S.initKohortAlla = initKohortAlla;
})();
