/* Kungsbacka i siffror — delade byggstenar för tal, datum, text och år
   (talSv, medTecken, riktning, esc, sakerUrl, slug och årsskalan).
   Behövs av alla de andra filerna och av varje sida. Alla gemensam-*.js
   lägger till på samma window.KIS. */
(function () {
  "use strict";

  var K = window.KIS = window.KIS || {};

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

  K.el = el;
  K.idagSv = idagSv;
  K.datumSv = datumSv;
  K.talSv = talSv;
  K.visaTal = visaTal;
  K.medTecken = medTecken;
  K.riktning = riktning;
  K.esc = esc;
  K.sakerUrl = sakerUrl;
  K.slug = slug;
  K.kommunGenitiv = kommunGenitiv;
  K.TYPNAMN = TYPNAMN;
  K.arsskala = arsskala;
  K.saknadeAr = saknadeAr;
  K.saknadeArText = saknadeArText;
  K.arenI = arenI;
  K.namnet = namnet;
})();
