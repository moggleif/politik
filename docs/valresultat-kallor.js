/* Valresultat per valdistrikt — källorna och metadataraden. Alla
   valresultat-filer delar läget och hjälparna genom window.VALSIDA
   (#123). */
(function () {
  "use strict";

  var K = window.KIS;
  var el = K.el;
  var talSv = K.talSv;
  var esc = K.esc;
  var sakerUrl = K.sakerUrl;
  var V = window.VALUPPSLAG;
  var valetFor = V.valetFor;
  var S = window.VALSIDA;
  var L = S.lage;
  var MAX_LINJER = S.MAX_LINJER;
  var MAX_PARTIER = S.MAX_PARTIER;
  var ar = S.ar;

  /* ---------- Källor och metadata ---------- */

  function visaKallor() {
    var rader = ar().map(function (a) {
      var k = L.data.kalla[String(a)];
      if (!k) return "";
      var url = sakerUrl(k.kallaUrl);
      return "<li>" + a + ": " +
        (url ? '<a href="' + esc(url) + '">' + esc(k.kalla) + "</a>"
          : esc(k.kalla)) +
        (k.hamtad ? " (hämtad " + esc(k.hamtad) + ")" : "") + "</li>";
    });
    Object.keys(L.data.kallaJamforbarhet || {}).sort().forEach(function (nyckel) {
      var k = L.data.kallaJamforbarhet[nyckel];
      var url = sakerUrl(k.kallaUrl);
      rader.push("<li>Jämförbarhet " + esc(nyckel.replace("-", "–")) + ": " +
        (url ? '<a href="' + esc(url) + '">' + esc(k.kalla) + "</a>"
          : esc(k.kalla)) + "</li>");
    });
    el("lista-kallor").innerHTML = rader.join("");
  }

  function visaTroskel() {
    var troskel = L.data.troskelProcent;
    var egna = L.data.partier.filter(function (p) { return p.kod !== "ÖVR"; });
    el("forklaring-partier").innerHTML =
      "Redovisade partier är de " + egna.length + " som någon gång nått över " +
      talSv(troskel, 0) + "&nbsp;% av rösterna i kommunen. Resten ligger " +
      "samlade i <strong>övriga partier</strong>. Högst " + MAX_PARTIER +
      " serier ritas samtidigt, så att varje parti kan skiljas från de " +
      "andra på både färg och punktform &ndash; kryssa ur ett parti för " +
      "att få plats med ett annat.";
    el("om-troskel").innerHTML =
      "<strong>Partier under " + talSv(troskel, 0) + "&nbsp;%.</strong> " +
      "Ett parti redovisas för sig om det någon gång i de fem valen nått " +
      "över " + talSv(troskel, 0) + "&nbsp;% av de giltiga rösterna i hela " +
      "kommunen. I Kungsbacka är det " + egna.length + " partier. Övriga " +
      "ligger samlade under <em>övriga partier</em> &ndash; samma restpost " +
      "som Valmyndighetens egna filer använder &ndash; så att partiernas " +
      "röster fortfarande summerar till antalet giltiga. Deras siffror " +
      "finns kvar oavkortat i " +
      '<a href="https://github.com/moggleif/politik/tree/main/data/' +
      esc(valetFor(L.data.valNyckel).mapp) + '">datat i repot</a>.';
  }

  function visaRakning() {
    var prel = L.data.rakningstillfalle || {};
    var preliminara = Object.keys(prel).filter(function (a) {
      return prel[a] !== "slutlig";
    });
    var rad = el("om-rakning");
    rad.hidden = !preliminara.length;
    if (!preliminara.length) return;
    rad.innerHTML = "<strong>" + esc(preliminara.join(", ")) +
      " är en preliminär räkning.</strong> Den innehåller bara de partier " +
      "Valmyndigheten räknar på valkvällen, inte de minsta, och de sent " +
      "inkomna förtidsrösterna och brevrösterna är ännu inte med. Antalet " +
      "röster är därför för lågt, och andelarna kan ändras när den " +
      "slutliga räkningen är klar.";
  }

  function visaDistriktnoter() {
    var nedlagda = L.data.nedlagda || [];
    K.sattDataNot("not-distrikt", nedlagda.length
      ? "Listan visar de " + L.data.distrikt.length + " valdistrikt som fanns i " +
        "det senaste valet. " +
        nedlagda.map(function (d) {
          return esc(d.namn) + " fanns till och med " + d.sistaVal;
        }).join(", ") +
        " och finns inte som egen rad, men ingår i kommunens siffror."
      : "");
    el("forklaring-distriktval").textContent =
      "Varje markerat distrikt får dessutom en egen linje i diagrammet " +
      "nedanför och ett eget diagram med alla partier längre ned, så länge " +
      "högst " + MAX_LINJER + " distrikt är markerade. Fler linjer än så " +
      "går inte att läsa i samma bild, och då ritas bara gruppen och " +
      "kommunen.";
  }

  function visaOm() {
    visaTroskel();
    visaRakning();
    visaDistriktnoter();
    el("om-uppdaterad").textContent =
      "Senast uppdaterad: " + L.data.senastUppdaterad + ".";
  }

  S.visaKallor = visaKallor;
  S.visaOm = visaOm;
})();
