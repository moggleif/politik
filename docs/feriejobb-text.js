/* Feriejobb — Kort sagt, osäkerheterna och källorna.

   De två första punkterna under osäkerheter och luckor räknas ur
   datafilen: åren där handlingarna säger olika, med varje tal och dess
   källa, och åren utan uppgift. Resten av listan står i sidan. */
(function () {
  "use strict";

  var K = window.KIS;
  var S = window.FERIESIDA;
  var el = K.el;
  var esc = K.esc;
  var talSv = K.talSv;
  var datumSv = K.datumSv;
  var varde = S.varde;
  var talet = S.talet;
  var upprakning = S.upprakning;

  /* "sökande 2022 (403 [1] eller 422 [2])" för varje år där källorna
     säger olika. */
  function olikaMedKallor() {
    var olika = [];
    S.data.matt.forEach(function (m) {
      S.arMedOlika(m.id).forEach(function (a) {
        olika.push(esc(m.namn.toLowerCase()) + " " + esc(a) + " (" +
          varde(m.id, a).uppgifter.map(function (u) {
            return talSv(u.varde) + " " + S.fotnoter(u.kallor);
          }).join(" eller ") + ")");
      });
    });
    return olika;
  }

  function luckor() {
    var delar = [];
    S.data.matt.forEach(function (m) {
      var saknas = S.data.ar.filter(function (a) { return !varde(m.id, a); });
      if (saknas.length) delar.push(m.namn.toLowerCase() + " " + upprakning(saknas.map(String)));
    });
    return delar;
  }

  function visaOsakerheter() {
    var punkter = [];
    var olika = olikaMedKallor();
    if (olika.length) {
      punkter.push("<li><strong>Handlingarna säger olika</strong> för " + upprakning(olika) +
        ". Båda talen visas, och sidan väljer inte mellan dem.</li>");
    }
    var saknas = luckor();
    if (saknas.length) {
      punkter.push("<li><strong>Uppgift saknas</strong> i handlingarna för " +
        esc(upprakning(saknas)) + ".</li>");
    }
    var lista = el("lista-osakerheter");
    lista.innerHTML = punkter.join("") + lista.innerHTML;
  }

  function visaKallor() {
    el("lista-kallor").innerHTML = S.data.kallor.map(function (k) {
      var html = K.kallpost({
        titel: "[" + k.nr + "] " + k.rubrik,
        detalj: k.namnd + ", mötet den " + datumSv(k.mote) + ", sidan " + k.sida + ".",
        lankar: [[k.url, "Läs i datapoolen"], [k.original || "", "Kommunens PDF"]]
      });
      return html.replace("<li>", '<li id="kalla-' + esc(k.nr) + '">');
    }).join("");
  }

  /* ---------- Kort sagt ---------- */

  function sokandeOchTillsatta() {
    var punkter = [];
    var a = S.senasteAr("sokande");
    var t = varde("tillsatta", a);
    punkter.push(esc(a) + " sökte <strong>" + talet(varde("sokande", a)) +
      "</strong> ungdomar ett feriejobb" +
      (t ? ", och <strong>" + talet(t) + "</strong> fick ett." : "."));
    var at = S.senasteAr("tillsatta");
    if (at > a) {
      punkter.push(esc(at) + " tillsattes <strong>" + talet(varde("tillsatta", at)) +
        "</strong> feriejobb. Hur många som sökte har nämnden inte redovisat än.");
    }
    return punkter;
  }

  function flestJobb() {
    var flest = S.data.ar.filter(function (x) { return varde("tillsatta", x); })
      .reduce(function (b, x) {
        return varde("tillsatta", x).hog > varde("tillsatta", b).hog ? x : b;
      });
    return "Flest feriejobb: <strong>" + talet(varde("tillsatta", flest)) +
      "</strong> år " + esc(flest) + ".";
  }

  function olikaAr() {
    var olika = [];
    S.data.matt.forEach(function (m) {
      var ar = S.arMedOlika(m.id);
      if (ar.length) olika.push(m.namn.toLowerCase() + " " + upprakning(ar.map(String)));
    });
    if (!olika.length) return [];
    return ["Handlingarna anger olika tal för " + esc(upprakning(olika)) +
      ". Båda talen visas, se osäkerheterna längre ned."];
  }

  function arskullen() {
    var kull = S.data.arskullar.varden.feriejobb;
    var ak = S.data.ar.filter(function (x) { return kull[String(x)] !== null; }).pop();
    return "I årskullen som kunde söka sommaren " + esc(ak) + " fanns <strong>" +
      talSv(kull[String(ak)]) + "</strong> ungdomar folkbokförda i kommunen.";
  }

  function sjuttonaringar() {
    var unga = S.data.sommarjobb.varden["17-aringar"];
    var au = S.data.sommarjobb.ar.filter(function (x) { return unga[String(x)]; }).pop();
    if (!au) return [];
    return ["Utöver feriejobben anställde Vård &amp; Omsorg <strong>" +
      talSv(unga[String(au)].varde) + "</strong> 17-åringar för sommaren " + esc(au) + "."];
  }

  function kortSagtPunkter() {
    return sokandeOchTillsatta().concat([flestJobb()], olikaAr(), [arskullen()], sjuttonaringar());
  }

  S.visaOsakerheter = visaOsakerheter;
  S.visaKallor = visaKallor;
  S.kortSagtPunkter = kortSagtPunkter;
})();
