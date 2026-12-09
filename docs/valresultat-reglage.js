/* Valresultat per valdistrikt — reglagen: distrikten, partierna och
   omritningen av allt. Alla valresultat-filer delar läget och hjälparna
   genom window.VALSIDA (#123). */
(function () {
  "use strict";

  var K = window.KIS;
  var el = K.el;
  var esc = K.esc;
  var A = window.VALADRESS;
  var S = window.VALSIDA;
  var L = S.lage;
  var MAX_PARTIER = S.MAX_PARTIER;
  var valdaSlugar = S.valdaSlugar;
  var ritaAndel = S.ritaAndel;
  var ritaTreVal = S.ritaTreVal;
  var ritaPartier = S.ritaPartier;
  var ritaForandring = S.ritaForandring;
  var ritaTabell = S.ritaTabell;
  var ritaEnskilda = S.ritaEnskilda;
  var kortSagt = S.kortSagt;

  /* ---------- Reglagen ---------- */

  /* Översättningen mellan adressraden och urvalen bor i
     valresultat-adress.js (#65). */
  function laesUrlDistrikt() {
    L.valda = A.lasDistrikt(L.data, K.urlLas("distrikt"));
  }

  function urlDistriktVarde() {
    return A.distriktVarde(L.data, L.valda);
  }

  function laesUrlPartier() {
    L.valdaPartier = A.lasPartier(L.data, K.urlLas("partier"), MAX_PARTIER);
  }

  function urlPartierVarde() {
    return A.partierVarde(L.data, L.valdaPartier);
  }

  function byggDistriktRutor() {
    var plats = el("distriktval-rutor");
    plats.innerHTML = L.data.distrikt.map(function (d) {
      var id = "d-" + d.slug;
      return '<div class="distriktval-ruta">' +
        '<input type="checkbox" id="' + esc(id) + '" value="' + esc(d.slug) + '">' +
        '<label for="' + esc(id) + '">' + esc(d.namn) + "</label></div>";
    }).join("");
    plats.addEventListener("change", function (e) {
      if (!e.target.matches("input[type=checkbox]")) return;
      if (e.target.checked) L.valda[e.target.value] = true;
      else delete L.valda[e.target.value];
      K.urlSatt({ distrikt: urlDistriktVarde() });
      ritaAllt();
    });
  }

  function byggPartiRutor() {
    var plats = el("partival-rutor");
    plats.innerHTML = L.data.partier.map(function (p) {
      var id = "p-" + K.slug(p.kod);
      return '<div class="distriktval-ruta">' +
        '<input type="checkbox" id="' + esc(id) + '" value="' + esc(p.kod) + '">' +
        '<label for="' + esc(id) + '">' + esc(p.namn) + "</label></div>";
    }).join("");
    plats.addEventListener("change", function (e) {
      if (!e.target.matches("input[type=checkbox]")) return;
      if (e.target.checked) {
        if (Object.keys(L.valdaPartier).length >= MAX_PARTIER) {
          e.target.checked = false;
          return;
        }
        L.valdaPartier[e.target.value] = true;
      } else {
        delete L.valdaPartier[e.target.value];
      }
      K.urlSatt({ partier: urlPartierVarde() });
      speglaPartiRutor();
      ritaPartier();
      ritaEnskilda();
    });
  }

  function speglaDistriktRutor() {
    var rutor = el("distriktval-rutor").querySelectorAll("input[type=checkbox]");
    Array.prototype.forEach.call(rutor, function (r) {
      r.checked = !!L.valda[r.value];
    });
    var n = valdaSlugar().length;
    el("distriktval-antal").textContent = n
      ? n + " av " + L.data.distrikt.length + " distrikt markerade"
      : "Inget distrikt markerat – visar hela kommunen";
    /* Listan med alla distrikt är lång och ligger hopfälld, så att
       resultatet börjar direkt under reglagen. Kommer besökaren hit via
       en länk som redan markerat distrikt ska hen få se vilka: då fälls
       den ut. Har hen fällt ut den själv stängs den aldrig igen. */
    var fall = el("distriktval-fall");
    if (fall && n && !fall.dataset.rord) fall.open = true;
  }

  function speglaPartiRutor() {
    var fullt = Object.keys(L.valdaPartier).length >= MAX_PARTIER;
    var rutor = el("partival-rutor").querySelectorAll("input[type=checkbox]");
    Array.prototype.forEach.call(rutor, function (r) {
      r.checked = !!L.valdaPartier[r.value];
      r.disabled = fullt && !r.checked;
    });
  }

  function ritaAllt() {
    speglaDistriktRutor();
    speglaPartiRutor();
    ritaAndel();
    ritaTreVal();
    ritaForandring();
    ritaPartier();
    ritaEnskilda();
    ritaTabell();
    kortSagt();
  }

  S.laesUrlDistrikt = laesUrlDistrikt;
  S.urlDistriktVarde = urlDistriktVarde;
  S.laesUrlPartier = laesUrlPartier;
  S.byggDistriktRutor = byggDistriktRutor;
  S.byggPartiRutor = byggPartiRutor;
  S.ritaAllt = ritaAllt;
})();
