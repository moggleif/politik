/* Grundskolorna i årskurs 9 — kryssrutorna för skolorna. Alla
   grundskolor-filer delar läget och hjälparna genom window.SKOLSIDA. */
(function () {
  "use strict";

  var K = window.KIS;
  var el = K.el;
  var S = window.SKOLSIDA;
  var L = S.lage;
  var snittStil = S.snittStil;

  function uppdateraKopplingar(chart) {
    var index = {};
    chart.data.datasets.forEach(function (ds, i) {
      if (!ds.koppling) index[ds.skolId] = i;
    });
    chart.data.datasets.forEach(function (ds, i) {
      if (!ds.koppling) return;
      chart.setDatasetVisibility(i,
        chart.isDatasetVisible(index[ds.fran]) && chart.isDatasetVisible(index[ds.till]));
    });
  }

  /* Skolorna väljs med riktiga kryssrutor under väljarna, inte i
     diagrammets teckenförklaring: Chart.js släpper de poster som inte
     ryms, och med en tjugotal skolor försvann några – då gick de inte att
     välja alls. Markören framför namnet har linjens färg och punktform.
     Färgen sätts via style-egenskapen i DOM:en; sidans CSP tillåter inte
     style-attribut i markup. */
  var MARKE = {
    circle: "\u25CF", rect: "\u25A0", triangle: "\u25B2", rectRot: "\u25C6",
    cross: "\u271A", crossRot: "\u2716", star: "\u2605"
  };

  function uppdateraSkolval() {
    var rutor = el("skolval-rutor").querySelectorAll("input[type=checkbox]");
    var pa = 0;
    Array.prototype.forEach.call(rutor, function (r) { if (r.checked) pa++; });
    el("skolval-antal").textContent = pa + " av " + rutor.length + " skolor visas";
  }

  /* En kryssruta med linjens markör framför skolans namn. */
  function skolruta(s) {
    var stil = s.stil;
    var ruta = document.createElement("div");
    ruta.className = "distriktval-ruta";
    var ruta_id = "skola-" + s.id;
    var kryss = document.createElement("input");
    kryss.type = "checkbox";
    kryss.id = ruta_id;
    kryss.checked = !L.dolda[s.id];
    kryss.addEventListener("change", function () { vaxlaSkola(s.id, kryss.checked); });
    var etikett = document.createElement("label");
    etikett.htmlFor = ruta_id;
    var marke = document.createElement("span");
    marke.setAttribute("aria-hidden", "true");
    marke.style.color = stil.farg;
    marke.textContent = (MARKE[stil.punkt] || MARKE.circle) + " ";
    etikett.appendChild(marke);
    etikett.appendChild(document.createTextNode(s.namn));
    ruta.appendChild(kryss);
    ruta.appendChild(etikett);
    return ruta;
  }

  function ritaSkolval(skolor) {
    var plats = el("skolval-rutor");
    plats.innerHTML = "";
    var poster = skolor.map(function (s) {
      return { id: s.id, namn: s.namn, stil: K.serieStilPunkt(L.stilnr[s.id]) };
    }).concat(L.data.snitt.map(function (s, i) {
      return { id: s.id, namn: s.namn + " (snitt)", stil: snittStil(i) };
    }));
    poster.forEach(function (s) { plats.appendChild(skolruta(s)); });
    uppdateraSkolval();
  }

  function vaxlaSkola(id, synlig) {
    L.dolda[id] = !synlig;
    var chart = K.diagramFor("diagram-trend");
    if (chart) {
      chart.data.datasets.forEach(function (ds, i) {
        if (!ds.koppling && ds.skolId === id) chart.setDatasetVisibility(i, synlig);
      });
      uppdateraKopplingar(chart);
      chart.update();
    }
    uppdateraSkolval();
  }

  S.ritaSkolval = ritaSkolval;
})();
