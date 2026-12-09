/* Interaktionstestets kontroll av valresultatsidans valbyten. */

"use strict";

const { LAGE, granskaDubbletter, likaLagen, valjaren } = require("./interaktion_lage");
const { sidaMedFel, oppna, stall } = require("./interaktion_stod");

/* ---------- Valresultatsidans valbyten ----------
   Valbytet fyller om flera väljare på en gång, och det var där
   partiväljaren växte. Ett parti som inte ställer upp i det valda valet,
   och ett urval av distrikt som ändras, hör till samma reglagefamilj. */

/* Fram och tillbaka mellan alla tre valen, två varv. Buggen syntes först
   vid andra bytet: 10 alternativ blev 20 blev 49. */
const VALBYTEN = ["riksdag", "region", "kommun", "riksdag", "region", "kommun"];

function bedomValbyte(lage, start, v) {
  const fel = granskaDubbletter(lage, "efter bytet till " + v);
  const parti = valjaren(lage, "valj-parti");
  const fran = valjaren(start, "valj-parti");
  if (v === "kommun" && parti && fran && parti.alternativ.length !== fran.alternativ.length) {
    fel.push("partiväljaren har " + parti.alternativ.length +
      " alternativ tillbaka i kommunvalet, men hade " + fran.alternativ.length + " vid start");
  }
  return fel;
}

function bedomEfterValbyten(start, slut) {
  const slutParti = valjaren(slut, "valj-parti");
  const startParti = valjaren(start, "valj-parti");
  if (slutParti && startParti && !likaLagen(slutParti.alternativ, startParti.alternativ)) {
    return ["partiväljaren är inte densamma efter sex valbyten: " +
      startParti.alternativ.length + " → " + slutParti.alternativ.length + " alternativ"];
  }
  return [];
}

async function granskaValbyten(browser, bas) {
  const fel = [];
  const page = await sidaMedFel(browser, fel);
  await oppna(page, bas + "/valresultat.html", function () {
    return document.querySelector("#tabell-distrikt tbody tr");
  });
  const start = await page.evaluate(LAGE);
  let resultat = granskaDubbletter(start, "vid start på valresultat.html");
  for (const v of VALBYTEN) resultat = resultat.concat(bedomValbyte(await stall(page, "valj-val", v), start, v));
  resultat = resultat.concat(bedomEfterValbyten(start, await page.evaluate(LAGE)));
  await page.close();
  return fel.concat(resultat);
}

module.exports = { granskaValbyten, bedomValbyte, bedomEfterValbyten };
