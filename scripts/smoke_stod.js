/* Det rök-testets kontroller delar: en sida utan nät mot GoatCounter,
   med Giffås meny ur fixturen, väntan på att sidan ritat och utskriften
   av en kontrolls fel. */

"use strict";

const { giffasMeny } = require("./testserver");

/* Sidorna läser in GoatCounters count.js. Testet ska gå utan nät, så
   skriptet besvaras här med en tom fil (och räknas gör ändå inget från
   127.0.0.1 – count.js hoppar över lokala adresser). Giffås gemensamma
   meny kommer ur sin fixtur (testserver.js). */
async function stubbaGoatcounter(page) {
  await page.route("https://gc.zgo.at/**", function (r) {
    r.fulfill({ status: 200, contentType: "text/javascript", body: "" });
  });
  await giffasMeny(page);
}

/* En ny sida som samlar sina JavaScript-fel i fel. */
async function nySida(browser, fel, alternativ) {
  const page = await browser.newPage(alternativ);
  page.on("pageerror", function (e) { fel.push("pageerror: " + e.message); });
  await stubbaGoatcounter(page);
  return page;
}

/* Vänta tills villkoret i sidan är sant, högst tio sekunder. Blir det
   aldrig sant bedömer kontrollen läget ändå och säger vad som saknas. */
async function vantaPa(page, villkor, arg) {
  await page.waitForFunction(villkor, arg === undefined ? null : arg, { timeout: 10000 })
    .catch(function () { /* bedöms av kontrollen */ });
}

/* Gå till sidan och vänta in villkoret. */
async function oppna(page, adress, villkor, arg) {
  await page.goto(adress, { waitUntil: "networkidle" });
  if (villkor) await vantaPa(page, villkor, arg);
}

/* Skriv ut kontrollens rad, och felen under den; ger antalet fel. */
function rapportera(namn, fel) {
  console.log((fel.length ? "FEL " : "ok  ") + namn);
  fel.forEach(function (f) { console.log("     " + f); });
  return fel.length;
}

module.exports = { stubbaGoatcounter, nySida, vantaPa, oppna, rapportera };
