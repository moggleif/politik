/* Kungsbacka i siffror — delade byggstenar för reglagen och läget i
   adressraden (delbara länkar). Läses in efter gemensam-tal.js. Alla
   gemensam-*.js lägger till på samma window.KIS. */
(function () {
  "use strict";

  var K = window.KIS = window.KIS || {};
  var slug = K.slug;

  /* ---------- Väljare ----------
     Fyll en <select> med alternativ. `etikett` styr texten när den
     skiljer sig från värdet.

     fyllValjare *ersätter* det som stod där förut. Det är nästan alltid
     det man vill, och att det inte var så har kostat två gånger: en
     väljare som fylls om vid varje byte – valresultatsidans partiväljare
     när valet byts, slutbetygssidans årväljare när filtret byts – växte
     i stället för att bytas ut, och fylldes med dubbletter. Nu är det
     säkra beteendet förvalet, och att bygga på heter något annat.

     laggTillAlternativ bygger vidare på en väljare som redan har
     alternativ. Ett par väljare görs av två anrop: ett inledande
     "Alla program" och listan sedan. */

  function laggTillAlternativ(valjare, varden, etikett) {
    varden.forEach(function (v) {
      var o = document.createElement("option");
      o.value = v;
      o.textContent = etikett ? etikett(v) : v;
      valjare.appendChild(o);
    });
  }

  function fyllValjare(valjare, varden, etikett) {
    valjare.innerHTML = "";
    laggTillAlternativ(valjare, varden, etikett);
  }

  /* ---------- Läge i adressraden ----------
     Valen i reglagen speglas i adressradens frågesträng, så att en länk
     till sidan ger samma vy. Bakåt/framåt i webbläsaren fungerar genom
     popstate-lyssnaren. */

  function urlLas(nyckel) {
    return new URLSearchParams(window.location.search).get(nyckel);
  }

  function urlSatt(val, ersatt) {
    var p = new URLSearchParams(window.location.search);
    Object.keys(val).forEach(function (k) {
      if (val[k] === null || val[k] === undefined || val[k] === "") p.delete(k);
      else p.set(k, val[k]);
    });
    var q = p.toString();
    var url = window.location.pathname + (q ? "?" + q : "") + window.location.hash;
    try {
      if (ersatt) history.replaceState(null, "", url);
      else history.pushState(null, "", url);
    } catch (e) { /* file://-läge m.m. — valen fungerar ändå, utan delbar länk */ }
  }

  function urlLyssna(fn) {
    window.addEventListener("popstate", function () {
      fn(new URLSearchParams(window.location.search));
    });
  }

  /* Alternativet i väljaren som `sokt` pekar ut, som värde eller som
     slug, eller null. */
  function valdOption(valjare, sokt) {
    if (sokt === null) return null;
    for (var i = 0; i < valjare.options.length; i++) {
      var v = valjare.options[i].value;
      if (v === sokt || slug(v) === sokt) return v;
    }
    return null;
  }

  /* Värdet väljaren ska ha efter bakåt/framåt: det adressraden nämner,
     annars sidans förval, och har förvalet hunnit försvinna ur en
     omfylld väljare får första alternativet duga. */
  function vardeEfterBakat(valjare, sokt, forval) {
    var v = valdOption(valjare, sokt);
    if (v !== null) return v;
    if (valdOption(valjare, forval) !== null) return forval;
    return valjare.options.length ? valjare.options[0].value : "";
  }

  /* Koppla ett <select> till en nyckel i adressraden. Vid start väljs
     värdet ur adressraden om det finns bland alternativen (matchat som
     slug); vid ändring uppdateras adressraden och omritningen körs;
     vid bakåt/framåt ställs reglaget om och omritningen körs.

     Sidans eget förval läses innan adressraden får säga sitt. Det
     behövs när besökaren går bakåt till en adress som inte nämner
     reglaget: då är det förvalet som gäller, inte första alternativet.
     Ämnessidan förvalde Matematik men hade Bild först i listan, så
     bakåtknappen landade på Bild medan en färsk laddning av samma
     adress gav Matematik – samma länk, två vyer. */
  function kopplaValjare(valjare, nyckel, ritaOm) {
    var forval = valjare.value;
    var start = valdOption(valjare, urlLas(nyckel));
    if (start !== null) valjare.value = start;

    valjare.addEventListener("change", function () {
      var o = {};
      o[nyckel] = valjare.value ? slug(valjare.value) : null;
      urlSatt(o);
      ritaOm();
    });
    urlLyssna(function (p) {
      var nytt = vardeEfterBakat(valjare, p.get(nyckel), forval);
      if (valjare.value === nytt) return;
      valjare.value = nytt;
      ritaOm();
    });
  }

  K.urlLas = urlLas;
  K.urlSatt = urlSatt;
  K.urlLyssna = urlLyssna;
  K.fyllValjare = fyllValjare;
  K.laggTillAlternativ = laggTillAlternativ;
  K.kopplaValjare = kopplaValjare;
})();
