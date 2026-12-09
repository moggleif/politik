/* Elevenkäter i Kungsbackas skolor — "Kort sagt", noterna och källorna.
   Alla enkater-filer delar läget och hjälparna genom window.ENKATSIDA. */
(function () {
  "use strict";

  var K = window.KIS;
  var el = K.el;
  var talSv = K.talSv;
  var esc = K.esc;
  var S = window.ENKATSIDA;
  var L = S.lage;
  var serierFor = S.serierFor;
  var punktI = S.punktI;
  var senasteAr = S.senasteAr;
  var valjSerie = S.valjSerie;

  /* ---------- Kort sagt, noter, källor ---------- */

  /* Alla serier i datat, för varje enhet och grupp. */
  function allaSerier() {
    var alla = [];
    Object.keys(L.data.serier).forEach(function (e) {
      Object.keys(L.data.serier[e]).forEach(function (g) {
        alla = alla.concat(L.data.serier[e][g]);
      });
    });
    return alla;
  }

  /* Åren kommunen deltog i Skolenkäten, i någon grupp. */
  function kommunensAr() {
    var arSI = {};
    Object.keys(L.data.serier.kungsbacka).forEach(function (g) {
      serierFor("kungsbacka", g, "SI").forEach(function (s) {
        s.punkter.forEach(function (p) { arSI[p[0]] = true; });
      });
    });
    return Object.keys(arSI).map(Number).sort(function (a, b) { return a - b; });
  }

  function punktOmfang() {
    return "<strong>" + L.data.skolor.length + " skolor</strong> har svar i Skolenkäten. " +
      "Kungsbacka kommun deltog åren " + esc(kommunensAr().join(", ")) + ". Den regiongemensamma " +
      "enkäten finns bara för kommunen som helhet, åren " + esc(gruppAr("GR").join(", ")) + ".";
  }

  /* Trygghetsindex för elever i åk 8, kommunen mot `mot`, i enkäten
     `kalla`, det senaste år kommunen har värden. Null när någon saknas. */
  function trygghet(kalla, mot) {
    var kom = serierFor("kungsbacka", "elever-ak8", kalla);
    var ar = senasteAr(kom);
    var egen = valjSerie(kom, "trygghet", ar);
    var andra = valjSerie(serierFor(mot, "elever-ak8", kalla), "trygghet", ar);
    if (!egen || !andra) return null;
    return { ar: ar, egen: punktI(egen, ar)[1], andra: punktI(andra, ar)[1] };
  }

  function punktTrygghetSI() {
    var t = trygghet("SI", "riket");
    if (!t) return null;
    return "Skolenkäten " + esc(t.ar) + ", elever i åk 8: kommunens tryggthetsindex var <strong>" +
      talSv(t.egen, 1) + "</strong> mot <strong>" + talSv(t.andra, 1) +
      "</strong> i riket (skala 0–10).";
  }

  function punktTrygghetGR() {
    var t = trygghet("GR", "gr");
    if (!t) return null;
    return "Regiongemensam elevenkät " + esc(t.ar) + ", elever i åk 8: Kungsbackas trygghet var <strong>" +
      talSv(t.egen, 1) + "</strong> mot <strong>" + talSv(t.andra, 1) +
      "</strong> för Göteborgsregionen. Siffrorna är omräknade från 0–100 och kan inte " +
      "jämföras med Skolenkätens.";
  }

  function punktBrott() {
    var alla = allaSerier();
    var medBrott = alla.filter(function (s) { return s.brott && s.brott.length; }).length;
    return medBrott + " av " + alla.length + " tidsserier har ett eller flera brott där enkäten " +
      "bytt skala eller frågor eller där mer än två år saknas. Linjerna bryts där, " +
      "och inget räknas ut för åren däremellan.";
  }

  function kortSagt() {
    K.visaKortSagt([punktOmfang(), punktTrygghetSI(), punktTrygghetGR(), punktBrott()]
      .filter(Boolean));
  }

  /* Åren med något värde i enkäten `kalla`. */
  function gruppAr(kalla) {
    var ar = {};
    allaSerier().forEach(function (s) {
      if (s.kalla !== kalla) return;
      s.punkter.forEach(function (p) { if (p[1] !== null) ar[p[0]] = true; });
    });
    return Object.keys(ar).map(Number).sort(function (a, b) { return a - b; });
  }

  function noter() {
    var u = L.data.uteslutna.map(function (x) {
      return esc(x.kalla) + " " + esc(x.ar) + ", " + esc(x.arskurs) + ": " + esc(x.orsak);
    });
    K.sattDataNot("not-brott", u.length
      ? "<strong>Rader som uteslutits:</strong> " + u.join("; ") + ". De finns kvar i den " +
        "nedladdningsbara filen men ritas inte."
      : "");
  }

  function kallor() {
    el("lista-kallor").innerHTML = L.data.kallor.slice().reverse().map(function (k) {
      return K.kallpost({
        titel: (k.kalla === "gr" ? "Regiongemensam elevenkät " : "Skolenkäten ") + k.omgang,
        detalj: k.fil + (k.hamtad ? ", hämtad " + k.hamtad : ""),
        lankar: [[k.url, "Original hos källan"]]
      });
    }).join("");
  }

  S.kortSagt = kortSagt;
  S.noter = noter;
  S.kallor = kallor;
})();
