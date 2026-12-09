/* Kungsbacka i siffror — delade byggstenar för tabellerna (sortering,
   CSV-nedladdning och kopiering). Läses in efter gemensam-tal.js och
   aktiverar sig själv när DOM:en är klar; observern fångar tabeller som
   byggs senare. Alla gemensam-*.js lägger till på samma window.KIS. */
(function () {
  "use strict";

  var K = window.KIS = window.KIS || {};
  var slug = K.slug;

  /* ---------- Tabellverktyg ----------
     Alla tabeller under "Visa siffrorna som tabell" blir sorterbara och
     får knappar för att ladda ner som CSV och kopiera. Tabellerna ritas
     om när användaren byter val, så dekorationen görs via delegerade
     händelser plus en observer som sätter attributen på nya tabeller. */

  function cellvarde(cell) {
    var text = cell.textContent.replace(/\u00a0/g, " ").trim();
    if (text === "" || text === "–" || text === "–" || text === ".." || text === "×") {
      return { saknas: true, text: text };
    }
    var m = text.replace(/−/g, "-").replace(/(\d)\s+(\d)/g, "$1$2")
      .match(/-?\d+(?:,\d+)?/);
    if (m) return { tal: parseFloat(m[0].replace(",", ".")), text: text };
    return { text: text };
  }

  function sorteraTabell(th) {
    var thead = th.closest("thead");
    var tbody = thead && thead.nextElementSibling;
    if (!tbody || tbody.tagName !== "TBODY") return;
    var kol = th.cellIndex;
    var sortering = th.getAttribute("aria-sort") === "ascending" ? "descending" : "ascending";
    var stigande = sortering === "ascending";

    Array.prototype.forEach.call(thead.querySelectorAll("th"), function (o) {
      o.setAttribute("aria-sort", o === th ? sortering : "none");
    });

    var rader = Array.prototype.slice.call(tbody.rows);
    rader.map(function (rad, i) { return { rad: rad, i: i, v: cellvarde(rad.cells[kol] || rad.cells[0]) }; })
      .sort(function (a, b) {
        /* Saknade värden sist, oavsett riktning */
        if (a.v.saknas !== b.v.saknas) return a.v.saknas ? 1 : -1;
        var r;
        if (a.v.tal !== undefined && b.v.tal !== undefined) r = a.v.tal - b.v.tal;
        else r = a.v.text.localeCompare(b.v.text, "sv");
        if (r === 0) return a.i - b.i;
        return stigande ? r : -r;
      })
      .forEach(function (p) { tbody.appendChild(p.rad); });
  }

  function tabellTillText(tabell, skilje) {
    var rader = [];
    Array.prototype.forEach.call(tabell.rows, function (rad) {
      var celler = Array.prototype.map.call(rad.cells, function (c) {
        var t = c.textContent.replace(/\u00a0/g, " ").replace(/\s+/g, " ").trim();
        /* En cell som inleds med =, + eller @ skulle kunna tolkas som
           formel när filen öppnas i ett kalkylprogram; neutralisera med en
           inledande apostrof. Det träffar också förändringar som "+1,5"
           (K.medTecken), och det är priset för att aldrig släppa igenom en
           formel. */
        if (/^[=+@]/.test(t)) t = "'" + t;
        if (skilje === ";" && /[";\n]/.test(t)) t = '"' + t.replace(/"/g, '""') + '"';
        return t;
      });
      rader.push(celler.join(skilje));
    });
    return rader.join("\r\n");
  }

  function filnamnFor(tabell) {
    var bas = slug(document.title.split("–")[0].split("|")[0]) || "tabell";
    var id = tabell.id || (tabell.closest("section") ? tabell.closest("section").id : "");
    return bas + (id ? "-" + slug(id.replace(/^tabell-|^sektion-/, "")) : "") + ".csv";
  }

  function laddaNerCsv(tabell) {
    var csv = "﻿" + tabellTillText(tabell, ";");
    var blob = new Blob([csv], { type: "text/csv;charset=utf-8" });
    var a = document.createElement("a");
    a.href = URL.createObjectURL(blob);
    a.download = filnamnFor(tabell);
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
    setTimeout(function () { URL.revokeObjectURL(a.href); }, 5000);
  }

  function kopieraTabell(tabell, knapp) {
    var text = tabellTillText(tabell, "\t");
    function klart(ok) {
      var gammal = knapp.textContent;
      knapp.textContent = ok ? "Kopierad ✓" : "Kunde inte kopiera";
      setTimeout(function () { knapp.textContent = gammal; }, 2000);
    }
    if (navigator.clipboard && navigator.clipboard.writeText) {
      navigator.clipboard.writeText(text).then(function () { klart(true); },
        function () { klart(false); });
    } else { klart(false); }
  }

  function dekoreraTabeller() {
    Array.prototype.forEach.call(
      document.querySelectorAll("details .tabell-rull table"),
      function (tabell) {
        var thead = tabell.querySelector("thead");
        if (!thead || tabell.tBodies.length === 0) return;
        Array.prototype.forEach.call(tabell.querySelectorAll("thead th"), function (th) {
          if (th.hasAttribute("aria-sort")) return;
          /* En sorterbar kolumnrubrik ska behålla sin columnheader-roll:
             role="button" skulle skriva över den, och aria-sort är inte
             tillåtet på en knapp – skärmläsaren tappar då både
             tabellsemantiken och sorteringsordningen. Tabb når rubriken
             via tabindex, och Enter/mellanslag sorterar (se keydown). */
          th.setAttribute("aria-sort", "none");
          th.setAttribute("tabindex", "0");
          th.title = "Sortera på " + th.textContent.trim();
        });
        var rull = tabell.closest(".tabell-rull");
        if (rull && !rull.parentElement.querySelector(".tabell-knappar")) {
          var rad = document.createElement("div");
          rad.className = "tabell-knappar";
          rad.innerHTML =
            '<button type="button" data-verktyg="csv">Ladda ner som CSV</button>' +
            '<button type="button" data-verktyg="kopiera">Kopiera tabellen</button>' +
            '<span class="tabell-tips">Klicka på en kolumnrubrik för att sortera.</span>';
          rull.parentElement.insertBefore(rad, rull.nextSibling);
        }
      });
  }

  function aktiveraTabellverktyg() {
    dekoreraTabeller();
    new MutationObserver(dekoreraTabeller)
      .observe(document.body, { childList: true, subtree: true });

    document.addEventListener("click", function (e) {
      var knapp = e.target.closest && e.target.closest(".tabell-knappar button");
      if (knapp) {
        var tabell = knapp.parentElement.parentElement.querySelector(".tabell-rull table");
        if (!tabell) return;
        if (knapp.dataset.verktyg === "csv") laddaNerCsv(tabell);
        else kopieraTabell(tabell, knapp);
        return;
      }
      var th = e.target.closest && e.target.closest("details .tabell-rull thead th");
      if (th) sorteraTabell(th);
    });
    document.addEventListener("keydown", function (e) {
      if (e.key !== "Enter" && e.key !== " ") return;
      var th = e.target.closest && e.target.closest("details .tabell-rull thead th");
      if (th) { e.preventDefault(); sorteraTabell(th); }
    });
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", aktiveraTabellverktyg);
  } else { aktiveraTabellverktyg(); }
})();
