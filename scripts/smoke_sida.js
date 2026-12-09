/* Rök-testets kontroller av varje sida och av regimmarkeringarna i smal
   vy. Varje kontroll går till sidan, läser ut läget med en
   page.evaluate och jämför i en ren funktion som ger en lista med fel. */

"use strict";

const { stubbaGoatcounter, nySida, vantaPa } = require("./smoke_stod");

/* Smal vy: bredden där Chart.js börjar gallra tickar. */
const SMAL_VY = { width: 360, height: 900 };

/* Konsolfel, misslyckade förfrågningar och svar från 400 och uppåt. */
function lyssna(page, fel) {
  page.on("console", function (m) { if (m.type() === "error") fel.push("konsol: " + m.text()); });
  page.on("pageerror", function (e) { fel.push("pageerror: " + e.message); });
  page.on("requestfailed", function (r) { fel.push("förfrågan föll: " + r.url()); });
  page.on("response", function (r) {
    if (r.status() >= 400) fel.push("HTTP " + r.status() + ": " + r.url());
  });
}

function lasInnehall(page) {
  return page.evaluate(function () {
    const s = document.getElementById("status");
    return {
      h1: document.querySelectorAll("h1").length,
      main: !!document.getElementById("huvudinnehall"),
      canvas: document.querySelectorAll("canvas").length,
      tabellrader: document.querySelectorAll("table tbody tr").length,
      status: s && !s.hidden ? s.textContent.trim().slice(0, 120) : null,
    };
  });
}

/* Sidans innehåll mot kraven: en h1, huvudinnehåll, ingen felruta, och
   diagram och tabellrader där sidan ska ha dem. */
function bedomRamen(inneh) {
  const fel = [];
  if (inneh.h1 !== 1) fel.push("förväntade exakt en h1, fann " + inneh.h1);
  if (!inneh.main) fel.push("huvudinnehåll (#huvudinnehall) saknas");
  if (inneh.status) fel.push("felruta visas: " + inneh.status);
  return fel;
}

function bedomInnehall(inneh, krav) {
  const fel = bedomRamen(inneh);
  if (krav.diagram && inneh.canvas === 0) fel.push("inga diagram ritade");
  if ((krav.diagram || krav.tabell) && inneh.tabellrader === 0) fel.push("inga tabellrader ritade");
  return fel;
}

/* krav = { diagram, tabell }: vad sidan ska ha ritat. */
async function granska(browser, bas, sida, krav) {
  const page = await browser.newPage();
  const fel = [];
  lyssna(page, fel);
  await stubbaGoatcounter(page);
  const svar = await page.goto(bas + "/" + sida, { waitUntil: "networkidle" });
  if (!svar || svar.status() !== 200) fel.push("sidan svarade " + (svar ? svar.status() : "inget"));
  /* "networkidle" kan infalla innan sidan börjat hämta sina datafiler:
     på en kall maskin tar det ibland över en halv sekund att köra
     skripten efter att de laddats. Vänta därför in att sidan ritat sina
     tabeller (eller visat sin felruta) i stället för en fast tid. */
  if (krav.diagram) {
    await vantaPa(page, function () {
      const s = document.getElementById("status");
      return document.querySelector("table tbody tr") || (s && !s.hidden);
    });
  }
  await page.waitForTimeout(400);
  const inneh = await lasInnehall(page);
  await page.close();
  return fel.concat(bedomInnehall(inneh, krav));
}

/* ---------- Regimmarkeringar ---------- */

function lasRegim(page, diagramId, aren) {
  return page.evaluate(function (args) {
    const c = Chart.getChart(document.getElementById(args.id));
    if (!c) return { saknas: true };
    const x = c.scales.x, etiketter = x.getLabels();
    return {
      gallrade: x.ticks.length < etiketter.length,
      yta: { vanster: c.chartArea.left, hoger: c.chartArea.right },
      markeringar: c.$regimmarkeringar || [],
      /* Facit: var åren faktiskt ligger på x-axeln */
      arPixel: args.aren.map(function (a) {
        const i = etiketter.indexOf(String(a));
        return i < 0 ? null : {
          ar: a,
          fore: i > 0 ? x.getPixelForValue(i - 1) : null,
          sjalv: x.getPixelForValue(i),
        };
      }),
    };
  }, { id: diagramId, aren: aren });
}

/* En markering mot året den gäller: ritad, inne i ritytan och i
   övergången från året före. */
function bedomMarkering(matt, diagramId, ar) {
  const m = matt.markeringar.filter(function (v) { return v.vid === ar; })[0];
  const facit = matt.arPixel.filter(function (v) { return v && v.ar === ar; })[0];
  if (!m) return [diagramId + ": markeringen för " + ar + " ritades inte"];
  if (!facit) return [diagramId + ": året " + ar + " finns inte på axeln"];
  if (m.px <= matt.yta.vanster || m.px >= matt.yta.hoger) {
    return [diagramId + ": markeringen för " + ar + " hamnade utanför ritytan ("
      + Math.round(m.px) + " av " + Math.round(matt.yta.vanster) + "–"
      + Math.round(matt.yta.hoger) + ")"];
  }
  if (facit.fore !== null && !(m.px > facit.fore && m.px < facit.sjalv)) {
    return [diagramId + ": markeringen för " + ar + " står på " + Math.round(m.px)
      + ", inte i övergången " + Math.round(facit.fore) + "–" + Math.round(facit.sjalv)];
  }
  return [];
}

/* Varje markering ska stå i övergången mellan året före och det markerade
   året, ligga inne i ritytan, och inte sammanfalla med en annan markering i
   samma diagram. */
function bedomRegim(matt, diagramId, aren) {
  if (matt.saknas) return [diagramId + ": diagrammet ritades aldrig"];
  let fel = [];
  if (!matt.gallrade) {
    fel.push(diagramId + ": vyn gallrade inga tickar, testet prövar inte det "
      + "det ska (smalna av SMAL_VY)");
  }
  aren.forEach(function (ar) { fel = fel.concat(bedomMarkering(matt, diagramId, ar)); });
  const px = matt.markeringar.map(function (m) { return Math.round(m.px); });
  if (new Set(px).size !== px.length) {
    fel.push(diagramId + ": två markeringar hamnade på samma plats (" + px.join(", ") + ")");
  }
  return fel;
}

/* regim = [sida, diagrammets id, åren markeringarna gäller]. */
async function granskaRegimmarkering(browser, bas, regim) {
  const fel = [];
  const page = await nySida(browser, fel, { viewport: SMAL_VY });
  await page.goto(bas + "/" + regim[0], { waitUntil: "networkidle" });
  await page.waitForTimeout(600);
  const matt = await lasRegim(page, regim[1], regim[2]);
  await page.close();
  return fel.concat(bedomRegim(matt, regim[1], regim[2]));
}

module.exports = { SMAL_VY, granska, bedomInnehall, granskaRegimmarkering, bedomRegim };
