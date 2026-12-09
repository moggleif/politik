/* Platser på gymnasieprogrammen – läser docs/data-platser.json och ritar
   diagrammen. Sidan visar tre saker: vad nämnden beslutar att programmen
   ska erbjuda, hur många som sedan faktiskt går första året där, och – för
   de läsår som har båda talen – hur långt ifrån varandra de ligger.

   Enheten är programmet, inte skolan: kommunen flyttar program mellan sina
   två gymnasieskolor. Till skillnad från meritvärdessidan summeras
   platserna när ett program funnits på båda skolorna samma år – platser är
   additiva, meritvärden är det inte.

   De två måtten ritas i var sin bild, av samma funktioner. Strukturen är
   densamma – en linje per program, en stapel per läsår – och det som
   skiljer är vad en punkt heter i rutan och vad axeln mäter. Därför bor
   strukturen i programDiagram och stapelDiagram, och skillnaderna skickas
   in. Tidsaxlarna är olika långa och det är avsiktligt: platserna finns
   från läsåret 2024/2025, eftersom äldre nämndhandlingar inte går att få
   tag på, medan Skolverkets elevstatistik finns från 2011/2012. Att
   tvinga in den korta serien i den långas skala skulle ge mest luft.

   Skillnaden mellan måtten får ett eget avsnitt längst ned, ett läsår i
   taget. Den subtraktionen görs inte här utan i build_platser.py – sidan
   ritar den, bygget räknar den.

   Skriptet är delat i en fil per avsnitt (#129), från platser-grund.js
   till platser-kortsagt.js, som läses in i ordning före den här. Här
   står bara starten. */
(function () {
  "use strict";

  var K = window.KIS;
  var el = K.el;
  var S = window.PLATSSIDA;
  var L = S.lage;
  var lasaret = S.lasaret;
  var programmen = S.programmen;
  var ritaUtveckling = S.ritaUtveckling;
  var ritaBorjade = S.ritaBorjade;
  var ritaBorjadeTotal = S.ritaBorjadeTotal;
  var ritaTotal = S.ritaTotal;
  var skillnadsar = S.skillnadsar;
  var ritaSkillnad = S.ritaSkillnad;
  var initKortSagt = S.initKortSagt;
  var initKallor = S.initKallor;
  var initOvriga = S.initOvriga;
  var initMeta = S.initMeta;

  function fyllProgramvaljare() {
    var programVal = el("program-valjare");
    K.fyllValjare(programVal, [""], function () { return "Alla program"; });
    K.laggTillAlternativ(programVal, programmen()
      .filter(function (p) { return p.inriktningar.length; })
      .map(function (p) { return p.namn; }));
    K.kopplaValjare(programVal, "program", ritaUtveckling);
  }

  /* Läsårsväljaren har bara de år som har båda måtten. Saknas de –
     elevstatistiken är ett eget hämtsteg – står avsnittet kvar dolt. */
  function fyllArsvaljare(jamforbaraAr) {
    if (!jamforbaraAr.length) return;
    K.fyllValjare(el("ar-valjare"), jamforbaraAr.slice().reverse(), lasaret);
    K.kopplaValjare(el("ar-valjare"), "year", ritaSkillnad);
    el("sektion-skillnad").hidden = false;
  }

  function init(data) {
    L.data = data;
    var jamforbaraAr = skillnadsar();
    fyllProgramvaljare();
    fyllArsvaljare(jamforbaraAr);
    el("sektion-utveckling").hidden = false;
    el("sektion-total").hidden = false;

    initKortSagt();
    initMeta();
    ritaUtveckling();
    ritaBorjade();
    ritaBorjadeTotal();
    ritaTotal();
    if (jamforbaraAr.length) ritaSkillnad();
    initOvriga();
    initKallor();
  }

  K.starta("data-platser.json", {
    tomt: function (data) { return !data.program || !data.program.length; },
    tomtText: "Nämndens utbudsbeslut håller på att läsas in.",
    init: init
  });
})();
