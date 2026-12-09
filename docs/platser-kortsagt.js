/* Platser på gymnasieprogrammen — "Kort sagt", källorna, övriga
   utbildningar och metadataraden. Alla platser-filer delar läget och
   hjälparna genom window.PLATSSIDA. */
(function () {
  "use strict";

  var K = window.KIS;
  var el = K.el;
  var talSv = K.talSv;
  var esc = K.esc;
  var S = window.PLATSSIDA;
  var L = S.lage;
  var elevar = S.elevar;
  var lasaret = S.lasaret;
  var lasarsspann = S.lasarsspann;
  var programmen = S.programmen;
  var ovriga = S.ovriga;
  var arsTabell = S.arsTabell;
  var borjadeSumma = S.borjadeSumma;

  /* ---------- Kort sagt, källor, start ---------- */

  function punktPlatser() {
    var forsta = L.data.sammanfattning[0];
    var sista = L.data.sammanfattning[L.data.sammanfattning.length - 1];
    return ["Läsåret " + esc(lasaret(sista.ar)) + " erbjuder kommunens " +
      "gymnasieskolor <strong>" + talSv(sista.platser) + " platser</strong> " +
      "på " + talSv(sista.antalProgram) + " program.",
    "Det är <strong>" + K.medTecken(sista.platser - forsta.platser) +
      " platser</strong> jämfört med läsåret " + esc(lasaret(forsta.ar)) + "."];
  }

  function punktElever() {
    var ar = elevar();
    if (!ar) return null;
    var summa = borjadeSumma(String(ar[ar.length - 1]));
    if (summa === null) return null;
    return "Läsåret " + esc(lasaret(ar[ar.length - 1])) +
      ", det senast räknade, gick <strong>" + talSv(summa) + " elever" +
      "</strong> i årskurs 1 på de programmen.";
  }

  /* Programmet med störst skillnad mellan periodens största och minsta
     utbud. */
  function rorligast() {
    return programmen().map(function (p) {
      var v = Object.keys(p.varden).map(function (a) { return p.varden[a].platser; });
      return { namn: p.namn, spann: Math.max.apply(null, v) - Math.min.apply(null, v) };
    }).sort(function (a, b) { return b.spann - a.spann; })[0];
  }

  function punktRorligast() {
    var r = rorligast();
    if (!(r && r.spann > 0)) return null;
    return "Störst rörelse har <strong>" + esc(r.namn) +
      "</strong>: " + talSv(r.spann) + " platsers skillnad mellan " +
      "periodens största och minsta utbud.";
  }

  function initKortSagt() {
    K.visaKortSagt(punktPlatser().concat([punktElever(), punktRorligast()])
      .filter(Boolean));
  }

  function beslutspost(k) {
    return {
      titel: "Läsår " + k.lasar + ": " + k.arendenamn,
      detalj: k.namnd + ", " + k.mote +
        (k.paragraf ? " § " + k.paragraf : "") +
        (k.diarienummer ? " (" + k.diarienummer + ")" : ""),
      lankar: [[k.lokalPdf, "Läs tjänsteskrivelsen (PDF)"],
               [k.handlingUrl, "Hela handlingarna hos kommunen"],
               [k.protokollUrl, "Protokollet"]]
    };
  }

  function visaElevkallor() {
    if (!L.data.borjade || !L.data.borjade.kallor.length) {
      el("lista-kallor-elever").hidden = true;
      return;
    }
    var elevkallor = L.data.borjade.kallor;
    var senast = elevkallor[elevkallor.length - 1];
    el("lista-kallor-elever").innerHTML = K.kallpost({
      titel: senast.rapportTitel,
      detalj: senast.kalla + ", läsåren " + elevkallor[0].lasar + "–" +
        senast.lasar + ", hämtade " + senast.hamtad,
      lankar: [[senast.statistikUrl, "Sök statistiken hos Skolverket"],
               [senast.kallaUrl, "Uttaget för läsåret " + senast.lasar +
                " (CSV)"]]
    });
  }

  function initKallor() {
    K.kallista("lista-kallor", L.data.kallor, beslutspost);
    visaElevkallor();
    el("sektion-kallor").hidden = false;
    el("om-uppdaterad").textContent =
      "Handlingarna hämtades " + L.data.kallor[0].hamtad + ". Sidan omfattar " +
      L.data.kallor.length + " läsårs utbudsbeslut" +
      (L.data.borjade ? " och " + L.data.borjade.ar.length +
        " läsårs elevstatistik" : "") + ".";
  }

  function initOvriga() {
    var rader = ovriga();
    if (!rader.length) return;
    arsTabell("tabell-ovriga", {
      rubrik: "Utbildningar utanför de nationella programmen. De " +
        "redovisas bara i de handlingar som har bilagans tabellform, och " +
        "tomma fält betyder att handlingen inte tar upp dem – inte att de " +
        "lagts ned. De har inga elevtal: Skolverkets rapport redovisar dem " +
        "inte som program med årskurser.",
      kolumner: ["Utbildning"],
      ar: L.data.ar,
      rader: rader.map(function (p) {
        return {
          celler: [p.namn],
          tal: function (a) { return p.varden[a] ? p.varden[a].platser : null; }
        };
      })
    });
    el("sektion-ovriga").hidden = false;
  }

  function initMeta() {
    K.visaMeta({
      kalla: "Nämnden för Gymnasium & Arbetsmarknad, Kungsbacka kommun" +
        (L.data.borjade ? " och Skolverket" : ""),
      period: "läsåren " + lasarsspann(L.data.ar),
      senaste: "läsår " + lasaret(L.data.ar[L.data.ar.length - 1]),
      hamtad: L.data.kallor[0].hamtad
    });
  }

  S.rorligast = rorligast;
  S.initKortSagt = initKortSagt;
  S.initKallor = initKallor;
  S.initOvriga = initOvriga;
  S.initMeta = initMeta;
})();
