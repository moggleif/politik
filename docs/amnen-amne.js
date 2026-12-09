/* Slutbetyg per ämne i årskurs 9 — avsnitt 2, ett ämne över tid. Alla
   amnen-filer delar läget och hjälparna genom window.AMNESSIDA. */
(function () {
  "use strict";

  var K = window.KIS;
  var FARG = K.FARG;
  var el = K.el;
  var talSv = K.talSv;
  var esc = K.esc;
  var S = window.AMNESSIDA;
  var L = S.lage;
  var LGR22 = S.LGR22;
  var lasar = S.lasar;
  var cell = S.cell;
  var redovisade = S.redovisade;
  var basOptions = S.basOptions;
  var hittaAmne = S.hittaAmne;
  var prickat = S.prickat;
  var andelText = S.andelText;

  /* ---------- 2. Ett ämne över tid ---------- */

  function fyllValjare() {
    var v = el("amne-valjare");
    v.innerHTML = redovisade().map(function (a) {
      return '<option value="' + esc(a.namn) + '">' + esc(a.namn) + "</option>";
    }).join("");
    /* Matematik som förval om det finns — annars första ämnet. */
    if (hittaAmne("Matematik")) v.value = "Matematik";
  }

  /* En linje i ämnesdiagrammet: D har etikett, varden, farg, och
     valfritt streck och bredd. */
  function amneslinje(D) {
    return {
      label: D.etikett, data: D.varden,
      borderColor: D.farg, backgroundColor: D.farg,
      borderWidth: D.bredd || 2, borderDash: D.streck || [],
      pointRadius: 0, pointHoverRadius: 5,
      pointBorderColor: FARG.surface, pointBorderWidth: 2,
      spanGaps: false, tension: 0.1
    };
  }

  /* Ämnets tre serier: alla elever, flickor och pojkar. Ett prickat år
     (färre än tio elever) blir null, en lucka. */
  function amnesserier(a, ar) {
    function serie(falt) { return ar.map(function (y) { return cell(a, y, falt); }); }
    return { poang: serie("betygspoang"), flickor: serie("betygspoangFlickor"),
      pojkar: serie("betygspoangPojkar"), andelAE: serie("andelAE") };
  }

  var amneEtikett = function (it) {
    return it.dataset.label + ": " + talSv(it.parsed.y, 1);
  };

  function ritaAmnesdiagram(ar, serier) {
    var ctx = el("diagram-amne");
    ctx.parentElement.style.height = "380px";
    var opt = basOptions("Betygspoäng (max " + L.data.maxPoang + ")", amneEtikett);
    opt.plugins.legend.display = true;
    opt.scales.y.beginAtZero = false;
    opt.scales.x.ticks.autoSkip = true;
    if (L.amneChart) L.amneChart.destroy();
    L.amneChart = new Chart(ctx, {
      type: "line",
      plugins: [K.regimmarkering(LGR22)],
      data: {
        labels: ar.map(String),
        datasets: [
          amneslinje({ etikett: "Alla elever", varden: serier.poang, farg: K.PALETT[0],
            streck: [], bredd: 3 }),
          amneslinje({ etikett: "Flickor", varden: serier.flickor, farg: K.PALETT[1],
            streck: [7, 4] }),
          amneslinje({ etikett: "Pojkar", varden: serier.pojkar, farg: K.PALETT[2],
            streck: [2, 3] })
        ]
      },
      options: opt
    });
  }

  function amnesslutsats(a, antalAr) {
    var namn = a.namn;
    if (a.forandring === null) {
      return "<p>" + esc(namn) + " har betygspoäng redovisad " + esc(a.arMedPoang) +
        " av " + antalAr + " läsår. Förändringen mellan första och sista " +
        "läsåret räknas därför inte ut.</p>";
    }
    var riktning = K.riktning(a.forandring, 1,
      { upp: "stigit", ner: "sjunkit", noll: "legat stilla" });
    return "<p>I " + esc(namn.toLowerCase()) + " har betygspoängen <strong>" + riktning +
      "</strong> från " + talSv(a.forsta, 1) + " (" + esc(lasar(a.forstaAr)) + ") till " +
      talSv(a.sista, 1) + " (" + esc(lasar(a.sistaAr)) + ") &ndash; en förändring på <strong>" +
      K.medTecken(a.forandring, 1) + "</strong> poäng.</p>";
  }

  /* Dubbelprickade år ska synas, inte tigas ihjäl. */
  function prickadeArNot(namn, ar, poang) {
    var dolda = ar.filter(function (y, i) { return poang[i] === null; });
    if (!dolda.length) return "";
    return "Läsåren " + esc(dolda.map(lasar).join(", ")) + " redovisas inte för " +
      esc(namn.toLowerCase()) + ": uppgiften bygger på färre än tio elever.";
  }

  function visaAmnestabell(ar, serier) {
    el("tabell-amne").innerHTML =
      "<thead><tr><th scope=\"col\">Läsår</th><th scope=\"col\">Alla</th>" +
      "<th scope=\"col\">Flickor</th><th scope=\"col\">Pojkar</th>" +
      "<th scope=\"col\">Andel med A&ndash;E</th></tr></thead><tbody>" +
      ar.map(function (y, i) {
        return "<tr><th scope=\"row\">" + esc(lasar(y)) + "</th><td>" +
          prickat(serier.poang[i], 1) + "</td><td>" + prickat(serier.flickor[i], 1) +
          "</td><td>" + prickat(serier.pojkar[i], 1) + "</td><td>" +
          andelText(serier.andelAE[i]) + "</td></tr>";
      }).join("") + "</tbody>";
  }

  function ritaAmne() {
    var a = hittaAmne(el("amne-valjare").value);
    if (!a) return;
    var ar = L.data.ar;
    var serier = amnesserier(a, ar);
    ritaAmnesdiagram(ar, serier);
    el("kalla-amne").textContent =
      "Källa: Skolverket. Ämne: " + a.namn + ", läsåren " +
      lasar(ar[0]) + "–" + lasar(ar[ar.length - 1]) + ".";
    el("slutsats-amne").innerHTML = amnesslutsats(a, ar.length);
    K.sattDataNot("not-amne", prickadeArNot(a.namn, ar, serier.poang));
    visaAmnestabell(ar, serier);
  }

  S.fyllValjare = fyllValjare;
  S.ritaAmne = ritaAmne;
  S.amnesserier = amnesserier;
  S.prickadeArNot = prickadeArNot;
})();
