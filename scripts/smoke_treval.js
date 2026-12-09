/* Rök-testets kontroll av diagrammet över de tre valen på
   valresultat.html.

   Samma parti och samma område, en linje per val. Det val som är valt
   högst upp ska ritas tjockare än de andra, och diagrammet ska visa
   andel också när måttet står på antal. Jämförelsen gäller bara de
   partier som ställer upp i alla tre valen, så ett lokalt parti och
   restposten ÖVR ska ge en förklaring i stället för en bild. */

"use strict";

const { nySida, oppna } = require("./smoke_stod");

function lasTreVal(page) {
  return page.evaluate(function () {
    const c = Chart.getChart(document.getElementById("diagram-tre-val"));
    const text = function (id) { return (document.getElementById(id).textContent || "").trim(); };
    return {
      saknas: !c,
      kortDolt: document.getElementById("kort-tre-val").hidden,
      not: text("not-tre-val"),
      kort: Array.prototype.slice.call(document.querySelectorAll("#kort-sagt-lista li"))
        .map(function (li) { return li.textContent.trim(); }),
      valjarkar: text("om-valjarkaren"),
      ytitel: c ? c.options.scales.y.title.text : undefined,
      serier: c ? c.data.datasets.map(function (d) {
        return { namn: d.label, bredd: d.borderWidth, data: d.data };
      }) : undefined,
    };
  });
}

/* Riksdagsvalet valt: tre linjer, och riksdagens ska vara den tjocka. */
function bedomValtVal(sd) {
  if (sd.saknas) return ["diagrammet över de tre valen ritades aldrig"];
  const fel = [];
  if (sd.serier.length !== 3) fel.push("förväntade tre val i diagrammet, fann " + sd.serier.length);
  const tjock = sd.serier.filter(function (s) { return s.bredd > 2; });
  if (tjock.length !== 1 || tjock[0].namn !== "Riksdagen") {
    fel.push("det valda valet ritas inte tjockast: "
      + JSON.stringify(sd.serier.map(function (s) { return s.namn + " " + s.bredd; })));
  }
  if (!/väljarkår/.test(sd.valjarkar)) fel.push("stycket om väljarkåren saknas");
  const kort = sd.kort.join(" ");
  if (!/riksdagsvalet/.test(kort) || !/kommunvalet/.test(kort)) {
    fel.push("\"Kort sagt\" ställer inte valen mot varandra: " + sd.kort.join(" | "));
  }
  return fel;
}

/* Antal i måttväljaren: det här diagrammet ska ändå visa andel. */
function bedomAntal(antal) {
  return /Andel/.test(antal.ytitel || "") ? []
    : ["diagrammet följde med till antal: y-axeln säger " + antal.ytitel];
}

/* Kungsbackaborna ställer inte upp i riksdagsvalet: ingen bild alls,
   utan en förklaring – och den ska nämna de val partiet finns i. */
function bedomLokaltParti(kbabo) {
  if (!kbabo.saknas) {
    return ["Kungsbackaborna ritas i diagrammet trots att partiet inte "
      + "ställer upp i alla tre valen"];
  }
  const fel = [];
  if (!kbabo.kortDolt) fel.push("det tomma diagrammet ligger kvar synligt");
  const not = kbabo.not;
  if (!/alla tre valen/.test(not) || !/kommunvalet/.test(not) || !/regionvalet/.test(not)) {
    fel.push("noten förklarar inte vilka val partiet finns i: " + not);
  }
  return fel;
}

/* Restposten rymmer olika partier i de tre valen och ska inte heller
   ritas. */
function bedomRestposten(ovriga) {
  if (!ovriga.saknas) {
    return ["övriga partier ritas i diagrammet, trots att restposten "
      + "rymmer olika partier i de tre valen"];
  }
  return /restposten/.test(ovriga.not) ? []
    : ["noten förklarar inte varför restposten utelämnas: " + ovriga.not];
}

/* Ett riksdagsparti ska få tillbaka bilden när man byter till det. */
function bedomTillbaka(tillbaka) {
  return tillbaka.ritat && !tillbaka.dolt ? []
    : ["diagrammet kom inte tillbaka när partiet byttes till M"];
}

/* I regionvalet, där Kungsbackaborna ställde upp förr men inte 2026,
   ska "Kort sagt" säga det i stället för att stå tom. */
function bedomUtanTal(iRegion) {
  if (!iRegion.kort.length) return ["\"Kort sagt\" är tom för ett parti utan tal i det senaste valet"];
  return /fanns inte på/.test(iRegion.kort[0]) ? []
    : ["\"Kort sagt\" förklarar inte det saknade valet: " + iRegion.kort[0]];
}

async function bytTillM(page) {
  await page.selectOption("#valj-parti", "M");
  await page.waitForTimeout(400);
  return page.evaluate(function () {
    return {
      ritat: !!Chart.getChart(document.getElementById("diagram-tre-val")),
      dolt: document.getElementById("kort-tre-val").hidden,
    };
  });
}

async function granskaTreVal(browser, bas) {
  const fel = [];
  const page = await nySida(browser, fel);
  async function las(sida) {
    await oppna(page, bas + "/" + sida, function () {
      return Chart.getChart(document.getElementById("diagram-tre-val"));
    });
    return lasTreVal(page);
  }
  let resultat = bedomValtVal(await las("valresultat.html?val=riksdag&parti=sd"));
  resultat = resultat.concat(bedomAntal(await las("valresultat.html?parti=m&matt=antal")));
  resultat = resultat.concat(bedomLokaltParti(await las("valresultat.html?parti=kbabo")));
  resultat = resultat.concat(bedomRestposten(await las("valresultat.html?parti=ovr")));
  resultat = resultat.concat(bedomTillbaka(await bytTillM(page)));
  resultat = resultat.concat(bedomUtanTal(await las("valresultat.html?val=region&parti=kbabo")));
  await page.close();
  return fel.concat(resultat);
}

module.exports = {
  granskaTreVal, bedomValtVal, bedomAntal, bedomLokaltParti, bedomRestposten, bedomUtanTal,
};
