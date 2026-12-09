/* Startsidan — det som alla kort delar: raden i faktalistan, att fylla
   listan och undertexterna, och senaste posten med ett värde. Varje kort
   har en ren funktion som räknar fram kortets rader och texter ur datat
   (index-befolkning.js till index-val.js), och index.js hämtar filerna
   och skriver korten. Alla index-filer delar funktionerna genom
   window.STARTSIDA. */
(function () {
  "use strict";

  var K = window.KIS;
  var el = K.el;

  var S = window.STARTSIDA = {};

  function rad(etikett, varde) {
    return "<li>" + etikett + ": <span class=\"siffra\">" + varde + "</span></li>";
  }

  function fyll(id, rader) {
    var lista = id ? el(id) : null;
    if (!lista || !rader.length) return;
    lista.innerHTML = rader.join("");
    lista.hidden = false;
  }

  /* Skriver ett kort: faktalistan och undertexterna (id -> text). Ett
     kort utan underlag (null) lämnar sidans beskrivande text orörd. */
  function visaKort(faktaId, kort) {
    if (!kort) return;
    fyll(faktaId, kort.rader);
    Object.keys(kort.texter).forEach(function (id) {
      el(id).textContent = kort.texter[id];
    });
  }

  /* Senaste post i en lista som faktiskt har ett värde i fältet – inte
     bara sista arrayelementet, som kan sakna data. */
  function sistaMed(lista, falt) {
    for (var i = lista.length - 1; i >= 0; i--) {
      if (lista[i][falt] !== null && lista[i][falt] !== undefined) {
        return lista[i];
      }
    }
    return null;
  }

  S.rad = rad;
  S.visaKort = visaKort;
  S.sistaMed = sistaMed;
})();
