/* Sidhanteringen som interaktionstesterna delar: en sida med
   felinsamling, väntan på att sidan ritat och omställning av en väljare. */

"use strict";

const { nySida } = require("./testserver");
const { LAGE } = require("./interaktion_lage");

/* Sidan ritar om sig själv i en händelse; vänta in att det lugnat sig.
   Chart.js räknar dessutom ut sina skalor i en animationsram. */
async function lugn(page) {
  await page.waitForTimeout(350);
}

/* En ny sida som samlar sina JavaScript-fel i fel. */
async function sidaMedFel(browser, fel) {
  const page = await nySida(browser);
  page.on("pageerror", function (e) { fel.push("pageerror: " + e.message); });
  return page;
}

/* Gå till adressen och vänta in att sidan ritat (eller visat sin felruta). */
async function oppna(page, adress, villkor) {
  await page.goto(adress, { waitUntil: "networkidle" });
  await page.waitForFunction(villkor, null, { timeout: 15000 })
    .catch(function () { /* bedöms av kontrollen */ });
  await lugn(page);
}

function ritad() {
  const s = document.getElementById("status");
  return document.querySelector("table tbody tr") || (s && !s.hidden);
}

function tabellRitad() {
  return document.querySelector("table tbody tr");
}

/* Ställ väljaren på alt och läs av läget. */
async function stall(page, id, alt) {
  await page.selectOption("#" + id, alt);
  await lugn(page);
  return page.evaluate(LAGE);
}

module.exports = { lugn, sidaMedFel, oppna, ritad, tabellRitad, stall };
