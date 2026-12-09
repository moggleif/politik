/* Elevenkäter i Kungsbackas skolor — jämförelsen mellan skolor. Alla
   enkater-filer delar läget och hjälparna genom window.ENKATSIDA. */
(function () {
  "use strict";

  var K = window.KIS;
  var el = K.el;
  var esc = K.esc;
  var S = window.ENKATSIDA;
  var L = S.lage;
  var serierFor = S.serierFor;
  var punktI = S.punktI;
  var vard = S.vard;
  var svagNot = S.svagNot;
  var stilar = S.stilar;
  var segmentSerier = S.segmentSerier;
  var diagramOptions = S.diagramOptions;
  var brottText = S.brottText;

  /* ---------- Jämförelse ---------- */

  function jamforSkolor(grupp, omrade) {
    return L.data.skolor.filter(function (s) {
      return serierFor(s.id, grupp, "SI").some(function (x) { return x.omrade === omrade; });
    });
  }

  function valdaJamfor() {
    var rutor = el("jamforval-rutor").querySelectorAll("input[type=checkbox]");
    var ids = [];
    Array.prototype.forEach.call(rutor, function (r) {
      if (r.checked) ids.push(r.value);
    });
    return ids;
  }

  function uppdateraJamforAntal() {
    var rutor = el("jamforval-rutor").querySelectorAll("input[type=checkbox]");
    el("jamforval-antal").textContent = valdaJamfor().length + " av " + rutor.length +
      " skolor visas";
  }

  var MARKE = {
    circle: "●", rect: "■", triangle: "▲", rectRot: "◆",
    cross: "✚", crossRot: "✖", star: "★"
  };

  function jamforKryss(s, valda) {
    var kryss = document.createElement("input");
    kryss.type = "checkbox";
    kryss.id = "jamfor-" + s.id;
    kryss.value = s.id;
    kryss.checked = valda.indexOf(s.id) !== -1;
    kryss.addEventListener("change", function () {
      K.urlSatt({ jamfor: valdaJamfor().join(",") || "ingen" });
      ritaJamforDiagram();
    });
    return kryss;
  }

  /* Namnet med seriens märke i dess färg, så att rutan går att para med
     linjen. */
  function jamforEtikett(s, kryss, stil) {
    var etikett = document.createElement("label");
    etikett.htmlFor = kryss.id;
    var marke = document.createElement("span");
    marke.setAttribute("aria-hidden", "true");
    marke.style.color = stil.farg;
    marke.textContent = (MARKE[stil.punkt] || MARKE.circle) + " ";
    etikett.appendChild(marke);
    etikett.appendChild(document.createTextNode(s.namn));
    return etikett;
  }

  function byggJamforRutor(skolor, valda) {
    var plats = el("jamforval-rutor");
    plats.innerHTML = "";
    skolor.forEach(function (s, i) {
      var ruta = document.createElement("div");
      ruta.className = "distriktval-ruta";
      var kryss = jamforKryss(s, valda);
      ruta.appendChild(kryss);
      ruta.appendChild(jamforEtikett(s, kryss, K.serieStilPunkt(i)));
      plats.appendChild(ruta);
    });
    L.jamforRuta = skolor.map(function (s) { return { id: s.id, namn: s.namn }; });
  }

  /* Skolorna som är förvalda: de i adressen (?jamfor=) som finns i
     urvalet, inga vid "ingen" och annars de fyra första. */
  function forvalda(skolor, url) {
    if (url === "ingen") return [];
    if (!url) return skolor.slice(0, 4).map(function (s) { return s.id; });
    return url.split(",").filter(function (id) {
      return skolor.some(function (s) { return s.id === id; });
    });
  }

  function ritaJamfor() {
    var skolor = jamforSkolor(el("jamforgrupp-valjare").value, el("omrade-valjare").value);
    byggJamforRutor(skolor, forvalda(skolor, K.urlLas("jamfor")));
    ritaJamforDiagram();
  }

  /* Serierna för de valda skolorna i området, och kommunens. Har en
     skola flera serier i området streckas de efter den första. */
  function jamforLinjer(grupp, omrade, valda) {
    var linjer = [];
    function iOmradet(id) {
      return serierFor(id, grupp, "SI").filter(function (s) { return s.omrade === omrade; });
    }
    L.jamforRuta.forEach(function (rad, i) {
      if (valda.indexOf(rad.id) === -1) return;
      var stil = K.serieStilPunkt(i), serier = iOmradet(rad.id);
      serier.forEach(function (s, j) {
        linjer.push({ etikett: rad.namn + (serier.length > 1 ? " – " + s.serie : ""), serie: s,
          stil: { farg: stil.farg, punkt: stil.punkt, streck: j ? [7, 4] : [], bredd: 2, radie: 4 } });
      });
    });
    var kom = iOmradet("kungsbacka");
    kom.forEach(function (s) {
      linjer.push({ etikett: "Kungsbacka kommun" + (kom.length > 1 ? " – " + s.serie : ""),
        serie: s, stil: stilar().kommunSI, kommun: true });
    });
    return linjer;
  }

  function jamforTabell(linjer) {
    return "<thead><tr><th scope=\"col\">Skola</th>" +
      L.ar.map(function (a) { return "<th scope=\"col\">" + esc(a) + "</th>"; }).join("") +
      "</tr></thead><tbody>" + linjer.map(function (l) {
        return "<tr><th scope=\"row\">" + esc(l.etikett) + "</th>" + L.ar.map(function (a) {
          var pt = punktI(l.serie, a);
          return "<td>" + (pt ? esc(vard(pt[1])) : "&ndash;") + "</td>";
        }).join("") + "</tr>";
      }).join("") + "</tbody>";
  }

  /* Kommunens linje har inga brott utskrivna i källraden. */
  function jamforKalla(grupp, omrade, linjer) {
    return "Källa: Skolinspektionens Skolenkät, " +
      (L.grupp[grupp] ? L.grupp[grupp].namn.toLowerCase() : "") + ", " +
      (L.omrade[omrade] || omrade).toLowerCase() + ". " +
      brottText(linjer.filter(function (l) { return !l.kommun; }).map(function (l) {
        return { etikett: l.etikett, brott: l.serie.brott };
      }));
  }

  function ritaJamforDiagram() {
    var grupp = el("jamforgrupp-valjare").value;
    var omrade = el("omrade-valjare").value;
    uppdateraJamforAntal();
    var linjer = jamforLinjer(grupp, omrade, valdaJamfor());
    var dataset = [];
    linjer.forEach(function (l) {
      dataset = dataset.concat(segmentSerier(l.serie, l.etikett, l.stil));
    });
    var chart = K.rita("diagram-jamfor", {
      type: "line",
      data: { labels: L.ar.map(String), datasets: dataset },
      options: diagramOptions("Index 0–10")
    }, 420);
    K.aktiveraToning(chart, true);
    el("kalla-jamfor").textContent = jamforKalla(grupp, omrade, linjer);
    K.sattDataNot("not-jamfor", svagNot(grupp));
    el("tabell-jamfor").innerHTML = jamforTabell(linjer);
  }

  function fyllOmradeValjare() {
    var grupp = el("jamforgrupp-valjare").value;
    var finns = {};
    L.data.skolor.forEach(function (s) {
      serierFor(s.id, grupp, "SI").forEach(function (x) { finns[x.omrade] = true; });
    });
    var val = el("omrade-valjare").value;
    var lista = L.data.omraden.filter(function (o) { return finns[o.id]; }).map(function (o) { return o.id; });
    K.fyllValjare(el("omrade-valjare"), lista, function (id) { return L.omrade[id]; });
    if (lista.indexOf(val) !== -1) el("omrade-valjare").value = val;
  }

  S.forvalda = forvalda;
  S.ritaJamfor = ritaJamfor;
  S.fyllOmradeValjare = fyllOmradeValjare;
})();
