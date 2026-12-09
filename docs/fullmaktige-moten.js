/* Kommunfullmäktiges möten — tabellen över alla möten, där källorna
   inte stämmer överens, och ett mötes dagordning. */
(function () {
  "use strict";

  var K = window.KIS;
  var S = window.FMSIDA;
  var el = K.el;
  var talSv = K.talSv;
  var esc = K.esc;
  var visa = K.visaTal;
  var datumSv = K.datumSv;
  var langd = S.langd;
  var lank = S.lank;

  function inspelningar(m) {
    var lankar = [];
    if (m.screen9) lankar.push(lank(m.screen9.url, "Screen9"));
    if (m.youtube) lankar.push(lank(m.youtube.url, "YouTube"));
    return lankar.length ? lankar.join(" · ") : "Ingen inspelning länkad";
  }

  function tal(v) { return visa(v === undefined ? null : v); }

  function motesrad(m) {
    var s9 = m.screen9 || {};
    return "<tr><th scope=\"row\">" + esc(datumSv(m.datum)) + "</th><td>" +
      langd(m.sekunder) + "</td><td>" +
      tal(s9.antalArenden) + "</td><td>" +
      tal(s9.antalInlagg) + "</td><td>" +
      visa(m.youtube ? m.youtube.visningar : null) + "</td><td>" +
      inspelningar(m) + "</td></tr>";
  }

  function anmarkning(a) {
    if (a.slag === "kommunlank") {
      return "Kommunens länk för mötet <strong>" + esc(datumSv(a.datum)) +
        "</strong> leder till inspelningen av mötet " + esc(datumSv(a.lederTill)) +
        ". Någon egen inspelning av mötet " + esc(datumSv(a.datum)) + " är inte länkad.";
    }
    return "YouTube-videon av mötet <strong>" + esc(datumSv(a.datum)) +
      "</strong> har det datumet i titeln, men sändes enligt YouTube den " +
      esc(datumSv(a.sandningsdatum)) + ".";
  }

  /* Där källorna inte stämmer överens: kommunens länkar, YouTubes datum
     och dolda videor i spellistan. */
  function motenasNoter() {
    var data = S.data;
    var noter = data.anmarkningar.map(anmarkning);
    if (data.youtubeAngivet > data.youtubeSynliga) {
      noter.push("Spellistan på YouTube anger " + esc(data.youtubeAngivet) +
        " videor, men bara " + esc(data.youtubeSynliga) + " går att se. Resten är " +
        "dolda eller privata och finns inte med här.");
    }
    if (!noter.length) return "";
    return "<p><strong>Där källorna inte stämmer överens</strong></p><ul>" +
      noter.map(function (n) { return "<li>" + n + "</li>"; }).join("") + "</ul>";
  }

  function ritaMoten() {
    el("tabell-moten").innerHTML =
      S.huvud(["Möte", "Längd", "Ärenden", "Inlägg", "Visningar på YouTube", "Inspelning"]) +
      "<tbody>" + S.data.moten.slice().reverse().map(motesrad).join("") + "</tbody>";
    el("kalla-moten").textContent = "Källa: Kungsbacka kommun, Screen9 och YouTube, hämtat " +
      S.data.hamtad.kommunsidan + ".";
    K.sattDataNot("not-moten", motenasNoter());
  }

  /* ---------- Ett mötes dagordning ----------
     Sidans enda reglage är mötet vars dagordning visas. */

  function arendeRad(a) {
    return "<tr><td>" + (a.titel === null ? "<em>Före första ärendet</em>" : esc(a.titel)) +
      "</td><td>" + S.klocka(a.start) + "</td><td>" + visa(a.inlagg) + "</td></tr>";
  }

  function ritaArenden() {
    var vald = el("mote-valjare").value;
    var m = S.motenMedArenden().filter(function (x) { return x.datum === vald; })[0];
    if (!m) return;
    var s = m.screen9;
    el("mote-lank").innerHTML = "Mötet " + esc(datumSv(m.datum)) + ": " +
      esc(talSv(s.antalArenden)) + " ärenden och " + esc(talSv(s.antalInlagg)) +
      " inlägg på " + langd(s.sekunder) + ". " + lank(s.url, "Se inspelningen på Screen9") + ".";
    el("tabell-arenden").innerHTML =
      S.huvud(["Ärende", "Börjar i inspelningen", "Inlägg"]) +
      "<tbody>" + s.arenden.map(arendeRad).join("") + "</tbody>";
  }

  S.anmarkning = anmarkning;
  S.motenasNoter = motenasNoter;
  S.ritaMoten = ritaMoten;
  S.ritaArenden = ritaArenden;
})();
