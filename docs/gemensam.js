/* Kungsbacka i siffror — delade byggstenar för alla sidor.
   Här ligger det som tidigare var kopierat mellan app.js, merit.js och
   slutbetyg.js: färger, talformat och diagraminställningar — samt de
   gemensamma komponenterna: läge i adressraden (delbara länkar),
   sorterbara tabeller med CSV-nedladdning, "Kort sagt"-rutan,
   metadataraden och tonade linjer vid pekning.
   Läses in före sidans egen skriptfil och exponerar sig som window.KIS. */
(function () {
  "use strict";

  /* ---------- Färger ----------
     Palettvärdena följer en kontrast- och färgblindhetsvaliderad
     standardpalett (se README). Kategoriska serier får dessutom olika
     punktform och, efter åtta serier, streckning — så att ingen
     information bärs av färgen ensam. */

  /* Mörkt tema (Giffås beslut 0015). Giffås tema.js har satt data-tema
     på <html> innan sidan ritades; utan val gäller läsarens inställning,
     och en webbläsare utan light-dark() har bara ljust tema, som sidans
     stil. Diagrammen ritas med temats färger när sidan laddas, så sidan
     laddas om när temat byts med knappen. */
  var ROT = document.documentElement;

  function arMorkt() {
    if (!window.CSS || !window.CSS.supports("color", "light-dark(black, white)")) return false;
    if (ROT.dataset.tema) return ROT.dataset.tema === "morkt";
    return !!(window.matchMedia && window.matchMedia("(prefers-color-scheme: dark)").matches);
  }

  var MORKT = arMorkt();

  function tema(ljust, morkt) { return MORKT ? morkt : ljust; }

  if (window.MutationObserver) {
    new MutationObserver(function () {
      if (arMorkt() !== MORKT) location.reload();
    }).observe(ROT, { attributes: true, attributeFilter: ["data-tema"] });
  }

  var FARG = {
    ink: tema("#0b0b0b", "#ecebe7"),
    ink2: tema("#52514e", "#bdbbb4"),
    muted: tema("#6e6c66", "#a09e96"),
    grid: tema("#e1e0d9", "#353430"),
    baseline: tema("#c3c2b7", "#5a5852"),
    surface: tema("#fcfcfb", "#1e1e1c"),
    bla: tema("#2a78d6", "#5c9ce8"),
    blaMork: tema("#1c5cab", "#8dbbf2"),
    blaLjus: tema("#9ec5f4", "#2f5486"),
    rod: tema("#e34948", "#ff6f6e"),
    /* Orange bryter mot den blå prognosrampen utan att krocka med den
       röda avvikelsefärgen; värdet är hämtat ur den kategoriska paletten
       och är kontrast- och färgblindhetsvaliderat. */
    orange: tema("#e69f00", "#f0b43c"),
    orangeMork: tema("#b57c00", "#e9b64c"),
    gra: tema("#c3c2b7", "#5a5852"),
    /* Neutral grå för en referens (det förra valet, hela kommunen), lika
       väl synlig mot båda temanas yta, och en svagare grå för det som
       ligger bakom referensen (äldre val). */
    referens: "#8f8d85",
    bakom: tema("#adaba2", "#5e5c56"),
    /* Bandet runt en framskrivning: orange, genomskinlig. */
    orangeBand: tema("rgba(230, 159, 0, 0.18)", "rgba(240, 180, 60, 0.22)")
  };

  /* I mörkt tema är färgerna ljusare, så att de står ut mot den mörka
     ytan; ordningen och kulörerna är desamma. */
  var PALETT = tema(
    ["#1c5cab", "#e69f00", "#009e73", "#cc79a7",
     "#56b4e9", "#d55e00", "#7a5195", "#6b8f00"],
    ["#8dbbf2", "#f0b43c", "#3cc79f", "#e59ac4",
     "#7cc8f2", "#ff8a4c", "#b496dc", "#a5c94a"]
  );
  var STRECK = [[], [7, 4], [2, 3], [9, 3, 2, 3]];
  var PUNKT = ["circle", "rect", "triangle", "rectRot"];

  function serieStil(i) {
    return {
      farg: PALETT[i % PALETT.length],
      streck: STRECK[Math.floor(i / PALETT.length) % STRECK.length],
      punkt: PUNKT[i % PUNKT.length]
    };
  }

  /* Seriestil där streckningen är tagen i anspråk av något annat. Sidor
     som ritar en streckad linje för "samma sak, före ett brott" (skolor
     som gått upp i varandra) kan inte också låta streckning skilja
     serierna åt. Färgen byter då som vanligt var åttonde serie, och
     punktformen byter i stället för streckningen: åtta färger × fyra
     former ger trettiotvå serier som skiljer sig på färg *och* form. */
  function serieStilPunkt(i) {
    return {
      farg: PALETT[i % PALETT.length],
      streck: [],
      punkt: PUNKT[Math.floor(i / PALETT.length) % PUNKT.length]
    };
  }

  /* Ramper för ordnade serier (årgångar): ljus = äldst, och i mörkt tema
     mörk = äldst, så att den nyaste alltid står ut mest mot ytan. Den blå används
     för kommunens prognosårgångar, den orange för kohortframskrivningens
     – samma färgspråk som de enskilda linjerna på sidan, så att en
     orange linje alltid betyder framskrivning och en blå prognos. */
  var RAMP = tema(["#86b6ef", "#5598e7", "#2a78d6", "#1c5cab", "#104281"],
                  ["#2f5486", "#3f6fae", "#5c9ce8", "#8dbbf2", "#c2dcf8"]);
  var RAMP_ORANGE = tema(["#f2d08a", "#eab54a", "#e69f00", "#b57c00", "#845a00"],
                         ["#6f4d0f", "#9a6c12", "#d0951a", "#f0b43c", "#f7d690"]);

  function urRamp(ramp, i, n) {
    if (n <= 1) return ramp[ramp.length - 1];
    return ramp[Math.round(i * (ramp.length - 1) / (n - 1))];
  }
  function rampFarg(i, n) { return urRamp(RAMP, i, n); }
  function rampFargOrange(i, n) { return urRamp(RAMP_ORANGE, i, n); }

  /* ---------- Tal och små hjälpare ---------- */

  function el(id) { return document.getElementById(id); }

  /* Dagens datum i svensk tid som "ÅÅÅÅ-MM-DD". Sidor med dagsfärska
     data avgör själva vid laddning vilken dag som pågår – inte ur
     datafilens hämtningstid, som kan vara från i går. */
  function idagSv() {
    try {
      return new Intl.DateTimeFormat("sv-SE", {
        timeZone: "Europe/Stockholm", year: "numeric", month: "2-digit", day: "2-digit"
      }).format(new Date());
    } catch (e) {
      return new Date().toISOString().slice(0, 10);
    }
  }

  /* "ÅÅÅÅ-MM-DD" som "5 maj 2026". Valen:
       kort      månadens förkortning, som på diagramaxlar: "5 sep"
       utanAr    utan året
       veckodag  sätts framför: "mån 5 sep"
       saknas    texten när datumet saknas (annars en tom text)
     Förkortningen är de tre första bokstäverna, men namn på högst fem
     bokstäver (mars, april, maj, juni, juli) skrivs ut. */
  var MANAD = ["januari", "februari", "mars", "april", "maj", "juni", "juli",
               "augusti", "september", "oktober", "november", "december"];

  function manadSv(nummer, kort) {
    var namn = MANAD[nummer - 1];
    return kort && namn.length > 5 ? namn.slice(0, 3) : namn;
  }

  function datumSv(iso, val) {
    val = val || {};
    if (!iso) return val.saknas || "";
    var d = String(iso).split("-");
    var text = parseInt(d[2], 10) + " " + manadSv(parseInt(d[1], 10), val.kort) +
      (val.utanAr ? "" : " " + d[0]);
    return val.veckodag ? val.veckodag + " " + text : text;
  }

  /* Noll har inget tecken. toLocaleString skriver "−0,0" för ett litet
     negativt tal som avrundas till noll, och för −0; ett tal utan en
     enda siffra skild från noll är noll och skrivs utan minus. */
  function talSv(n, dec) {
    var s = n.toLocaleString("sv-SE", {
      minimumFractionDigits: dec || 0,
      maximumFractionDigits: dec === undefined ? 0 : dec
    });
    return /[1-9]/.test(s) ? s : s.replace(/^[\u2212-]/, "");
  }

  /* All HTML på sidorna byggs som strängar. Värden som kommer ur
     datafilerna (namn, källtexter, årtal …) ska alltid gå genom esc()
     innan de hamnar i markupen — datat härstammar från externa källor
     (SCB, Skolverket, GR), och en förgiftad datafil får inte kunna bli
     körbar kod hos besökaren. Fasta strängar i koden behöver inte escapas. */
  function esc(v) {
    return String(v)
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;")
      .replace(/'/g, "&#39;");
  }

  /* Adresser ur datafilerna släpps bara igenom som https eller relativ
     sökväg — aldrig javascript:, data: eller protokollrelativt — och
     attributescapas. Tom sträng betyder att länken inte ska ritas. */
  function sakerUrl(url) {
    url = String(url == null ? "" : url).trim();
    if (!url) return "";
    if (/^https:\/\//i.test(url)) return esc(url);
    if (url.indexOf(":") === -1 && url.slice(0, 2) !== "//") return esc(url);
    return "";
  }

  /* ---------- Årsskala ----------
     Alla år mellan första och sista mätår, även de utan mätning. Ett år utan
     rapport ska synas som en lucka och inte tryckas ihop – linjerna ritas med
     spanGaps: false och bryts därför där. */

  function arsskala(ar) {
    var ut = [];
    for (var a = ar[0]; a <= ar[ar.length - 1]; a++) ut.push(a);
    return ut;
  }

  /* Vilka år inom skalan som saknar rapport. Skrivs ut i klartext i stället
     för att hårdkodas, så att texten följer med när en årgång tillkommer. */
  function saknadeAr(ar) {
    return arsskala(ar).filter(function (a) { return ar.indexOf(a) === -1; });
  }

  function saknadeArText(ar) {
    var saknas = saknadeAr(ar);
    if (!saknas.length) return "";
    if (saknas.length === 1) return " Året " + saknas[0] + " saknar rapport, därav luckan.";
    return " Åren " + saknas.slice(0, -1).join(", ") + " och " +
      saknas[saknas.length - 1] + " saknar rapport, därav luckorna.";
  }

  /* ---------- Programtyper ----------
     Skolverkets två typer av nationella program, i klartext. */

  /* International Baccalaureate räknas till den högskoleförberedande
     gruppen i statistiken, men är formellt inte ett nationellt program
     och ingår inte i skolformen gymnasieskola – därför "inkl. IB". */
  var TYPNAMN = {
    hogskoleforberedande: "Högskoleförberedande program (inkl. IB)",
    yrkesprogram: "Yrkesprogram"
  };

  /* ---------- Väljare ----------
     Fyll en <select> med alternativ. `etikett` styr texten när den
     skiljer sig från värdet.

     fyllValjare *ersätter* det som stod där förut. Det är nästan alltid
     det man vill, och att det inte var så har kostat två gånger: en
     väljare som fylls om vid varje byte – valresultatsidans partiväljare
     när valet byts, slutbetygssidans årväljare när filtret byts – växte
     i stället för att bytas ut, och fylldes med dubbletter. Nu är det
     säkra beteendet förvalet, och att bygga på heter något annat.

     laggTillAlternativ bygger vidare på en väljare som redan har
     alternativ. Ett par väljare görs av två anrop: ett inledande
     "Alla program" och listan sedan. */

  function laggTillAlternativ(valjare, varden, etikett) {
    varden.forEach(function (v) {
      var o = document.createElement("option");
      o.value = v;
      o.textContent = etikett ? etikett(v) : v;
      valjare.appendChild(o);
    });
  }

  function fyllValjare(valjare, varden, etikett) {
    valjare.innerHTML = "";
    laggTillAlternativ(valjare, varden, etikett);
  }

  function installChartDefaults() {
    /* Respektera systeminställningen om minskad rörelse – Chart.js
       animerar annars varje omritning. */
    if (window.matchMedia &&
        window.matchMedia("(prefers-reduced-motion: reduce)").matches) {
      Chart.defaults.animation = false;
    }
    /* Talen på axlarna formateras av Chart.js själv. Utan den här raden
       blir de amerikanska ("15,000") mitt i en svensk sida; med den
       skriver de sig som sidans övriga tal ("15 000"). */
    Chart.defaults.locale = "sv-SE";
    Chart.defaults.font.family = 'system-ui, -apple-system, "Segoe UI", sans-serif';
    Chart.defaults.font.size = 15;
    Chart.defaults.color = FARG.ink2;
    Chart.defaults.borderColor = FARG.grid;
    Chart.defaults.plugins.tooltip.backgroundColor = FARG.ink;
    Chart.defaults.plugins.tooltip.titleColor = tema("#fff", FARG.surface);
    Chart.defaults.plugins.tooltip.bodyColor = tema("#fff", FARG.surface);
    Chart.defaults.plugins.tooltip.titleFont = { size: 15, weight: "600" };
    Chart.defaults.plugins.tooltip.bodyFont = { size: 15 };
    Chart.defaults.plugins.tooltip.padding = 10;
    Chart.defaults.plugins.tooltip.displayColors = false;
  }

  function visaStatus(html) {
    var s = el("status");
    if (!s) return;
    s.innerHTML = html;
    s.hidden = false;
  }

  /* ---------- Diagramregister ----------
     Rita (eller rita om) ett diagram på en canvas. En tidigare instans
     för samma id förstörs först, så att sidorna kan rita om vid omval
     utan att läcka. Ges `hojd` sätts omslagets höjd i pixlar. */
  var diagramRegister = {};

  function rita(id, konf, hojd) {
    var ctx = el(id);
    if (diagramRegister[id]) diagramRegister[id].destroy();
    if (hojd !== undefined) ctx.parentElement.style.height = hojd + "px";
    diagramRegister[id] = new Chart(ctx, konf);
    return diagramRegister[id];
  }

  function diagramFor(id) { return diagramRegister[id]; }

  /* ---------- Regimmarkering ----------
     En lodrät streckad linje vid det år då det som mäts ändrades av en
     reform – inte där sidans eget mått byter definition. Skillnaden är
     avsiktlig: byter måttet definition delas serien i två (så gör
     meritvärdet vid 16 respektive 17 ämnen), medan en reform i det som
     mäts bara markeras. Sidan kan inte skilja reformens effekt från det
     den mäter, och ska därför inte låtsas räkna bort den.

     Chart.js-plugin utan externt beroende: ritas under datat, så att
     linjer och staplar ligger ovanpå. */
  function regimmarkering(markeringar) {
    return {
      id: "regimmarkering",
      beforeDatasetsDraw: function (chart) {
        var x = chart.scales.x, yAxel = chart.scales.y;
        if (!x || !yAxel) return;
        var ritYta = chart.chartArea;
        var rit = chart.ctx;
        /* Positionerna sparas så att de går att kontrollera i test –
           en canvas-ritning går annars inte att komma åt utifrån. */
        chart.$regimmarkeringar = [];
        markeringar.forEach(function (m) {
          var i = x.getLabels().indexOf(String(m.vid));
          if (i < 0) return;
          /* getPixelForValue, inte getPixelForTick: tickarna gallras av
             autoskip vid smal skärm medan etiketterna står kvar, så ett
             etikettindex som skickas till getPixelForTick pekar då på fel
             tick – eller utanför listan, vilket ger pixel 0 och en
             markering klistrad mot vänsterkanten.

             Pixeln läggs mitt emellan året före och året själv:
             markeringen gäller övergången, inte punkten. */
          var px = i > 0
            ? (x.getPixelForValue(i - 1) + x.getPixelForValue(i)) / 2
            : x.getPixelForValue(i);
          /* Hellre ingen markering än en på fel plats */
          if (!isFinite(px)) return;
          chart.$regimmarkeringar.push({ vid: m.vid, px: px });
          rit.save();
          rit.beginPath();
          rit.setLineDash([4, 4]);
          rit.lineWidth = 1;
          rit.strokeStyle = FARG.muted;
          rit.moveTo(px, ritYta.top);
          rit.lineTo(px, ritYta.bottom);
          rit.stroke();
          if (m.text) {
            rit.setLineDash([]);
            rit.font = "12px system-ui, sans-serif";
            rit.fillStyle = FARG.muted;
            rit.textBaseline = "top";
            var bredd = rit.measureText(m.text).width;
            /* Håll etiketten innanför ritytan även vid smal skärm */
            var vanster = Math.min(px + 4, ritYta.right - bredd - 2);
            rit.fillText(m.text, Math.max(ritYta.left + 2, vanster), ritYta.top + 2);
          }
          rit.restore();
        });
      }
    };
  }

  function taBortDiagram(id) {
    if (diagramRegister[id]) {
      diagramRegister[id].destroy();
      delete diagramRegister[id];
    }
  }

  /* ---------- Tidsserier: axlar och linjer ----------
     Sidorna som ritar ett mått år för år (kostnaderna, resurserna,
     befolkningen) ska se ut som ett och samma system: samma axlar, samma
     linjetjocklek, samma rutor. Inställningarna bodde tidigare kopierade
     i varje sidskript och hann glida isär; nu finns de här.

     x är kategorisk (ett år per etikett, aldrig en tidsaxel), y bär
     måttets namn. Talformatet kommer ur Chart.js svenska locale, som
     sätts i installChartDefaults – inga egna tickcallbacks behövs.

       K.arsOptions({ ytitel: "Kronor per elev",
                      etikett: function (it) { … },  // tooltipens rad
                      legend: false })               // förval: true */

  /* Stommen som varje diagram delar, oavsett vad det ritar: proportioner,
     hur pekningen träffar, och var legenden och tooltipen sitter. Sidor med
     en egen axel bygger vidare på den här i stället för att skriva av
     arsOptions – det var avskrifterna som gled isär och gav amerikanska tal
     på två sidor tills locale sattes på ett ställe.

     Det som *inte* ligger här är axlarna. En liggande stapelaxel, en
     dagsaxel och en årsaxel är genuint olika, och att pressa in dem i en
     funktion med lägesflaggor vore sämre än tre ärliga varianter.

     `tooltip` är hela callbacks-objektet och `legend` hela legendobjektet:
     de skiljer sig för mycket mellan sidorna för att beskrivas med flaggor,
     och stommen äger deras plats i strukturen, inte deras innehåll. */
  function diagramStomme(inst) {
    inst = inst || {};
    return {
      maintainAspectRatio: false,
      responsive: true,
      interaction: { mode: inst.pekar || "index", intersect: false },
      plugins: {
        legend: inst.legend || { display: true },
        tooltip: { callbacks: inst.tooltip || {} }
      }
    };
  }

  /* Axeln som bär kategorin – åren, ämnena, dagarna kvar till valet. Utan
     rutnät, med en tunn baslinje. `ticks` skickas in eftersom tätheten hör
     till diagrammet: årtal tål att gallras, ämnesnamn gör det inte. */
  function kategoriAxel(inst) {
    inst = inst || {};
    var axel = {
      grid: { display: false },
      border: { color: FARG.baseline },
      ticks: inst.ticks || {}
    };
    if (inst.titel) axel.title = { display: true, text: inst.titel, color: FARG.muted };
    return axel;
  }

  /* Axeln som bär siffran. Rutnät men ingen ram, och rubriken i den dämpade
     tonen. `ticks` utelämnas när sidan inte har någon åsikt om talformatet;
     skickas ett tomt objekt in finns det kvar att fylla i efteråt. */
  function mattAxel(inst) {
    inst = inst || {};
    var axel = {
      title: { display: true, text: inst.titel, color: FARG.muted },
      grid: { color: FARG.grid },
      border: { display: false }
    };
    if (inst.franNoll) axel.beginAtZero = true;
    if (inst.ticks) axel.ticks = inst.ticks;
    return axel;
  }

  function arsOptions(inst) {
    inst = inst || {};
    var opt = diagramStomme({
      legend: { display: inst.legend !== false },
      tooltip: {
        title: function (it) { return "År " + it[0].label; },
        label: inst.etikett
      }
    });
    opt.scales = {
      x: kategoriAxel({ ticks: { maxRotation: 0, autoSkipPadding: 12 } }),
      /* Tomt tickobjekt men alltid på plats: sidorna sätter en egen
         callback där när talet ska bära en enhet ("2,7 %", "135 993 kr").
         Utan objektet skulle den raden falla. */
      y: mattAxel({ titel: inst.ytitel, ticks: {} })
    };
    return opt;
  }

  /* En linje i ett sådant diagram. Punkterna syns först vid pekning:
     serierna är långa (tjugofem år), och en prick per år gör bilden
     grötig. spanGaps: false – ett år utan mätning ska synas som en lucka. */

  function linjeSerie(etikett, farg, varden, streck) {
    return {
      label: etikett,
      data: varden,
      borderColor: farg,
      backgroundColor: farg,
      borderWidth: 2,
      borderDash: streck || [],
      pointRadius: 0,
      pointHoverRadius: 5,
      pointBorderColor: FARG.surface,
      pointBorderWidth: 2,
      spanGaps: false,
      tension: 0.1
    };
  }

  /* ---------- Liggande staplar, en per utbildning ----------
     Meritvärdes- och slutbetygssidan ritar samma bild två gånger var:
     rangordningen ett år och förändringen över mätperioden (#66). Bilden
     är densamma – det som skiljer är talen, färgerna, axelns rubrik och
     tickformat och vad tooltipen berättar.

     Axlarna är en egen parning och inte kategoriAxel och mattAxel: när
     staplarna ligger ner är det x som bär siffran, och den får baslinjen
     som staplarna växer ut från. Stommen används inte heller: dess
     pekning (`index`, utan träff) gäller tidsserierna, medan en stapel
     här ska träffas för att visa sin tooltip. */
  function liggandeStaplar(inst) {
    var x = {
      title: { display: true, text: inst.titel, color: FARG.muted },
      grid: { color: FARG.grid },
      border: { color: FARG.baseline },
      ticks: { callback: inst.tick }
    };
    if (inst.franNoll) x.beginAtZero = true;
    if (inst.max !== undefined) x.max = inst.max;
    return {
      type: "bar",
      data: {
        labels: inst.etiketter,
        datasets: [{
          data: inst.varden,
          backgroundColor: inst.farger,
          borderRadius: 4,
          borderSkipped: "start",
          maxBarThickness: 22
        }]
      },
      options: {
        indexAxis: "y",
        maintainAspectRatio: false,
        responsive: true,
        plugins: {
          legend: { display: false },
          tooltip: { callbacks: { label: inst.etikett } }
        },
        scales: {
          x: x,
          y: { grid: { display: false }, border: { color: FARG.baseline } }
        }
      }
    };
  }

  /* Höjden växer med antalet staplar. `marginal` är platsen för axeln
     och dess rubrik; rangordningen och förändringen har olika, och de
     skickas därför in i stället för att jämnas ut. */
  function stapelhojd(antal, marginal) {
    return Math.max(260, antal * 30 + marginal);
  }

  /* Linjerna i diagrammet över programgrupperna: en per grupp, den
     första mörk. `falt` är måttet i årsvärdet – meritvärdessidan läser
     "medel", slutbetygssidan "betygspoang". Antalet bakom varje punkt
     följer med för tooltipen. */
  function typserier(grupper, ar, falt) {
    return grupper.map(function (r, i) {
      function ur(nyckel) {
        return ar.map(function (a) {
          var v = r.varden[String(a)];
          return v ? v[nyckel] : null;
        });
      }
      var farg = i === 0 ? FARG.blaMork : FARG.bla;
      return {
        label: TYPNAMN[r.typ] || r.typ,
        data: ur(falt),
        antal: ur("antal"),
        borderColor: farg,
        backgroundColor: farg,
        borderWidth: 3,
        pointRadius: 4,
        pointHoverRadius: 7,
        spanGaps: false,
        tension: 0.1
      };
    });
  }

  /* Diagrammet över programgrupperna, utan sina tooltiptexter: de säger
     vad som räknats ("utbildningar", "avgångselever") och skickas in som
     `tooltip`, callbacks-objektet med title och label. y-axeln har till
     skillnad från mattAxel en baslinje och lämnar luft över och under
     linjerna, eftersom skalan inte börjar vid noll. */
  function typOptions(ytitel, tooltip) {
    var opt = diagramStomme({
      legend: { display: true, position: "bottom", labels: { boxWidth: 40 } },
      tooltip: tooltip
    });
    opt.scales = {
      x: kategoriAxel({ ticks: { maxRotation: 0, autoSkipPadding: 8 } }),
      y: {
        title: { display: true, text: ytitel, color: FARG.muted },
        grid: { color: FARG.grid },
        border: { color: FARG.baseline },
        beginAtZero: false,
        grace: "10%",
        ticks: { callback: function (v) { return talSv(v); } }
      }
    };
    return opt;
  }

  /* En förändring med sitt tecken: "+1,5", "−0,3" med riktigt
     minustecken, och noll utan tecken – också det som avrundas till noll,
     så att "+0,0" och "−0,0" aldrig visas. */
  function medTecken(v, decimaler) {
    var belopp = talSv(Math.abs(v), decimaler);
    if (!/[1-9]/.test(belopp)) return belopp;
    return (v > 0 ? "+" : "\u2212") + belopp;
  }

  /* Riktningen i ord – "för högt", "Upp", "till flickornas fördel" –
     avgörs på samma sätt som tecknet: på talet så som det skrivs med
     `decimaler`. Står det 0,0 bredvid får ordet inte säga upp eller ner,
     och då gäller `ord.noll`. */
  function riktning(v, decimaler, ord) {
    if (!/[1-9]/.test(talSv(Math.abs(v), decimaler))) return ord.noll;
    return v > 0 ? ord.upp : ord.ner;
  }

  /* ---------- Serier som inte är lika långa ----------
     Riket börjar senare än kommunen, skolskjutsen senare än båda. Ett år
     utan värde ska bli ett tankstreck i tabellen, inte ett undantag mitt
     i uppritningen – och årslistan ska komma ur datat, inte ur en
     hårdkodad början. */

  function visaTal(v, dec) {
    return (v === null || v === undefined) ? "&ndash;" : talSv(v, dec);
  }

  /* Åren en serie faktiskt har, i stigande ordning, ur ett
     { "2019": …, "2020": … }-objekt. */
  function arenI(varden) {
    if (!varden) return [];
    return Object.keys(varden).map(Number).sort(function (a, b) { return a - b; });
  }

  /* Namnet på en kod i en lista av { kod, namn }. Okänd kod får visa sig
     som sin kod i stället för att bli tom. */
  function namnet(lista, kod) {
    for (var i = 0; i < (lista || []).length; i++) {
      if (lista[i].kod === kod) return lista[i].namn;
    }
    return kod;
  }

  /* ---------- Kommunnamnet i genitiv ----------
     De officiella namnen är "Kungsbacka kommun" men "Varbergs kommun":
     namn som slutar på vokal får inget s. Används där sidtexterna
     nämner kommunen och datat bara har namnet. */

  function kommunGenitiv(namn) {
    var n = String(namn || "");
    return /[aeiouyåäö]$/i.test(n) ? n : n + "s";
  }

  /* ---------- Utfallslinjen ----------
     Den svarta linjen med SCB:s faktiska folkmängd, återanvänd i flera
     diagram på befolknings- och kohortsidorna. */

  function utfallDataset(data, ar) {
    return {
      label: "Faktiskt utfall (SCB)",
      data: ar.map(function (a) {
        return data.utfall[String(a)] === undefined ? null : data.utfall[String(a)];
      }),
      borderColor: FARG.ink,
      backgroundColor: FARG.ink,
      borderWidth: 3,
      pointRadius: 3,
      pointHoverRadius: 6,
      pointBorderColor: FARG.surface,
      pointBorderWidth: 2,
      spanGaps: false,
      tension: 0.1
    };
  }

  /* ---------- Uppstart ----------
     Gemensam start för sidorna: vänta in DOM:en, sätt diagramstandarderna,
     aktivera tabellverktygen (observern fångar tabeller som byggs senare),
     hämta sidans datafil och kör igång.

       K.starta("data-x.json", {
         init: function (data, jamfor, extra) { ... },  // körs med inläst data
         tomt: function (data) { ... },   // valfri: räknas datat som ofärdigt?
         tomtText: "…",                   // mening i så fall, före "Titta gärna…"
         vidTomt: function (data) { ... },// valfri: rita det som ändå går
         jamforfil: "data-y.json",        // valfri: andrafil, null om den saknas
         extrafiler: { z: "data-z.json" } // valfria sidofiler; init får dem
       });                                // som { z: … }, null där hämtningen
                                          // inte gick igenom */
  function starta(datafil, alternativ) {
    function hamtaJson(fil) {
      return fetch(fil).then(function (r) {
        if (!r.ok) throw new Error("HTTP " + r.status);
        return r.json();
      });
    }
    function kor() {
      installChartDefaults();
      aktiveraTabellverktyg();
      /* Sidofilerna hämtas parallellt med sidans egen datafil. En som
         inte går igenom blir null i stället för att fälla hela sidan:
         huvudfilen är det sidan står och faller med. */
      var extranycklar = Object.keys(alternativ.extrafiler || {});
      Promise.all([
        hamtaJson(datafil),
        alternativ.jamforfil
          ? hamtaJson(alternativ.jamforfil).catch(function () { return null; })
          : Promise.resolve(null)
      ].concat(extranycklar.map(function (nyckel) {
        return hamtaJson(alternativ.extrafiler[nyckel])
          .catch(function () { return null; });
      })))
        .then(function (svar) {
          var data = svar[0];
          var extra = {};
          extranycklar.forEach(function (nyckel, i) {
            extra[nyckel] = svar[i + 2];
          });
          if (alternativ.tomt && alternativ.tomt(data)) {
            visaStatus("<strong>Datat är inte på plats ännu.</strong> " +
              alternativ.tomtText + " Titta gärna tillbaka snart.");
            if (alternativ.vidTomt) alternativ.vidTomt(data);
            return;
          }
          alternativ.init(data, svar[1], extra);
        })
        .catch(function (fel) {
          visaStatus("<strong>Kunde inte läsa in datat.</strong> Tekniskt fel: " +
            esc(fel.message) + " (" + esc(datafil) + ")");
        });
    }
    if (document.readyState === "loading") {
      document.addEventListener("DOMContentLoaded", kor);
    } else { kor(); }
  }

  /* Webbadressvänlig form av en etikett: "Vård- och omsorgsprogrammet
     (Aranäs)" -> "vard-och-omsorgsprogrammet-aranas". Används åt båda
     hållen — värdet i adressraden matchas mot samma slug. */
  function slug(text) {
    return String(text).toLowerCase()
      .replace(/[åä]/g, "a").replace(/ö/g, "o")
      .replace(/é/g, "e").replace(/ü/g, "u")
      .normalize("NFD").replace(/[\u0300-\u036f]/g, "")
      .replace(/[^a-z0-9]+/g, "-")
      .replace(/^-+|-+$/g, "");
  }

  /* ---------- Läge i adressraden ----------
     Valen i reglagen speglas i adressradens frågesträng, så att en länk
     till sidan ger samma vy. Bakåt/framåt i webbläsaren fungerar genom
     popstate-lyssnaren. */

  function urlLas(nyckel) {
    return new URLSearchParams(window.location.search).get(nyckel);
  }

  function urlSatt(val, ersatt) {
    var p = new URLSearchParams(window.location.search);
    Object.keys(val).forEach(function (k) {
      if (val[k] === null || val[k] === undefined || val[k] === "") p.delete(k);
      else p.set(k, val[k]);
    });
    var q = p.toString();
    var url = window.location.pathname + (q ? "?" + q : "") + window.location.hash;
    try {
      if (ersatt) history.replaceState(null, "", url);
      else history.pushState(null, "", url);
    } catch (e) { /* file://-läge m.m. — valen fungerar ändå, utan delbar länk */ }
  }

  function urlLyssna(fn) {
    window.addEventListener("popstate", function () {
      fn(new URLSearchParams(window.location.search));
    });
  }

  /* Koppla ett <select> till en nyckel i adressraden. Vid start väljs
     värdet ur adressraden om det finns bland alternativen (matchat som
     slug); vid ändring uppdateras adressraden och omritningen körs;
     vid bakåt/framåt ställs reglaget om och omritningen körs. */
  function kopplaValjare(valjare, nyckel, ritaOm) {
    function valdOption(sokt) {
      if (sokt === null) return null;
      for (var i = 0; i < valjare.options.length; i++) {
        var v = valjare.options[i].value;
        if (v === sokt || slug(v) === sokt) return v;
      }
      return null;
    }
    /* Sidans eget förval, läst innan adressraden får säga sitt. Det
       behövs när besökaren går bakåt till en adress som inte nämner
       reglaget: då är det förvalet som gäller, inte första alternativet.
       Ämnessidan förvalde Matematik men hade Bild först i listan, så
       bakåtknappen landade på Bild medan en färsk laddning av samma
       adress gav Matematik – samma länk, två vyer. Har förvalet hunnit
       försvinna ur en omfylld väljare får första alternativet duga. */
    var forval = valjare.value;
    var start = valdOption(urlLas(nyckel));
    if (start !== null) valjare.value = start;

    valjare.addEventListener("change", function () {
      var o = {};
      o[nyckel] = valjare.value ? slug(valjare.value) : null;
      urlSatt(o);
      ritaOm();
    });
    urlLyssna(function (p) {
      var v = valdOption(p.get(nyckel));
      var utanVarde = valdOption(forval) !== null
        ? forval
        : (valjare.options.length ? valjare.options[0].value : "");
      var nytt = v !== null ? v : utanVarde;
      if (valjare.value !== nytt) {
        valjare.value = nytt;
        ritaOm();
      }
    });
  }

  /* ---------- "Kort sagt" ----------
     Punkterna räknas fram av varje sida ur dess datafil och skrivs hit.
     Rutan är dold tills den fylls, så att sidan fungerar även om datat
     inte kunde läsas. */

  function visaKortSagt(punkter) {
    var s = el("kort-sagt"), lista = el("kort-sagt-lista");
    if (!s || !lista || !punkter.length) return;
    lista.innerHTML = punkter.map(function (p) { return "<li>" + p + "</li>"; }).join("");
    s.hidden = false;
  }

  /* ---------- Källistan ----------
     Ett <li> i ul.kallista: rapportens titel, en valfri detaljrad och
     länkarna till den. Låg tidigare i tre kopior (prognos-, meritvärdes-
     och slutbetygssidan) som var för sig upprepade regeln att en adress
     som inte håller måttet inte ska ritas som länk alls — och därmed var
     för sig kunde tappa den. Nu på ett ställe: allt går genom esc(), och
     adresserna genom sakerUrl().

       K.kallpost({
         titel: "Befolkningsprognos 2026",
         detalj: "Siffrorna hämtade ur: tabell 3, s. 12",   // valfri
         lankar: [["rapporter/p2026.pdf", "Läs rapporten (PDF)"],
                  [k.kallaUrl, "Original hos källan"]]      // tomma hoppas över
       }) */

  function kallpost(post) {
    var html = '<li><span class="titel">' + esc(post.titel) + "</span>";
    if (post.detalj) {
      html += '<br><span class="detalj">' + esc(post.detalj) + "</span>";
    }
    var lankar = (post.lankar || []).map(function (l) {
      var url = sakerUrl(l[0]);
      return url ? '<a href="' + url + '">' + esc(l[1]) + "</a>" : "";
    }).join("");
    if (lankar) html += '<div class="lankar">' + lankar + "</div>";
    return html + "</li>";
  }

  /* Källistan i ul#id: källorna i omvänd ordning, den senaste först,
     var och en genom kallpost. `post(k)` ger kallpostens fält för en källa. */
  function kallista(id, kallor, post) {
    el(id).innerHTML = kallor.slice().reverse().map(function (k) {
      return kallpost(post(k));
    }).join("");
  }

  /* ---------- Metadataraden ----------
     En diskret rad under ingressen: källa, period, senaste data och när
     datat hämtades — samt länken till data och källkod. */

  function visaMeta(f) {
    var m = el("meta-rad");
    if (!m) return;
    var delar = [];
    if (f.kalla) delar.push("<span>Källa: " + esc(f.kalla) + "</span>");
    if (f.period) delar.push("<span>Period: " + esc(f.period) + "</span>");
    if (f.senaste) delar.push("<span>Senaste data: " + esc(f.senaste) + "</span>");
    if (f.hamtad) delar.push("<span>Data hämtad: " + esc(f.hamtad) + "</span>");
    delar.push('<span>Data och källkod: <a href="https://github.com/moggleif/politik">GitHub</a></span>');
    m.innerHTML = delar.join('<span class="meta-skilje" aria-hidden="true">·</span>');
    m.hidden = false;
  }

  /* ---------- Databegränsningar ----------
     En liten återanvändbar ruta som sätts nära det diagram där
     begränsningen märks, i stället för långt ned i brödtexten. */

  function dataNot(html) {
    return '<div class="data-not" role="note"><span class="data-not-marke" aria-hidden="true">!</span><div>' + html + "</div></div>";
  }

  function sattDataNot(id, html) {
    var plats = el(id);
    if (!plats) return;
    plats.innerHTML = html ? dataNot(html) : "";
    plats.hidden = !html;
  }

  /* ---------- Tonade linjer ----------
     När många linjer visas samtidigt tonas de övriga ned så fort
     användaren pekar på en linje eller på ett namn i teckenförklaringen.
     Den valda linjen ritas något bredare. Fungerar även med tangentbord
     och pekskärm via tooltipens "nearest"-läge. */

  function blek(farg) {
    if (typeof farg !== "string" || farg.charAt(0) !== "#") return farg;
    var r = parseInt(farg.slice(1, 3), 16),
        g = parseInt(farg.slice(3, 5), 16),
        b = parseInt(farg.slice(5, 7), 16);
    return "rgba(" + r + "," + g + "," + b + ",0.14)";
  }

  function aktiveraToning(chart, medLegend) {
    var orig = null;
    var fokus = null;

    function sparaOriginal() {
      orig = chart.data.datasets.map(function (ds) {
        return { border: ds.borderColor, bg: ds.backgroundColor,
                 bredd: ds.borderWidth };
      });
    }

    function tona(nyFokus) {
      if (nyFokus === fokus) return;
      if (orig === null) sparaOriginal();
      fokus = nyFokus;
      chart.data.datasets.forEach(function (ds, i) {
        if (fokus === null || i === fokus) {
          ds.borderColor = orig[i].border;
          ds.backgroundColor = orig[i].bg;
          ds.borderWidth = (fokus === i) ? orig[i].bredd + 1 : orig[i].bredd;
        } else {
          ds.borderColor = blek(orig[i].border);
          ds.backgroundColor = blek(orig[i].bg);
          ds.borderWidth = orig[i].bredd;
        }
      });
      chart.update("none");
    }

    chart.options.onHover = function (e) {
      var traffar = chart.getElementsAtEventForMode(e, "nearest", { intersect: false }, true);
      if (!traffar.length) { tona(null); return; }
      var t = traffar[0];
      /* "nearest" träffar alltid något — kräv att pekaren faktiskt är
         nära punkten, annars tonas inget. */
      var dx = (e.x || 0) - t.element.x, dy = (e.y || 0) - t.element.y;
      tona(Math.sqrt(dx * dx + dy * dy) < 40 ? t.datasetIndex : null);
    };
    chart.canvas.addEventListener("mouseleave", function () { tona(null); });

    if (medLegend !== false) {
      chart.options.plugins.legend.onHover = function (e, post) {
        if (post.datasetIndex !== undefined) tona(post.datasetIndex);
      };
      chart.options.plugins.legend.onLeave = function () { tona(null); };
    }
    /* Chart.js läser om plugin-inställningarna först vid en uppdatering */
    chart.update("none");
  }

  /* ---------- Tabellverktyg ----------
     Alla tabeller under "Visa siffrorna som tabell" blir sorterbara och
     får knappar för att ladda ner som CSV och kopiera. Tabellerna ritas
     om när användaren byter val, så dekorationen görs via delegerade
     händelser plus en observer som sätter attributen på nya tabeller. */

  function cellvarde(cell) {
    var text = cell.textContent.replace(/\u00a0/g, " ").trim();
    if (text === "" || text === "–" || text === "–" || text === ".." || text === "×") {
      return { saknas: true, text: text };
    }
    var m = text.replace(/−/g, "-").replace(/(\d)\s+(\d)/g, "$1$2")
      .match(/-?\d+(?:,\d+)?/);
    if (m) return { tal: parseFloat(m[0].replace(",", ".")), text: text };
    return { text: text };
  }

  function sorteraTabell(th) {
    var thead = th.closest("thead");
    var tbody = thead && thead.nextElementSibling;
    if (!tbody || tbody.tagName !== "TBODY") return;
    var kol = th.cellIndex;
    var sortering = th.getAttribute("aria-sort") === "ascending" ? "descending" : "ascending";
    var stigande = sortering === "ascending";

    Array.prototype.forEach.call(thead.querySelectorAll("th"), function (o) {
      o.setAttribute("aria-sort", o === th ? sortering : "none");
    });

    var rader = Array.prototype.slice.call(tbody.rows);
    rader.map(function (rad, i) { return { rad: rad, i: i, v: cellvarde(rad.cells[kol] || rad.cells[0]) }; })
      .sort(function (a, b) {
        /* Saknade värden sist, oavsett riktning */
        if (a.v.saknas !== b.v.saknas) return a.v.saknas ? 1 : -1;
        var r;
        if (a.v.tal !== undefined && b.v.tal !== undefined) r = a.v.tal - b.v.tal;
        else r = a.v.text.localeCompare(b.v.text, "sv");
        if (r === 0) return a.i - b.i;
        return stigande ? r : -r;
      })
      .forEach(function (p) { tbody.appendChild(p.rad); });
  }

  function tabellTillText(tabell, skilje) {
    var rader = [];
    Array.prototype.forEach.call(tabell.rows, function (rad) {
      var celler = Array.prototype.map.call(rad.cells, function (c) {
        var t = c.textContent.replace(/\u00a0/g, " ").replace(/\s+/g, " ").trim();
        /* En cell som inleds med =, + eller @ skulle kunna tolkas som
           formel när filen öppnas i ett kalkylprogram; neutralisera med en
           inledande apostrof. Det träffar också förändringar som "+1,5"
           (K.medTecken), och det är priset för att aldrig släppa igenom en
           formel. */
        if (/^[=+@]/.test(t)) t = "'" + t;
        if (skilje === ";" && /[";\n]/.test(t)) t = '"' + t.replace(/"/g, '""') + '"';
        return t;
      });
      rader.push(celler.join(skilje));
    });
    return rader.join("\r\n");
  }

  function filnamnFor(tabell) {
    var bas = slug(document.title.split("–")[0].split("|")[0]) || "tabell";
    var id = tabell.id || (tabell.closest("section") ? tabell.closest("section").id : "");
    return bas + (id ? "-" + slug(id.replace(/^tabell-|^sektion-/, "")) : "") + ".csv";
  }

  function laddaNerCsv(tabell) {
    var csv = "﻿" + tabellTillText(tabell, ";");
    var blob = new Blob([csv], { type: "text/csv;charset=utf-8" });
    var a = document.createElement("a");
    a.href = URL.createObjectURL(blob);
    a.download = filnamnFor(tabell);
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
    setTimeout(function () { URL.revokeObjectURL(a.href); }, 5000);
  }

  function kopieraTabell(tabell, knapp) {
    var text = tabellTillText(tabell, "\t");
    function klart(ok) {
      var gammal = knapp.textContent;
      knapp.textContent = ok ? "Kopierad ✓" : "Kunde inte kopiera";
      setTimeout(function () { knapp.textContent = gammal; }, 2000);
    }
    if (navigator.clipboard && navigator.clipboard.writeText) {
      navigator.clipboard.writeText(text).then(function () { klart(true); },
        function () { klart(false); });
    } else { klart(false); }
  }

  function dekoreraTabeller() {
    Array.prototype.forEach.call(
      document.querySelectorAll("details .tabell-rull table"),
      function (tabell) {
        var thead = tabell.querySelector("thead");
        if (!thead || tabell.tBodies.length === 0) return;
        Array.prototype.forEach.call(tabell.querySelectorAll("thead th"), function (th) {
          if (th.hasAttribute("aria-sort")) return;
          /* En sorterbar kolumnrubrik ska behålla sin columnheader-roll:
             role="button" skulle skriva över den, och aria-sort är inte
             tillåtet på en knapp – skärmläsaren tappar då både
             tabellsemantiken och sorteringsordningen. Tabb når rubriken
             via tabindex, och Enter/mellanslag sorterar (se keydown). */
          th.setAttribute("aria-sort", "none");
          th.setAttribute("tabindex", "0");
          th.title = "Sortera på " + th.textContent.trim();
        });
        var rull = tabell.closest(".tabell-rull");
        if (rull && !rull.parentElement.querySelector(".tabell-knappar")) {
          var rad = document.createElement("div");
          rad.className = "tabell-knappar";
          rad.innerHTML =
            '<button type="button" data-verktyg="csv">Ladda ner som CSV</button>' +
            '<button type="button" data-verktyg="kopiera">Kopiera tabellen</button>' +
            '<span class="tabell-tips">Klicka på en kolumnrubrik för att sortera.</span>';
          rull.parentElement.insertBefore(rad, rull.nextSibling);
        }
      });
  }

  function aktiveraTabellverktyg() {
    dekoreraTabeller();
    new MutationObserver(dekoreraTabeller)
      .observe(document.body, { childList: true, subtree: true });

    document.addEventListener("click", function (e) {
      var knapp = e.target.closest && e.target.closest(".tabell-knappar button");
      if (knapp) {
        var tabell = knapp.parentElement.parentElement.querySelector(".tabell-rull table");
        if (!tabell) return;
        if (knapp.dataset.verktyg === "csv") laddaNerCsv(tabell);
        else kopieraTabell(tabell, knapp);
        return;
      }
      var th = e.target.closest && e.target.closest("details .tabell-rull thead th");
      if (th) sorteraTabell(th);
    });
    document.addEventListener("keydown", function (e) {
      if (e.key !== "Enter" && e.key !== " ") return;
      var th = e.target.closest && e.target.closest("details .tabell-rull thead th");
      if (th) { e.preventDefault(); sorteraTabell(th); }
    });
  }

  /* ---------- Export ---------- */

  /* Bara det sidskripten faktiskt anropar. Uppstarten (starta) sätter
     själv diagramstandarderna och aktiverar tabellverktygen; de behöver
     därför inte vara utlämnade härifrån. */
  window.KIS = {
    /* Färger och seriestilar */
    FARG: FARG,
    PALETT: PALETT,
    serieStil: serieStil,
    serieStilPunkt: serieStilPunkt,
    rampFarg: rampFarg,
    rampFargOrange: rampFargOrange,
    /* Tal, text och små hjälpare */
    el: el,
    idagSv: idagSv,
    datumSv: datumSv,
    talSv: talSv,
    visaTal: visaTal,
    medTecken: medTecken,
    riktning: riktning,
    esc: esc,
    sakerUrl: sakerUrl,
    slug: slug,
    kommunGenitiv: kommunGenitiv,
    TYPNAMN: TYPNAMN,
    /* År och serier */
    arsskala: arsskala,
    saknadeAr: saknadeAr,
    saknadeArText: saknadeArText,
    arenI: arenI,
    namnet: namnet,
    /* Diagram */
    rita: rita,
    diagramFor: diagramFor,
    taBortDiagram: taBortDiagram,
    diagramStomme: diagramStomme,
    kategoriAxel: kategoriAxel,
    mattAxel: mattAxel,
    arsOptions: arsOptions,
    linjeSerie: linjeSerie,
    liggandeStaplar: liggandeStaplar,
    stapelhojd: stapelhojd,
    typserier: typserier,
    typOptions: typOptions,
    regimmarkering: regimmarkering,
    utfallDataset: utfallDataset,
    aktiveraToning: aktiveraToning,
    /* Sidans ram: uppstart, reglage, rutor */
    starta: starta,
    visaStatus: visaStatus,
    urlLas: urlLas,
    urlSatt: urlSatt,
    urlLyssna: urlLyssna,
    fyllValjare: fyllValjare,
    laggTillAlternativ: laggTillAlternativ,
    kopplaValjare: kopplaValjare,
    visaKortSagt: visaKortSagt,
    visaMeta: visaMeta,
    kallpost: kallpost,
    kallista: kallista,
    sattDataNot: sattDataNot
  };
})();
