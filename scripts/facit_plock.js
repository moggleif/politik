/* Plockningen av en sidas utfall för facit_webbplats.js. */

"use strict";

/* ---------- Det som körs i sidan ----------
   Funktionerna nedan körs inte i Node utan i sidan: deras källtext
   sätts ihop till ett enda uttryck (PLOCK) som page.evaluate kör. De får
   därför bara använda varandra och sidans egna globaler.

   Chart.js länkar tillbaka till diagrammet från flera håll och options
   är full av callbacks, så strukturen måste rensas innan den går att
   serialisera: funktioner blir källtext, cykler blir en markör. Chart
   finns inte på alla sidor – index.html och metod.html laddar inte
   biblioteket – så plockningen får aldrig förutsätta det. */

function rensa(v, sedda, djup) {
  if (typeof v === "function") return "fn:" + v.toString().replace(/\s+/g, " ");
  if (typeof v === "number") return rensaTal(v);
  if (v === null || typeof v !== "object") return v;
  return markor(v, sedda, djup) || rensaObjekt(v, sedda.concat([v]), djup);
}

/* Flyttal avrundas: Chart.js räknar ut gränser och tickar, och sista
   biten skiljer sig mellan maskiner utan att bilden ändras. */
function rensaTal(v) {
  return Number.isFinite(v) ? Math.round(v * 1e6) / 1e6 : String(v);
}

/* Det som inte följs vidare: för djupt, redan sett, ett datum, eller
   diagrammet självt som hänger i konfigurationen – bara att det sitter
   där är intressant, inte hela dess inre. */
function markor(v, sedda, djup) {
  if (djup > 12) return "…djup";
  if (sedda.indexOf(v) !== -1) return "…cykel";
  if (v instanceof Date) return v.toISOString();
  if (v.canvas || v.chart || v.ctx) return "…diagramobjekt";
  return null;
}

function rensaObjekt(v, nasta, djup) {
  if (Array.isArray(v)) {
    return v.map(function (x) { return rensa(x, nasta, djup + 1); });
  }
  const ut = {};
  Object.keys(v).sort().forEach(function (k) { ut[k] = rensa(v[k], nasta, djup + 1); });
  return ut;
}

/* De tickar och gränser Chart.js faktiskt räknade ut. */
function plockaSkalor(ch) {
  const skalor = {};
  Object.keys(ch.scales).sort().forEach(function (namn) {
    const s = ch.scales[namn];
    skalor[namn] = {
      min: s.min,
      max: s.max,
      tickar: (s.ticks || []).map(function (t) {
        return { varde: t.value, text: String(t.label) };
      }),
    };
  });
  return skalor;
}

function plockaDiagram() {
  const diagram = [];
  Array.prototype.forEach.call(document.querySelectorAll("canvas"), function (c) {
    const ch = typeof Chart === "undefined" ? null : Chart.getChart(c);
    if (!ch) return;
    diagram.push({
      id: c.id,
      data: rensa(ch.config.data, [], 0),
      options: rensa(ch.config.options, [], 0),
      skalor: rensa(plockaSkalor(ch), [], 0),
    });
  });
  return diagram;
}

function plockaTabeller() {
  return Array.prototype.map.call(document.querySelectorAll("table"), function (t) {
    return {
      id: t.id || null,
      caption: t.caption ? t.caption.textContent : null,
      rader: Array.prototype.map.call(t.rows, function (r) {
        return Array.prototype.map.call(r.cells, function (c) {
          return { text: c.textContent, tagg: c.tagName, scope: c.getAttribute("scope") };
        });
      }),
    };
  });
}

/* Ett element med sammansatt innehåll bidrar bara med om det är dolt;
   övriga med sin markup. */
function anteckna(text, nyckel, n) {
  const sammansatt = n.querySelector("table, canvas, [id]") !== null;
  text[nyckel] = sammansatt
    ? { dold: n.hidden, innehall: "…tabell, diagram eller egna id:n" }
    : { dold: n.hidden, html: n.innerHTML };
}

/* All text sidan räknat fram, inte en handskriven lista över id:n.
   En sådan lista missade startsidan helt: dess kort fylls i under
   fakta-* och undertext-*, som ingen av de uppräknade väljarna nådde,
   och facit såg täckt ut medan det var tomt.

   Regeln i stället: varje element med ett id, plus meta-raden. De som
   innehåller en tabell, ett diagram eller ett annat id-satt element
   bidrar bara med om de är dolda – deras innehåll fångas redan på annat
   håll, och att ta med det igen skulle dubblera facit utan att täcka
   något nytt. Övriga bidrar med sin markup, så att en ändrad länk i en
   källhänvisning syns och inte bara ändrad text.

   Dolt-läget hör hit: sektion-*, varning och status visas eller göms
   efter vad datat säger, och en sektion som tyst slutar visas är precis
   en sådan regression facit ska fånga. */
function plockaText() {
  const text = {};
  Array.prototype.forEach.call(document.querySelectorAll("[id]"), function (n) {
    anteckna(text, "#" + n.id, n);
  });
  Array.prototype.forEach.call(document.querySelectorAll(".meta-rad"), function (n, i) {
    anteckna(text, ".meta-rad[" + (n.id || i) + "]", n);
  });
  return text;
}

/* Reglagen hör till utfallet. En väljare som fylls på i stället för att
   fyllas om växer varje gång den rörs – precis den bugg som låg ute med
   grön CI hela tiden, eftersom ingen kontroll läste av alternativen. */
function plockaReglage() {
  return Array.prototype.map.call(document.querySelectorAll("select"), function (s) {
    return {
      id: s.id,
      varde: s.value,
      alternativ: Array.prototype.map.call(s.options, function (o) {
        return o.value + "=" + o.textContent;
      }),
    };
  });
}

const I_SIDAN = [rensa, rensaTal, markor, rensaObjekt, plockaSkalor, plockaDiagram,
  plockaTabeller, anteckna, plockaText, plockaReglage];

const PLOCK = "(function () {\n" + I_SIDAN.map(String).join("\n") +
  "\nreturn { diagram: plockaDiagram(), tabeller: plockaTabeller(), " +
  "text: plockaText(), reglage: plockaReglage() };\n})()";

module.exports = { PLOCK, rensa };
