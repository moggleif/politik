/* Läget på en sida för interaktion_webbplats.js, och jämförelserna av
   två lägen. Jämförelserna är rena funktioner som ger fel i klartext.

   Läget är reglagen och tillräckligt av det ritade för att en rundtur
   ska gå att jämföra. Diagrammens siffror och tabellernas text räcker –
   hela facit vore för trubbigt att jämföra steg för steg, och det jobbet
   gör facit_webbplats.js. */

"use strict";

/* ---------- Det som körs i sidan ----------
   Källtexten sätts ihop till ett uttryck (LAGE) som page.evaluate kör;
   funktionerna får bara använda varandra och sidans globaler. */

function lasValjare() {
  return Array.prototype.map.call(document.querySelectorAll("select"), function (s) {
    return {
      id: s.id,
      varde: s.value,
      alternativ: Array.prototype.map.call(s.options, function (o) { return o.value; }),
      etiketter: Array.prototype.map.call(s.options, function (o) { return o.textContent; }),
    };
  });
}

function lasKryss() {
  return Array.prototype.map.call(document.querySelectorAll("input[type=checkbox]"), function (i) {
    return i.value + (i.checked ? ":i" : ":ur");
  });
}

function lasDiagram() {
  return Array.prototype.map.call(document.querySelectorAll("canvas"), function (c) {
    const ch = typeof Chart === "undefined" ? null : Chart.getChart(c);
    if (!ch) return c.id + ":inget";
    return c.id + ":" + ch.config.data.datasets.map(function (d) {
      return (d.label || "") + "=" + (d.data || []).join(",");
    }).join("|");
  });
}

function lasTabeller() {
  return Array.prototype.map.call(document.querySelectorAll("table"), function (t) {
    return (t.id || "") + ":" + Array.prototype.map.call(t.rows, function (r) {
      return Array.prototype.map.call(r.cells, function (c) { return c.textContent; }).join("");
    }).join("");
  });
}

const LAGE = "(function () {\n" + [lasValjare, lasKryss, lasDiagram, lasTabeller].map(String).join("\n") +
  "\nreturn { valjare: lasValjare(), kryss: lasKryss(), diagram: lasDiagram(), " +
  "tabeller: lasTabeller(), sok: location.search };\n})()";

/* ---------- Jämförelserna ---------- */

function dubbletter(alternativ) {
  const sedda = Object.create(null);
  const dubbla = [];
  alternativ.forEach(function (x) {
    if (sedda[x] && dubbla.indexOf(x) === -1) dubbla.push(x);
    sedda[x] = true;
  });
  return dubbla;
}

/* Ingen <select> får ha samma alternativ två gånger. Läses av på hela
   sidan efter varje steg: buggen satt i en delad funktion, så väljaren som
   rördes är inte nödvändigtvis den som går sönder. */
function granskaDubbletter(lage, nar) {
  return lage.valjare.map(function (v) {
    const dubbla = dubbletter(v.alternativ);
    return dubbla.length ? "#" + v.id + " har dubbla alternativ " + nar + ": " + dubbla.join(", ") +
      " (" + v.alternativ.length + " alternativ totalt)" : null;
  }).filter(Boolean);
}

function likaLagen(a, b) {
  return JSON.stringify(a) === JSON.stringify(b);
}

/* Samma vy, oavsett vad som står i adressen. En rundtur fram och tillbaka
   lämnar adressen med det uttryckliga valet i stället för tom – sidan
   började på "inget val gjort" och slutar på "valt just det som ändå var
   förvalt". Det är en delbar länk, inte en förändrad sida, och att kräva
   tom adress igen vore att kräva att sidan glömmer. Att adressen speglar
   valet, och att länken ger samma vy, prövas i granskaAdressOchHistorik. */
function sammaVy(a, b) {
  return JSON.stringify({ valjare: a.valjare, kryss: a.kryss, diagram: a.diagram, tabeller: a.tabeller }) ===
    JSON.stringify({ valjare: b.valjare, kryss: b.kryss, diagram: b.diagram, tabeller: b.tabeller });
}

/* Hur en väljare ändrats mellan två lägen. */
function valjarensSkillnad(v, e) {
  if (!e) return ["väljaren #" + v.id + " försvann"];
  const delar = [];
  if (v.varde !== e.varde) delar.push("#" + v.id + " står på " + e.varde + " i stället för " + v.varde);
  if (v.alternativ.length !== e.alternativ.length) {
    delar.push("#" + v.id + " har " + e.alternativ.length + " alternativ i stället för " +
      v.alternativ.length);
  } else if (!likaLagen(v.alternativ, e.alternativ)) {
    delar.push("#" + v.id + " har bytt ordning eller innehåll på sina alternativ");
  }
  return delar;
}

/* Var två lägen skiljer sig, i klartext. */
function beskrivSkillnad(fore, efter) {
  let delar = [];
  ["valjare", "kryss", "diagram", "tabeller"].forEach(function (nyckel) {
    if (likaLagen(fore[nyckel], efter[nyckel])) return;
    if (nyckel !== "valjare") { delar.push(nyckel + " skiljer sig"); return; }
    fore.valjare.forEach(function (v, i) { delar = delar.concat(valjarensSkillnad(v, efter.valjare[i])); });
  });
  return delar.length ? delar.join("; ")
    : "okänd skillnad (adressen: " + (efter.sok || "tom") + ")";
}

/* Hur många alternativ per väljare som provas. Fler ger inte mer: det som
   ska fångas är att omfyllningen ersätter i stället för att lägga till,
   och det syns redan vid andra bytet. */
const MAX_ALTERNATIV = 4;

/* Väljare med många alternativ provas i urval – först, andra, mitten och
   sist – medan de korta provas i sin helhet. */
function urval(alternativ) {
  if (alternativ.length <= MAX_ALTERNATIV) return alternativ.slice();
  const mitt = Math.floor(alternativ.length / 2);
  return [alternativ[0], alternativ[1], alternativ[mitt], alternativ[alternativ.length - 1]];
}

function valjaren(lage, id) {
  return lage.valjare.filter(function (x) { return x.id === id; })[0];
}

module.exports = {
  LAGE, granskaDubbletter, likaLagen, sammaVy, beskrivSkillnad, urval, valjaren,
};
