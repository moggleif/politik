/* Valresultat per valdistrikt — bytet av val. Alla valresultat-filer
   delar läget och hjälparna genom window.VALSIDA (#123). */
(function () {
  "use strict";

  var K = window.KIS;
  var el = K.el;
  var talSv = K.talSv;
  var esc = K.esc;
  var V = window.VALUPPSLAG;
  var VALEN = V.VALEN;
  var valetFor = V.valetFor;
  var rakna_upp = V.raknaUpp;
  var S = window.VALSIDA;
  var L = S.lage;
  var ar = S.ar;
  var arStr = S.arStr;
  var partiNamn = S.partiNamn;
  var visaOvergang = S.visaOvergang;
  var valKort = S.valKort;
  var laesUrlDistrikt = S.laesUrlDistrikt;
  var laesUrlPartier = S.laesUrlPartier;
  var byggDistriktRutor = S.byggDistriktRutor;
  var byggPartiRutor = S.byggPartiRutor;
  var ritaAllt = S.ritaAllt;
  var visaKallor = S.visaKallor;
  var visaOm = S.visaOm;

  /* ---------- Byte av val ----------
     Sidan är en och samma för de tre valen, och bytet ska kännas som ett
     reglage bland de andra: markerade distrikt, mått och jämförelseår
     står kvar, och bara rösterna byts. Datafilen hämtas därför i stället
     för att sidan laddas om.

     Valdistrikten är desamma i de tre filerna, så markeringen behöver
     inte räddas över – den läses ur adressraden precis som vanligt.
     Partierna är det inte: Kungsbackaborna finns i kommunvalet men inte
     på riksdagsvalsedeln, och ett valt parti som inte finns i det nya
     valet faller därför tillbaka på förvalet. */

  var FORVALT_PARTI = "M";

  function finnsPartiet(kod) {
    for (var i = 0; i < L.data.partier.length; i++) {
      if (L.data.partier[i].kod === kod) return true;
    }
    return false;
  }

  /* Partiväljaren fylls om vid varje val. Adressraden går först – den är
     det som bakåtknappen ställer tillbaka – sedan det parti som redan var
     valt, sist förvalet. */
  function fyllPartivaljare(tidigareParti) {
    K.fyllValjare(el("valj-parti"),
      L.data.partier.map(function (p) { return p.kod; }), partiNamn);
    var urUrl = K.urlLas("parti");
    var kandidater = [];
    L.data.partier.forEach(function (p) {
      if (urUrl && K.slug(p.kod) === urUrl) kandidater.push(p.kod);
    });
    kandidater.push(tidigareParti, FORVALT_PARTI);
    for (var i = 0; i < kandidater.length; i++) {
      if (kandidater[i] && finnsPartiet(kandidater[i])) {
        el("valj-parti").value = kandidater[i];
        return;
      }
    }
    el("valj-parti").value = L.data.partier[0].kod;
  }

  /* Övergången står kvar om den finns i det nya valet, annars den senaste. */
  function fyllOvergangar() {
    var forraJamfor = el("valj-jamfor").value;
    K.fyllValjare(el("valj-jamfor"), L.data.overgangar, visaOvergang);
    el("valj-jamfor").value = L.data.overgangar.indexOf(forraJamfor) >= 0
      ? forraJamfor : L.data.overgangar[L.data.overgangar.length - 1];
  }

  function skrivValetsTexter() {
    el("valj-val").value = L.data.valNyckel;
    el("andel-inledning").textContent =
      "Andel av de giltiga rösterna i " + L.data.valKort + ", val för val.";
    el("diagram-andel").setAttribute("aria-label",
      "Diagram: partiets andel av rösterna i " + L.data.valKort +
      " per valdistrikt, 2010 till 2026");
    el("diagram-forandring").setAttribute("aria-label",
      "Diagram: förändring i procentenheter per valdistrikt mellan två " +
      L.data.valKort.replace(/et$/, ""));
    /* Röstberättigade i de tre valen, hämtade ur filerna och aldrig
       inskrivna för hand: i kommun- och regionvalet röstar också
       folkbokförda utan svenskt medborgarskap, och det är en del av
       förklaringen till att andelarna skiljer sig åt. */
    el("om-valjarkaren").innerHTML = valjarkarenText();
  }

  /* Allt som hänger på vilken datafil som lästs in. Körs vid start och
     vid varje byte av val. Ritar inte – den som anropar gör det, så att
     reglagen hinner ställas in efter adressraden först. */
  function visaValet(hamtat, tidigareParti) {
    L.data = hamtat;
    fyllPartivaljare(tidigareParti);
    fyllOvergangar();
    byggDistriktRutor();
    byggPartiRutor();
    laesUrlDistrikt();
    laesUrlPartier();
    skrivValetsTexter();
    K.visaMeta({
      kalla: "Valmyndigheten",
      period: L.data.valenKort + " " + ar()[0] + "–" + ar()[ar().length - 1],
      senaste: String(ar()[ar().length - 1]),
      hamtad: L.data.senastUppdaterad
    });
    visaKallor();
    visaOm();
  }

  /* Byter vilket val sidan visar. Alla tre filerna är redan inlästa, så
     bytet är ett omritningsval och inte en hämtning.

     `skrivUrl` är falskt när bytet kommer ur adressraden själv – bakåt
     och framåt i webbläsaren – för då står valet redan där, och en ny
     post i historiken hade ätit upp den post användaren är på väg
     tillbaka till.

     Gick filen inte att hämta vid start står det gamla valet kvar med
     sina siffror och väljaren ställs tillbaka: en halv sida av det ena
     valet och en halv av det andra vore värre än ingenting. */
  function byteAvVal(nyckel, skrivUrl) {
    var val = valetFor(nyckel);
    var hamtat = L.filer[val.nyckel];
    if (!hamtat) {
      el("valj-val").value = L.data.valNyckel;
      K.visaStatus("<strong>Kunde inte byta val.</strong> Siffrorna för " +
        esc(val.etikett) + " (" + esc(val.fil) + ") kunde inte hämtas. " +
        esc(L.data.valEtikett) + " visas fortfarande.");
      return;
    }
    if (skrivUrl) {
      K.urlSatt({ val: val.nyckel === VALEN[0].nyckel ? null : val.nyckel });
    }
    visaValet(hamtat, el("valj-parti").value);
    ritaAllt();
    /* Partiet kan ha bytts av bytet; adressraden ska visa det som
       verkligen ritas. */
    if (skrivUrl) K.urlSatt({ parti: K.slug(el("valj-parti").value) }, true);
  }

  /* Hur många som fick rösta i vart och ett av valen, senaste valåret.
     Talen står i datafilerna, en per val. */
  function valjarkarenText() {
    var senaste = arStr()[arStr().length - 1];
    /* Kommun- och regionvalet har samma väljarkår och därmed samma tal.
       De skrivs ihop i stället för att upprepa siffran – och skulle de
       någon gång skilja sig åt delar meningen upp sig av sig själv. */
    var ordning = [], per_antal = {};
    VALEN.forEach(function (v) {
      var kalla = L.filer[v.nyckel];
      var antal = kalla && kalla.kommunTotalt.rostberattigade[senaste];
      if (!antal) return;
      if (!per_antal[antal]) { per_antal[antal] = []; ordning.push(antal); }
      per_antal[antal].push(valKort(v.nyckel));
    });
    if (ordning.length < 2) return "";
    return "<strong>Valen har inte samma väljarkår.</strong> I kommun- och " +
      "regionvalet röstar också folkbokförda utan svenskt medborgarskap: " +
      senaste + " hade " + rakna_upp(ordning.map(function (antal) {
        return esc(rakna_upp(per_antal[antal])) + " " + talSv(antal);
      })) + " röstberättigade i Kungsbacka. Andelen av de giltiga rösterna " +
      "går att jämföra mellan valen; antalet röster säger lika mycket om " +
      "hur många som fick rösta i vilket val. Därför visar diagrammet " +
      "alltid andel, också när måttet högst upp står på antal.";
  }

  S.visaValet = visaValet;
  S.byteAvVal = byteAvVal;
})();
