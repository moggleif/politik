/* Interaktionstester: reglagen, adressraden, bakåt och framåt.

   Rök-testet och facit granskar sidorna som de *laddas*. Den här granskar
   dem som de *används*, och det är skillnaden som lät partiväljarbuggen
   ligga ute: valresultatsidans partiväljare växte från 10 alternativ till
   49 när valet byttes fram och tillbaka, med Moderaterna fem gånger i
   listan. Samtliga kontroller var gröna hela tiden. Ingen av dem rörde ett
   reglage.

   Roten satt i en delad funktion, K.fyllValjare, så felet kunde lika
   gärna ha slagit på slutbetygssidan. Därför gäller kontrollerna här alla
   sidor med reglage, inte bara den där buggen råkade synas.

   Per sida:
   - varje reglage ställs om och tillbaka; efter rundturen ska både
     reglagen och det ritade vara exakt som vid start
   - ingen <select> får någonsin ha samma alternativ två gånger, avläst
     efter varje steg och på hela sidan – inte bara den väljare som rördes
   - adressraden ska spegla läget, och en delad länk ge samma vy
   - bakåt ska ge tillbaka föregående läge fullt ut, och inte kräva två
     tryck för ett byte

   Läget på sidan och jämförelserna av två lägen bor i
   interaktion_lage.js. Körs mot fixturdatat via testserver.js, aldrig
   mot levande data.

   Körs:  node scripts/interaktion_webbplats.js
   Kräver playwright. CHROMIUM_BIN pekar ut en egen Chromium-binär. */

"use strict";

const { chromium } = require("playwright");
const { startaServer, nySida } = require("./testserver");
const {
  LAGE, granskaDubbletter, sammaVy, beskrivSkillnad, urval, valjaren,
} = require("./interaktion_lage");
const { lugn, sidaMedFel, oppna, ritad, tabellRitad, stall } = require("./interaktion_stod");
const { granskaValbyten } = require("./interaktion_valbyten");

/* Sidorna med reglage. Väljare med många alternativ provas i urval
   (interaktion_lage.js). Att köra 312 områden vore en halvtimme utan att
   pröva något nytt. */
const SIDOR = [
  "befolkningsprognos.html",
  "gymnasiealdern.html",
  "varberg-befolkningsprognos.html",
  "varberg-gymnasiealdern.html",
  "amnesbetyg.html",
  "grundskolor.html",
  "enkater.html",
  "kostnad-per-elev.html",
  "nian-till-gymnasiet.html",
  "platser.html",
  "meritvarden.html",
  "slutbetyg.html",
  "kursbetyg.html",
  "antagning-till-examen.html",
  "fortidsrostning.html",
  "valresultat.html",
  "fullmaktige.html",
  "efter-valet.html",
  "efter-regionvalet.html",
];

/* Ett steg i rundturen: väljaren ska stå där den ställdes. Adressen
   prövas i granskaAdressOchHistorik. */
function bedomSteg(efter, id, alt) {
  const fel = granskaDubbletter(efter, "efter att #" + id + " ställts på " + alt);
  const valt = valjaren(efter, id);
  if (valt.varde !== alt) fel.push("#" + id + " ställdes på " + alt + " men står på " + valt.varde);
  return fel;
}

/* Rundturen tillbaka till utgångsläget ska inte lämna spår. */
function bedomRundtur(fore, tillbaka, id) {
  const fel = granskaDubbletter(tillbaka, "efter rundturen i #" + id);
  if (!sammaVy(fore, tillbaka)) {
    fel.push("rundturen i #" + id + " lämnade sidan förändrad: " + beskrivSkillnad(fore, tillbaka));
  }
  return fel;
}

/* Varje alternativ i urvalet och tillbaka, för en väljare. */
async function provaValjare(page, id) {
  const fore = await page.evaluate(LAGE);
  const denna = valjaren(fore, id);
  if (!denna || denna.alternativ.length < 2) return [];
  let fel = [];
  for (const alt of urval(denna.alternativ)) {
    if (alt !== denna.varde) fel = fel.concat(bedomSteg(await stall(page, id, alt), id, alt));
  }
  return fel.concat(bedomRundtur(fore, await stall(page, id, denna.varde), id));
}

async function granskaSida(browser, bas, sida) {
  const fel = [];
  const page = await sidaMedFel(browser, fel);
  await oppna(page, bas + "/" + sida, ritad);
  const start = await page.evaluate(LAGE);
  let resultat = granskaDubbletter(start, "vid start");
  if (!start.valjare.length) resultat.push("sidan sägs ha reglage men har ingen <select>");
  for (const v of start.valjare) resultat = resultat.concat(await provaValjare(page, v.id));
  await page.close();
  return fel.concat(resultat);
}

/* ---------- Adress och historik ----------
   En delad länk ska ge samma vy som att klicka sig dit, och bakåtknappen
   ska ge tillbaka föregående läge fullt ut – inte bara reglaget. */

/* Samma adress i en ny flik ska ge samma vy. */
async function franLank(browser, adress) {
  const delad = await nySida(browser);
  await oppna(delad, adress, tabellRitad);
  const lage = await delad.evaluate(LAGE);
  await delad.close();
  return lage;
}

function bedomLank(sida, klickat, lank) {
  if (sammaVy(klickat, lank)) return [];
  return [sida + ": den delade länken " + klickat.sok + " ger en annan vy än att klicka sig dit: " +
    beskrivSkillnad(klickat, lank)];
}

/* Ett byte ska kosta exakt ett tryck bakåt, och framåt ge det valda
   läget tillbaka. */
function bedomHistorik(sida, l) {
  let fel = granskaDubbletter(l.bakat, "efter bakåtknappen på " + sida);
  if (!sammaVy(l.start, l.bakat)) {
    fel.push(sida + ": bakåtknappen gav inte tillbaka utgångsläget: " + beskrivSkillnad(l.start, l.bakat));
  }
  fel = fel.concat(granskaDubbletter(l.framat, "efter framåtknappen på " + sida));
  if (!sammaVy(l.klickat, l.framat)) {
    fel.push(sida + ": framåtknappen gav inte tillbaka det valda läget: " +
      beskrivSkillnad(l.klickat, l.framat));
  }
  return fel;
}

async function bakOchFram(page) {
  await page.goBack();
  await lugn(page);
  const bakat = await page.evaluate(LAGE);
  await page.goForward();
  await lugn(page);
  return { bakat: bakat, framat: await page.evaluate(LAGE) };
}

async function granskaAdressOchHistorik(browser, bas, sida, valjarId) {
  const fel = [];
  const page = await sidaMedFel(browser, fel);
  await oppna(page, bas + "/" + sida, tabellRitad);
  const start = await page.evaluate(LAGE);
  const denna = valjaren(start, valjarId);
  if (!denna || denna.alternativ.length < 2) { await page.close(); return fel; }
  const nytt = denna.alternativ.filter(function (a) { return a !== denna.varde; })[0];
  const klickat = await stall(page, valjarId, nytt);
  const resultat = klickat.sok === start.sok
    ? [sida + ": #" + valjarId + " ändrades men adressen står kvar på " + (start.sok || "tom")] : [];
  const lank = await franLank(browser, bas + "/" + sida.split("?")[0] + klickat.sok);
  const l = Object.assign({ start: start, klickat: klickat }, await bakOchFram(page));
  await page.close();
  return fel.concat(resultat, bedomLank(sida, klickat, lank), bedomHistorik(sida, l));
}

/* Vilka reglage sidan faktiskt har. Läses av sidan själv i stället för
   att räknas upp här: en ny väljare ska omfattas utan att någon minns
   att fylla på en lista. */
async function valjarnaPa(browser, bas, sida) {
  const page = await nySida(browser);
  await oppna(page, bas + "/" + sida, ritad);
  const ider = await page.evaluate(function () {
    return Array.prototype.filter.call(document.querySelectorAll("select"), function (s) {
      return s.id && s.options.length > 1;
    }).map(function (s) { return s.id; });
  });
  await page.close();
  return ider;
}

function rapportera(namn, fel) {
  console.log((fel.length ? "FEL " : "ok  ") + namn);
  fel.forEach(function (f) { console.log("     " + f); });
  return fel.length;
}

/* Adress och historik provas för *varje* reglage, inte ett per sida.
   Ett urval hade nästan missat kostnadssidan: där ritades sidan innan
   måttväljaren kopplats till adressen, så en delad ?matt=-länk visade
   förvalets siffror med det delade måttet i väljaren. Sådant sitter i
   ett enskilt reglage, inte i sidan som helhet. */
async function korAlla(browser, bas) {
  let antalFel = 0;
  for (const sida of SIDOR) antalFel += rapportera(sida, await granskaSida(browser, bas, sida));
  for (const sida of SIDOR) {
    for (const valjare of await valjarnaPa(browser, bas, sida)) {
      antalFel += rapportera(sida + " · " + valjare + " (adress, bakåt, framåt)",
        await granskaAdressOchHistorik(browser, bas, sida, valjare));
    }
  }
  return antalFel + rapportera("valresultat.html · sex valbyten", await granskaValbyten(browser, bas));
}

(async function () {
  const server = await startaServer();
  const bas = "http://127.0.0.1:" + server.address().port;
  const exe = process.env.CHROMIUM_BIN;
  const browser = await chromium.launch(exe ? { executablePath: exe } : {});
  const antalFel = await korAlla(browser, bas);
  await browser.close();
  server.close();
  if (antalFel) {
    console.error("\n" + antalFel + " problem med reglagen.");
    process.exit(1);
  }
  console.log("\nReglagen tål att användas.");
})();
