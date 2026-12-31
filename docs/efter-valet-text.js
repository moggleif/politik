/* Efter valet — texterna om valet: statusraden, "Mer om valet",
   teckenförklaringen och "Så är sidan gjord". Delas med efter-valet.js
   genom window.EVSIDA. */
(function () {
  "use strict";

  var K = window.KIS;
  var el = K.el;
  var esc = K.esc;
  var S = window.EVSIDA;

  /* Kort statusrad per val: en tagg och en mening. Allt annat om valet
     (källor, ersättare, styre, protokolldatum) ligger i en utfällbar del. */
  var STATUS = {
    komplett: { tagg: "Komplett", text: "Uppdragen kommer ur fullmäktiges beslut." },
    partiell: { tagg: "Delvis kartlagt", text: "Ur närvarolistor: en tom ruta betyder &quot;inte funnet&quot;, inte &quot;nej&quot;." },
    ejBeslutat: { tagg: "Inte beslutat", text: "KS, KSAU och nämnder väljs i december 2026." },
    ksauVantar: { tagg: "KSAU väntar", text: "KS och nämnderna ur fullmäktiges beslut; KSAU väljs av KS i januari 2027." }
  };

  function statusRad(v, medAr) {
    var st = STATUS[v.uppdragStatus];
    return '<p class="ev-status">' + (medAr ? "" : "<strong>Valet " + v.ar + "</strong> · mandatperioden " + esc(v.mandatperiod) + " ") +
      '<span class="tagg tagg-' + esc(v.uppdragStatus) + '">' + st.tagg + "</span> " + st.text + "</p>";
  }

  /* Vad uppdragen bygger på, efter valets uppdragsstatus. */
  var UNDERLAG = {
    komplett: function () {
      return ["KS, KSAU, ordförande och vice ordförande enligt fullmäktiges och kommunstyrelsens valbeslut."];
    },
    partiell: function (v) {
      var d = v.protokollDatum || {};
      return ["Fullmäktiges valbeslut saknas i arkivet. KS visar de närvarande vid protokollet " + esc(d.KS || "(saknas)") +
        (d.KSAU ? ", KSAU vid " + esc(d.KSAU) : ", KSAU saknas") + " – en ögonblicksbild, inte sammansättningen direkt efter valet.",
        "Ersättare i KS och KSAU syns bara om de tjänstgjorde vid något av de lästa mötena.",
        '<span class="senare">*</span> efter en nämnd: syns först vid ett senare möte (ett byte under perioden).'];
    },
    ejBeslutat: function () {
      return ["Fullmäktige väljer KS och nämnder 2026-12-08 och KSAU i början av 2027."];
    },
    ksauVantar: function () {
      return ["KS, ordförande och vice ordförande enligt fullmäktiges valbeslut 2026-12-08.",
        "KSAU väljs av kommunstyrelsen vid dess första möte 2027-01-12 och är inte beslutat än."];
    }
  };

  function ersattarPunkt(v) {
    return v.ersattareKalla
      ? "Ersättarna i fullmäktige är Valmyndighetens per " + esc(v.ersattareKalla.uppgiftPer) + ", inte de ursprungligen utsedda."
      : "Ersättarna i fullmäktige är okända: Valmyndigheten har ingen ersättarfil för valet.";
  }

  function styrePunkt(v) {
    if (!v.styre) return "Styret är inte bildat än; partierna står efter antal mandat.";
    var namn = v.styre.partier.map(function (k) {
      var p = v.partier.filter(function (q) { return q.kod === k; })[0];
      return p ? p.namn : k;
    });
    return "Styrande: " + esc(namn.join(", ")) + " – visas först. " +
      (v.styre.styrkt ? "Styrkt av en fristående källa." : "Inte styrkt i en fristående källa (se längst ned).");
  }

  function merOmVal(v) {
    var punkter = UNDERLAG[v.uppdragStatus](v).concat([ersattarPunkt(v), styrePunkt(v)]);
    return '<details class="ev-mer"><summary>Mer om valet ' + v.ar + "</summary><ul>" +
      punkter.map(function (t) { return "<li>" + t + "</li>"; }).join("") + "</ul></details>";
  }

  /* Teckenförklaringen som en kompakt rad med en post per tecken; bara de
     tecken som kan förekomma i det som visas. */
  function teckenforklaring(vv) {
    var status = {};
    vv.forEach(function (v) { status[v.uppdragStatus] = true; });
    var poster = [
      ['<span class="ja">✓</span>', "ledamot"],
      ['<span class="liten">ers. 3</span>', "ersättare (ordning)"],
      ['<span class="nej">✗</span>', "inte aktuell"]
    ];
    if (status.ejBeslutat || status.ksauVantar) poster.push(['<span class="vantar">·</span>', "inte beslutat än"]);
    if (status.partiell) poster.push(['<span class="senare">*</span>', "byte under perioden"]);
    poster.push(['<span class="osaker">(osäker)</span>', "namnet är en möjlig träff"]);
    return poster.map(function (x) {
      return '<li><span aria-hidden="true">' + x[0] + "</span> " + x[1] + "</li>";
    }).join("");
  }

  function styreLista(data) {
    return data.val.map(function (v) {
      if (!v.styre) return "<li><strong>" + esc(v.mandatperiod) + ":</strong> styret inte bildat än.</li>";
      return "<li><strong>" + esc(v.mandatperiod) + ":</strong> " + esc(v.styre.partier.join(", ")) + ". " +
        esc(v.styre.kalla) + (v.styre.url ? ' <a href="' + K.sakerUrl(v.styre.url) + '">Källa</a>' : "") + "</li>";
    }).join("");
  }

  function kallornasText() {
    return "<h2>Så är sidan gjord</h2>" +
      "<p><strong>Listorna</strong> (plats och, för 2022 och 2026, namn) kommer från Valmyndighetens valpresentation. " +
      "För 2010, 2014 och 2018 har Valmyndigheten gallrat namnen; kvar finns plats, ålder, kön och yrke/ort.</p>" +
      "<p><strong>Vilka som blev ledamöter</strong> kommer ur Valmyndighetens fil över de ursprungligen valda. " +
      "<strong>Ersättarna i fullmäktige</strong> kommer ur Valmyndighetens fil &quot;ledamöter och ersättare&quot;, som bara finns för 2022 och 2026 " +
      "och visar de nuvarande ersättarna (datumet står över tabellen), inte de ursprungligen utsedda. För 2010, 2014 och 2018 finns ingen ersättarfil.</p>" +
      "<p><strong>Orten</strong> under namnet är kandidatens egen uppgift på valsedeln (Valmyndighetens uppgiftsrad), igenkänd mot en lista över orterna som förekommer; " +
      "2010 angavs ingen ort alls, och enstaka kandidater anger bara ålder och yrke.</p>" +
      "<p><strong>Namnen för 2010&ndash;2018</strong> är framtagna genom att länka samma person mellan valen (ålder, ort, yrke) och mot " +
      "fullmäktiges närvarologg. De flesta bygger på att loggen listar ledamöterna i en bestämd ordning " +
      "(2014: stämmer för alla 38 kända namn; 2018 och 2010: för nästan alla). Ersättare som tagit över en plats syns inte som valda. " +
      "Där ett namn är en möjlig men inte säker träff står <em>(osäker)</em>. Namn som inte gått att få fram står som &quot;Namn saknas&quot;.</p>" +
      "<p><strong>Uppdragen</strong> (KS, KSAU, ordförande och vice ordförande) kommer 2014 och 2022 ur fullmäktiges och kommunstyrelsens beslut, och 2026 ur fullmäktiges beslut 2026-12-08 (KSAU väljs i januari 2027). " +
      "För 2010 och 2018 saknas besluten i arkivet, och uppdragen är hämtade ur närvarolistorna i de första protokollen med text per organ " +
      "(datumet står över tabellen; för KS 2019–2022 är det först 2021-01-19, två år in i perioden). Ersättare i KS och KSAU syns där bara om de " +
      "tjänstgjorde vid något av de lästa mötena. Övriga poster (revisorer, bolag, nämndledamöter) ingår inte.</p>" +
      "<p><strong>Platskartan</strong> ritar samma uppgifter per plats, ett val per rad, och listan under den säger var på listan uppdragen hamnade. " +
      "Den räknar inget och väger inget; den visar bara positionerna.</p>";
  }

  function omSidan(data) {
    el("om-sidan-innehall").innerHTML = kallornasText() +
      "<p><strong>Styrande partier:</strong></p><ul>" + styreLista(data) + "</ul>" +
      "<p><strong>Luckor.</strong> 2018 saknar fullmäktiges decembermöte och 2010 flera nämnder, så uppdragsraderna är där ofullständiga. " +
      "Fyra platser (2018) och fyra (2010) hade en ersättare som tagit över, och namnet på den som valdes är okänt.</p>" +
      "<p>Allt är öppet: <a href=\"https://github.com/moggleif/politik/blob/main/data/KALLOR.md\">data/KALLOR.md</a> på GitHub beskriver varje källa och " +
      "varje beslut, och <a href=\"https://github.com/moggleif/politik\">koden och alla data</a> finns där.</p>" +
      "<p class=\"liten\">Sidan drar inga slutsatser och är fristående från Kungsbacka kommun.</p>";
  }

  S.statusRad = statusRad;
  S.merOmVal = merOmVal;
  S.teckenforklaring = teckenforklaring;
  S.omSidan = omSidan;
})();
