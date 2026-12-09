/* Startsidan — kortet om förtidsröstningen inför valet 2026. Alla
   index-filer delar funktionerna genom window.STARTSIDA. */
(function () {
  "use strict";

  var K = window.KIS;
  var talSv = K.talSv;
  var esc = K.esc;
  var S = window.STARTSIDA;
  var rad = S.rad;

  /* Senaste dagen som är klar: dagen som pågår räknas inte, dess siffra
     är ofullständig. */
  function sistaKlaraDag(dagar, idag) {
    var klara = dagar.filter(function (d) { return d.datum < idag; });
    return klara[klara.length - 1] || null;
  }

  /* Förra valets dag med lika många dagar kvar, eller null. */
  function sammaPunkt(da, kvar) {
    if (!da) return null;
    return da.dagar.filter(function (d) { return d.kvar === kvar; }).pop() || null;
  }

  function valRader(data, sista, rb) {
    var daVid = sammaPunkt(data.forra ? data.val[String(data.forra)] : null, sista.kvar);
    return [
      rad("Förtidsröster t.o.m. " + esc(sista.datum),
        talSv(sista.ack) + (rb ? " av " + talSv(rb) + " röstberättigade" : "")),
      daVid ? rad(esc(data.forra) + " vid samma punkt (" + sista.kvar + " dagar kvar)",
        talSv(daVid.ack) + " (" + K.medTecken(sista.ack - daVid.ack) + ")") : null,
      rb ? rad("Andel av de röstberättigade i riksdagsvalet",
        talSv(100 * sista.ack / rb, 1) + " %") : null
    ].filter(function (r) { return r !== null; });
  }

  function valUndertext(data, nu) {
    return nu.klart
      ? "Hela perioden " + nu.forstaDag + "–" + nu.valdag + ", jämförd med " + data.forra + "."
      : "Uppdaterades senast " + String(data.senastUppdaterad).replace("T", " kl. ").slice(0, 20) +
        "; preliminära siffror från Valmyndigheten.";
  }

  function valKort(data, idag) {
    var nu = data && data.val ? data.val[String(data.aktuellt)] : null;
    if (!nu || !nu.dagar || !nu.dagar.length) return null;
    var sista = sistaKlaraDag(nu.dagar, idag);
    if (!sista) return null;
    var rb = nu.rostberattigade && nu.rostberattigade.riksdag;
    return { rader: valRader(data, sista, rb),
      texter: { "undertext-val": valUndertext(data, nu) } };
  }

  S.valKort = valKort;
})();
