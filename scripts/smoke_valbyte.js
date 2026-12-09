/* Rök-testets kontroll av bytet mellan de tre valen på valresultat.html.

   Väljaren högst upp byter vilket av de tre valen sidan visar. Bytet ska
   ske utan omladdning, byta både siffror och text, lägga valet i adressen
   – och framför allt låta de markerade distrikten stå kvar: det är hela
   skälet till att de tre valen ligger på samma sida. */

"use strict";

const { nySida, oppna, vantaPa } = require("./smoke_stod");

function lasLage(page) {
  return page.evaluate(function () {
    const c = Chart.getChart(document.getElementById("diagram-andel"));
    const alla = function (sel) { return Array.prototype.slice.call(document.querySelectorAll(sel)); };
    return {
      val: document.getElementById("valj-val").value,
      parti: document.getElementById("valj-parti").value,
      markerade: alla("#distriktval-rutor input:checked").map(function (i) { return i.value; }),
      rubrik: (document.querySelector("#tabell-distrikt caption") || { textContent: "" }).textContent,
      varden: c ? c.data.datasets.map(function (d) { return d.data.join(","); }) : [],
      /* Alla sidans <select>: ett byte av val fyller om flera av dem,
         och en väljare som fylls om utan att först tömmas växer i
         stället för att bytas ut. */
      valjare: alla("select").map(function (v) {
        return {
          id: v.id,
          varden: Array.prototype.slice.call(v.options).map(function (o) { return o.value; }),
        };
      }),
    };
  });
}

/* Väntar tills tabellens rubrik nämner valet ("kommunvalet" …). */
function vantaPaRubrik(page, ord) {
  return vantaPa(page, function (o) {
    return new RegExp(o).test(
      (document.querySelector("#tabell-distrikt caption") || {}).textContent || "");
  }, ord);
}

function dubbletter(varden) {
  const sedda = {}, dubbla = [];
  varden.forEach(function (x) {
    if (sedda[x] && dubbla.indexOf(x) === -1) dubbla.push(x);
    sedda[x] = true;
  });
  return dubbla;
}

/* Ingen <select> får ha samma alternativ två gånger. */
function bedomDubbletter(nulage, nar) {
  return nulage.valjare.map(function (v) {
    const dubbla = dubbletter(v.varden);
    return dubbla.length ? "väljaren #" + v.id + " har dubbla alternativ " + nar + ": "
      + dubbla.join(", ") + " (" + v.varden.length + " alternativ totalt)" : null;
  }).filter(Boolean);
}

function bedomStart(fore) {
  const fel = bedomDubbletter(fore, "vid start");
  if (fore.val !== "kommun") fel.push("sidan börjar inte i kommunvalet");
  if (!/kommunvalet/.test(fore.rubrik)) fel.push("tabellen nämner inte kommunvalet: " + fore.rubrik);
  return fel;
}

/* Efter bytet till riksdagsvalet: samma markering och parti, ny text,
   nya siffror och valet i adressen. */
function bedomBytet(fore, efter, adress) {
  const fel = bedomDubbletter(efter, "efter bytet till riksdagsvalet");
  if (efter.markerade.join(",") !== fore.markerade.join(",")) {
    fel.push("markeringen ändrades av bytet: " + fore.markerade.join(",")
      + " blev " + efter.markerade.join(","));
  }
  if (!efter.markerade.length) fel.push("inga distrikt markerade efter bytet");
  if (efter.parti !== fore.parti) fel.push("partiet ändrades av bytet: " + fore.parti + " blev " + efter.parti);
  if (!/riksdagsvalet/.test(efter.rubrik)) fel.push("tabellen nämner inte riksdagsvalet: " + efter.rubrik);
  if (efter.varden.join("|") === fore.varden.join("|")) {
    fel.push("samma siffror i diagrammet efter bytet – datafilen byttes inte");
  }
  if (new URL(adress).searchParams.get("val") !== "riksdag") {
    fel.push("valet hamnade inte i adressen: " + adress);
  }
  return fel;
}

/* Bakåt i webbläsaren ska ta sidan tillbaka till kommunvalet. */
function bedomTillbaka(fore, tillbaka) {
  const fel = bedomDubbletter(tillbaka, "efter bakåtknappen");
  if (tillbaka.val !== "kommun") {
    fel.push("bakåtknappen tog inte tillbaka till kommunvalet (" + tillbaka.val + ")");
  }
  if (tillbaka.varden.join("|") !== fore.varden.join("|")) {
    fel.push("bakåtknappen gav inte tillbaka kommunvalets siffror");
  }
  return fel;
}

/* Och framåt igen: bytet får inte lägga en ny post i historiken, för
   då äts posten användaren är på väg tillbaka till upp. */
function bedomFramat(framat) {
  const fel = bedomDubbletter(framat, "efter framåtknappen");
  if (framat.val !== "riksdag") {
    fel.push("framåtknappen kom inte tillbaka till riksdagsvalet ("
      + framat.val + ")");
  }
  return fel;
}

async function granskaValbyte(browser, bas) {
  const fel = [];
  const page = await nySida(browser, fel);
  await oppna(page, bas + "/valresultat.html?parti=m&distrikt=innerstaden,hede", function () {
    return document.querySelector("#tabell-distrikt tbody tr");
  });
  const fore = await lasLage(page);
  await page.selectOption("#valj-val", "riksdag");
  await vantaPaRubrik(page, "riksdagsvalet");
  const efter = await lasLage(page);
  const adress = page.url();
  await page.goBack({ waitUntil: "networkidle" });
  await vantaPaRubrik(page, "kommunvalet");
  const tillbaka = await lasLage(page);
  await page.goForward({ waitUntil: "networkidle" });
  await vantaPaRubrik(page, "riksdagsvalet");
  const framat = await lasLage(page);
  await page.close();
  return fel.concat(bedomStart(fore), bedomBytet(fore, efter, adress),
    bedomTillbaka(fore, tillbaka), bedomFramat(framat));
}

module.exports = { granskaValbyte, bedomDubbletter, bedomStart, bedomBytet, bedomTillbaka, bedomFramat };
