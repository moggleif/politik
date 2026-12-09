/* Rök-testets kontroll av indikatorn bakåt på valresultat.html.

   Ett valdistrikt som ritades upp först 2022 fylls på bakåt med
   siffrorna för det distrikt marken låg i: fem punkter i stället för
   två, de tre första streckade och ihåliga. Indikatorn får däremot
   aldrig läcka in i tabellen, som redovisar distriktets egna röster. */

"use strict";

const { nySida, oppna } = require("./smoke_stod");

function lasHarkomst(page) {
  return page.evaluate(function () {
    const c = Chart.getChart(document.getElementById("diagram-andel"));
    if (!c) return { saknas: true };
    const ds = c.data.datasets.filter(function (d) { return d.label === "Kolla Norra"; })[0];
    if (!ds) return { saknasSerie: true };
    const rad = Array.prototype.slice.call(
      document.querySelectorAll("#tabell-distrikt tbody tr")).filter(function (tr) {
        return tr.querySelector("th").textContent.trim() === "Kolla Norra";
      })[0];
    return {
      etiketter: c.data.labels,
      varden: ds.data,
      punktfarg: ds.pointBackgroundColor,
      linjefarg: ds.borderColor,
      streck: [0, 1, 2, 3].map(function (i) {
        return ds.segment.borderDash({ p0DataIndex: i }) ? "streck" : "hel";
      }),
      not: (document.getElementById("not-andel").textContent || "").trim(),
      tabellrad: rad ? Array.prototype.map.call(rad.querySelectorAll("td"),
        function (td) { return td.textContent.trim(); }) : null,
    };
  });
}

/* Distriktet finns 2022 och 2026; 2010–2018 är indikatorer, ihåliga. */
function bedomPunkter(lage) {
  if (!Array.isArray(lage.punktfarg)) {
    return ["punkterna har en enda färg; indikatorpunkten ska vara ihålig"];
  }
  const fel = [];
  lage.punktfarg.forEach(function (farg, i) {
    const skaVaraIhalig = i < 3;
    const ihalig = farg !== lage.linjefarg;
    if (ihalig !== skaVaraIhalig) {
      fel.push("punkten " + lage.etiketter[i] + " är "
        + (ihalig ? "ihålig" : "fylld") + ", förväntade "
        + (skaVaraIhalig ? "ihålig" : "fylld"));
    }
  });
  return fel;
}

function bedomTabellrad(tabellrad) {
  if (!tabellrad) return ["Kolla Norra saknas i tabellen"];
  if (tabellrad.slice(0, 3).join(",") !== "–,–,–") {
    return ["indikatorn har läckt in i tabellen: " + tabellrad.join(" | ")];
  }
  return [];
}

function bedomHarkomst(lage) {
  if (lage.saknas) return ["diagram-andel ritades aldrig"];
  if (lage.saknasSerie) return ["ingen serie för Kolla Norra"];
  const fel = [];
  if (lage.varden.length !== 5 || lage.varden.some(function (v) { return v === null; })) {
    fel.push("förväntade fem punkter utan hål, fick " + JSON.stringify(lage.varden));
  }
  const punkter = bedomPunkter(lage);
  const vantatStreck = ["streck", "streck", "streck", "hel"];
  if (lage.streck.join(",") !== vantatStreck.join(",")) {
    punkter.push("streckningen är " + lage.streck.join(",")
      + ", förväntade " + vantatStreck.join(","));
  }
  if (!/indikator/.test(lage.not)) punkter.push("noten förklarar inte indikatorn: " + lage.not);
  return fel.concat(punkter, bedomTabellrad(lage.tabellrad));
}

/* Och samma sak i de små diagrammen – för *varje* markerat distrikt,
   inte bara det första. Array.prototype.map skickar med indexet som
   andra argument, och en serie som tar ett andra argument tappar då
   indikatorerna i alla diagram utom det första. */
function lasSmaPunkter(page) {
  return page.evaluate(function () {
    return ["kolla-norra", "asa-kust"].map(function (slug) {
      const c = Chart.getChart(document.getElementById("diagram-enskilt-" + slug));
      return {
        slug: slug,
        punkter: c ? c.data.datasets[0].data.filter(function (v) { return v !== null; }).length : -1,
      };
    });
  });
}

function bedomSmaPunkter(sma) {
  return sma.filter(function (d) { return d.punkter !== 5; }).map(function (d) {
    return "det lilla diagrammet för " + d.slug + " har " + d.punkter
      + " punkter, förväntade 5 (indikatorerna saknas)";
  });
}

async function granskaHarkomst(browser, bas) {
  const fel = [];
  const page = await nySida(browser, fel);
  await oppna(page, bas + "/valresultat.html?parti=m&distrikt=kolla-norra", function () {
    return document.querySelector("table tbody tr");
  });
  const lage = await lasHarkomst(page);
  await oppna(page, bas + "/valresultat.html?parti=m&distrikt=kolla-norra,asa-kust", function () {
    return document.getElementById("diagram-enskilt-asa-kust");
  });
  const sma = await lasSmaPunkter(page);
  await page.close();
  return fel.concat(bedomHarkomst(lage), bedomSmaPunkter(sma));
}

module.exports = { granskaHarkomst, bedomHarkomst, bedomSmaPunkter };
