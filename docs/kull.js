/* Från antagning till examen – läser docs/data-kull.json och ritar
   panelerna. En kull är antagningen år X ställd mot avgångseleverna år
   X+3 för samma program. Parningen görs i scripts/build_kull.py.

   Sidans delar ligger i kull-paneler.js (det delade och panelerna),
   kull-tabell.js och kull-text.js; här ritas det valda programmet och
   startas sidan. */
(function () {
  "use strict";

  var K = window.KIS;
  var S = window.KULLSIDA;
  var el = K.el;
  var rita = K.rita;
  var panelKonf = S.panelKonf;

  /* Olika mått får olika kulör ur den validerade paletten, så att
     panelerna inte ser ut att visa samma sak: lila = grundskolebetyg,
     blått = gymnasiebetyg. */
  var FARG_MERIT = K.PALETT[6];
  var FARG_BETYG = K.PALETT[0];

  function valtProgram() {
    var etikett = el("program-valjare").value;
    return S.DATA.program.filter(function (p) { return p.etikett === etikett; })[0]
      || S.DATA.program[0];
  }

  function ritaPaneler(rader) {
    rita("diagram-antagning", panelKonf(rader, function (r) {
      return r.antagning.status === "ok" ? r.antagning.medel : null;
    }, { farg: FARG_MERIT, enhet: "", dec: 0 }), 260);

    rita("diagram-examen", panelKonf(rader, function (r) {
      return r.examen.status === "ok" ? r.examen.betygspoang : null;
    }, { farg: FARG_BETYG, enhet: "", dec: 1 }), 260);

    rita("diagram-andel", panelKonf(rader, function (r) {
      return r.examen.status === "ok" ? r.examen.andelExamen : null;
    }, { farg: FARG_BETYG, enhet: "%", dec: 0, minMax: [0, 100] }), 260);
  }

  function ritaKullar() {
    var p = valtProgram();
    if (!p) return;
    var rader = p.kohorter;
    var harExamen = rader.some(function (r) { return r.examen.status === "ok"; });
    ritaPaneler(rader);
    el("kalla-kullar").textContent =
      "De två första panelerna har skalor som är inklippta kring kurvorna och " +
      "börjar inte på noll. Panelen för examensandel visar hela skalan " +
      "0–100 procent. Ett avbrott i linjen är en kull som saknar uppgift; " +
      "peka på punkterna för detaljer.";
    K.sattDataNot("not-kullar", S.notText(rader, harExamen));
    el("slutsats-kullar").innerHTML = S.slutsatsText(p, rader);
    S.ritaTabell(p, rader);
  }

  /* Programmen i bokstavsordning; sidan landar på programmet med flest
     jämförbara kullar. */
  function fyllProgram(valjare) {
    S.DATA.program.map(function (p) { return p.etikett; })
      .sort(function (a, b) { return a.localeCompare(b, "sv"); })
      .forEach(function (e) {
        var o = document.createElement("option");
        o.value = e;
        o.textContent = e;
        valjare.appendChild(o);
      });
    valjare.value = S.DATA.program[0].etikett;
  }

  function init(data) {
    S.DATA = data;
    var valjare = el("program-valjare");
    fyllProgram(valjare);
    K.kopplaValjare(valjare, "program", ritaKullar);
    el("sektion-kullar").hidden = false;

    K.visaMeta({
      kalla: "GR:s antagningsstatistik och Skolverkets utbildningsstatistik",
      period: "antagna " + data.meritKallor.forsta + "–" + data.meritKallor.sista +
        ", examen t.o.m. " + data.slutKallor.sista,
      senaste: String(data.slutKallor.sista),
      hamtad: data.slutKallor.hamtad
    });

    K.visaKortSagt(S.kortSagtPunkter(data));
    ritaKullar();
    S.ritaParning();
  }

  K.starta("data-kull.json", {
    tomt: function (data) { return !data.program || !data.program.length; },
    tomtText: "Kullarna håller på att paras ihop.",
    init: init
  });
})();
