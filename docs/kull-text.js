/* Från antagning till examen — databegränsningarna, sammanfattningen av
   det valda programmet, vilka program som kan följas och Kort sagt. */
(function () {
  "use strict";

  var K = window.KIS;
  var S = window.KULLSIDA;
  var el = K.el;
  var talSv = K.talSv;
  var esc = K.esc;

  /* ---------- Databegränsningar för det valda programmet ---------- */

  function kullensBegransningar(r) {
    var punkter = [];
    if (r.antagning.status === "rapport_saknas") {
      punkter.push("Kullen " + esc(S.kullEtikett(r)) + ": " +
        esc(r.antagningsar) + " års antagningsrapport har inte gått att få tag på, " +
        "så meritvärdet saknas.");
    }
    if (r.examen.status === "sekretess") {
      punkter.push("Kullen " + esc(S.kullEtikett(r)) + ": färre än tio avgångselever " +
        esc(r.examensar) + " – Skolverket redovisar inte värdet.");
    }
    return punkter;
  }

  function notText(rader, harExamen) {
    var punkter = [];
    rader.forEach(function (r) { punkter = punkter.concat(kullensBegransningar(r)); });
    if (!harExamen) {
      punkter.push("Inget examensår har tillräckligt många redovisade " +
        "avgångselever för det här programmet, så bara antagningssidan kan visas.");
    }
    return punkter.length ? "<p>" + punkter.join("</p><p>") + "</p>" : "";
  }

  /* ---------- Sammanfattning av det valda programmet ----------
     En funktion per mening. */

  function kompletta(rader) {
    return rader.filter(function (r) {
      return r.antagning.status === "ok" && r.examen.status === "ok";
    });
  }

  function antalKompletta(p, k) {
    return "<p>För <strong>" + esc(p.etikett) + "</strong> har " +
      k.length + " kullar både meritvärde vid antagningen och " +
      "betygspoäng vid examen redovisade, från antagningen " +
      esc(k[0].antagningsar) + " till examen " + esc(k[k.length - 1].examensar) + ".</p>";
  }

  function forandring(forsta, sista) {
    var mDiff = sista.antagning.medel - forsta.antagning.medel;
    var bDiff = sista.examen.betygspoang - forsta.examen.betygspoang;
    return "<p>Mellan den första och den sista av dessa kullar gick " +
      "det ovägda inriktningssnittet vid antagningen från " +
      talSv(forsta.antagning.medel, 1) + " till " +
      talSv(sista.antagning.medel, 1) + " (" + K.medTecken(mDiff, 1) +
      " meritpoäng), och betygspoängen vid " +
      "examen från " + talSv(forsta.examen.betygspoang, 1) + " till " +
      talSv(sista.examen.betygspoang, 1) + " (" + K.medTecken(bDiff, 1) +
      " betygspoäng).</p>";
  }

  function andelarnasSpann(k) {
    var andelar = k.filter(function (r) { return S.harVarde(r.examen.andelExamen); })
      .map(function (r) { return r.examen.andelExamen; });
    if (andelar.length < 2) return "";
    return "<p>I dessa kullar har andelen med examen legat mellan " +
      talSv(Math.min.apply(null, andelar), 1) + " och " +
      talSv(Math.max.apply(null, andelar), 1) + " procent.</p>";
  }

  var SKALORNA = "<p>Meritvärdet (max 340) och betygspoängen (0–20) mäts på " +
    "olika skalor och kan inte jämföras med varandra. Kullarna är inte " +
    "exakt samma individer: antagningssiffran gäller dem som antogs " +
    "antagningsåret och examenssiffran alla som fullföljde programmet " +
    "examensåret. Datat innehåller inga uppgifter om orsaker.</p>";

  function slutsatsText(p, rader) {
    var k = kompletta(rader);
    if (!k.length) {
      return "<p>För <strong>" + esc(p.etikett) + "</strong> finns ingen kull " +
        "där både antagningen och examen är redovisad. Tabellen visar de " +
        "uppgifter som finns.</p>";
    }
    var jamforelse = k.length > 1 ? forandring(k[0], k[k.length - 1]) + andelarnasSpann(k) : "";
    return antalKompletta(p, k) + jamforelse + SKALORNA;
  }

  /* ---------- Vilka program kan följas? ---------- */

  function ejParade(data) {
    return data.program.filter(function (p) { return p.antalKompletta === 0; }).map(function (p) {
      return "<strong>" + esc(p.etikett) + "</strong> har en serie i båda " +
        "källorna, men ingen kull där båda sidorna är redovisade.";
    }).concat(data.oparade.antagningUtanSlutbetyg.map(function (namn) {
      return "<strong>" + esc(namn) + "</strong> har antagningssiffror, men " +
        "ingen slutbetygsserie på samma skola.";
    }), data.oparade.slutbetygUtanAntagning.map(function (namn) {
      return "<strong>" + esc(namn) + "</strong> har slutbetyg, men ingen " +
        "antagningsserie – antagningsstatistiken omfattar bara kommunens " +
        "egna skolor och åren från " + esc(data.meritKallor.forsta) + ".";
    }));
  }

  function ritaParning() {
    var data = S.DATA;
    var kan = data.program.filter(function (p) { return p.antalKompletta > 0; });
    var skal = ejParade(data);
    el("lista-parning").innerHTML = "<p class=\"forklaring\"><strong>" + kan.length +
      " program</strong> kan följas med minst en komplett kull.</p>" +
      (skal.length ? "<ul class=\"forklaring\"><li>" + skal.join("</li><li>") + "</li></ul>" : "");
    el("sektion-parning").hidden = false;
  }

  /* ---------- Kort sagt ---------- */

  /* Antalet kompletta kullar och spannet från första antagning till
     sista examen. */
  function kullarnasSpann(kan) {
    var alla = [];
    kan.forEach(function (p) { alla = alla.concat(kompletta(p.kohorter)); });
    return {
      antal: alla.length,
      forsta: alla.length ? Math.min.apply(null, alla.map(function (r) { return r.antagningsar; })) : null,
      sista: alla.length ? Math.max.apply(null, alla.map(function (r) { return r.examensar; })) : null
    };
  }

  function kortSagtPunkter(data) {
    var kan = data.program.filter(function (p) { return p.antalKompletta > 0; });
    var s = kullarnasSpann(kan);
    var punkter = ["<strong>" + s.antal + " kullar</strong> på " + kan.length +
      " program har både antagning och examen redovisade, från " +
      "antagningen " + esc(s.forsta) + " till examen " + esc(s.sista) + ".",
    "Måtten har olika skalor: meritvärdet från grundskolan " +
      "(max 340) och betygspoängen från gymnasiet (0–20) mäter olika saker " +
      "och är <strong>inte</strong> jämförbara med varandra som tal."];
    var utan = data.program.length - kan.length + data.oparade.antagningUtanSlutbetyg.length;
    if (utan > 0) {
      punkter.push(utan + " program saknar kullar där både antagning och " +
        "examen är redovisade. Skolverket redovisar inte program med färre " +
        "än tio avgångselever. Vilka programmen är står längre ned på sidan.");
    }
    return punkter;
  }

  S.notText = notText;
  S.slutsatsText = slutsatsText;
  S.ejParade = ejParade;
  S.ritaParning = ritaParning;
  S.kortSagtPunkter = kortSagtPunkter;
})();
