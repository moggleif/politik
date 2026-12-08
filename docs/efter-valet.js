/* Efter valet — partiernas listor i nummerordning och vad platserna blev.
   Läser docs/data-efter-valet.json, byggd av scripts/build_efter_valet.py
   ur data/ (Valmyndighetens listor och valda, fullmäktiges och nämndernas
   protokoll).

   Sidans reglage är valet (ett val eller "alla") och partiet. Valen ligger i adressen
   (?val=2018&parti=m), så att en länk ger samma vy. Tabellen har en rad per
   plats på listan: plats, namn, KF, KSAU, KS, ordförande, vice ordförande.
   Ett grönt bock betyder att platsen blev ledamot i fullmäktige, KSAU eller
   KS; ett rött kryss att platsen inte blev något av det.

   När ett parti är valt ritas dessutom en platskarta (SVG byggd här, utan
   Chart.js): ett val per rad, en glyf per plats, så att man ser var på
   listan uppdragen hamnade, och under den en lista i text med samma sak. */
(function () {
  "use strict";

  var K = window.KIS;
  var EV = window.EV;
  var el = K.el;
  var esc = K.esc;
  var ja = EV.ja, nej = EV.nej, nivaCell = EV.nivaCell, organLista = EV.organLista, postCell = EV.postCell;

  /* Kommunens benämningar och fält, för den delade visningen. */
  var KONF = {
    namn: { fm: "KF", st: "KS", au: "KSAU" },
    lage: function (r) {
      return { fm: r.vald ? "ledamot" : (r.kfErsattare ? "ersättare" : null), st: r.ks, au: r.ksau };
    },
    platsText: platsText
  };

  var DATAFIL = "data-efter-valet.json";
  var data = null;

  var KON = { K: "kvinna", M: "man" };

  /* ---------- Cellerna ---------- */

  /* Namn, orten där Valmyndigheten angav den, och, när namnet gallrats, vad som är känt om platsen. */
  function namnCell(r) {
    if (r.namn) {
      var mark = r.namnSakerhet === "möjlig"
        ? ' <span class="osaker" title="Namnet är framtaget ur protokollen och är en möjlig, inte en säker, träff">(osäker)</span>'
        : "";
      return esc(r.namn) + mark + (r.ort ? '<br><span class="liten">' + esc(r.ort) + "</span>" : "");
    }
    var delar = [];
    if (r.uppgift) delar.push(r.uppgift);
    else if (r.alder !== null && r.alder !== undefined) delar.push(r.alder + " år");
    if (r.kon && KON[r.kon]) delar.push(KON[r.kon]);
    return '<span class="saknas">Namn saknas</span>' +
      (delar.length ? '<br><span class="liten">' + esc(delar.join(", ")) + "</span>" : "");
  }

  /* KF: bock för ledamot, "ersättare N" (ersättarordningen) där Valmyndigheten
     har ersättarna (2022 och 2026), annars kryss. */
  function kfCell(r) {
    if (r.vald) return ja();
    if (r.kfErsattare) return '<span class="liten" title="Ersättare nummer ' + r.kfErsattare + ' i fullmäktige">ers. ' + r.kfErsattare + "</span>";
    return nej();
  }

  function rad(r, status) {
    var harUppdrag = !!(r.ks || r.ksau || r.ordforande.length || r.vice.length);
    var inteAktuell = !r.vald && !r.kfErsattare && !harUppdrag && status !== "ejBeslutat";
    var kf = kfCell(r);
    return "<tr" + (inteAktuell ? ' class="inte-aktuell"' : "") + ">" +
      '<th scope="row" class="plats">' + r.plats + "</th>" +
      "<td>" + namnCell(r) + "</td>" +
      '<td class="mitt">' + kf + "</td>" +
      '<td class="mitt">' + nivaCell(r.ksau, r.vald, harUppdrag, status) + "</td>" +
      '<td class="mitt">' + nivaCell(r.ks, r.vald, harUppdrag, status) + "</td>" +
      "<td>" + postCell(r.ordforande, false, r.vald, harUppdrag, status) + "</td>" +
      "<td>" + postCell(r.vice, true, r.vald, harUppdrag, status) + "</td></tr>";
  }

  /* ---------- Ett parti ---------- */

  function utanPlatsLista(p) {
    if (!p.utanPlats || !p.utanPlats.length) return "";
    var poster = p.utanPlats.map(function (q) {
      var delar = [];
      if (q.ks) delar.push("KS" + (q.ks === "ersättare" ? " (ersättare)" : ""));
      if (q.ksau) delar.push("KSAU" + (q.ksau === "ersättare" ? " (ersättare)" : ""));
      if (q.ordforande.length) delar.push("ordförande: " + organLista(q.ordforande, false));
      if (q.vice.length) delar.push("vice ordförande: " + organLista(q.vice, true));
      return "<li>" + esc(q.namn) + " – " + (delar.join("; ") || "uppdrag saknas") + "</li>";
    }).join("");
    return '<p class="liten utan-plats-rubrik">Uppdrag för personer vars plats på listan inte är känd ' +
      "(de blev inte valda till fullmäktige, och platser utanför de valda saknar namn):</p>" +
      '<ul class="liten utan-plats">' + poster + "</ul>";
  }

  function ritaParti(p, v, medAr) {
    var status = v.uppdragStatus;
    var taggar = "<span class=\"tagg\">" + p.mandat + " mandat</span>";
    if (p.styrande) taggar += ' <span class="tagg tagg-styr">Styrande</span>';
    var rader = p.rader.map(function (r) { return rad(r, status); }).join("");
    var id = "rubrik-" + p.kod + "-" + v.ar;
    var rubrik = esc(p.namn) + (medAr ? " " + v.ar + ' <small class="liten">' + esc(v.mandatperiod) + "</small>" : "");
    return '<section class="parti-sektion" aria-labelledby="' + esc(id) + '">' +
      '<h2 id="' + esc(id) + '">' + rubrik + " " + taggar + "</h2>" +
      (medAr ? statusRad(v, true) + merOmVal(v) : "") +
      '<div class="kort"><div class="tabell-rull"><table class="efter-valet">' +
      '<caption class="dold">' + esc(p.namn) + " " + v.ar + ": listan i nummerordning, med vad varje plats blev</caption>" +
      "<thead><tr>" +
      '<th scope="col" class="plats">Plats</th><th scope="col">Namn</th>' +
      '<th scope="col" class="mitt">KF</th><th scope="col" class="mitt">KSAU</th>' +
      '<th scope="col" class="mitt">KS</th><th scope="col">Ordförande</th>' +
      '<th scope="col">Vice ordförande</th></tr></thead><tbody>' + rader + "</tbody></table></div>" +
      utanPlatsLista(p) + "</div></section>";
  }

  /* ---------- Platskartan: ett parti, alla val ---------- */

  function platsText(r) {
    var delar = [];
    if (r.vald) delar.push("ledamot i fullmäktige");
    else if (r.kfErsattare) delar.push("ersättare " + r.kfErsattare + " i fullmäktige");
    if (r.ksau) delar.push(r.ksau === "ledamot" ? "KSAU" : "ersättare i KSAU");
    if (r.ks) delar.push(r.ks === "ledamot" ? "KS" : "ersättare i KS");
    r.ordforande.forEach(function (u) { delar.push("ordförande " + u.organ); });
    r.vice.forEach(function (u) { delar.push((u.ordning ? u.ordning + " " : "") + "vice ordförande " + u.organ); });
    return "Plats " + r.plats + (r.namn ? ", " + r.namn : "") + ": " + (delar.join(", ") || "inget av uppdragen");
  }

  /* Kartans rader: ett val per rad, med * för delvis kartlagda och † för obeslutade. */
  function platskarta(kod) {
    var rader = data.val.map(function (v) {
      var p = v.partier.filter(function (q) { return q.kod === kod; })[0];
      if (!p) return null;
      var etikett = String(v.ar) + (v.uppdragStatus === "partiell" ? "*" : (v.uppdragStatus === "ejBeslutat" ? "†" : ""));
      return { etikett: etikett, delvis: v.uppdragStatus !== "komplett", rader: p.rader, namn: p.namn };
    }).filter(function (x) { return x; });
    if (!rader.length) return "";
    return EV.platskarta(rader, rader[0].namn + ": platserna på listan och vad de blev, ett val per rad", KONF);
  }

  function kartforklaring() {
    return EV.kartforklaring(KONF, "* delvis kartlagt (tomt = inte funnet) · † inte beslutat än · Peka på en plats för namn och uppdrag.");
  }

  /* ---------- Listan under kartan: var på listan uppdragen hamnade ---------- */

  function utfallLista(kod) {
    return data.val.map(function (v) {
      var p = v.partier.filter(function (q) { return q.kod === kod; })[0];
      if (!p) return "";
      var kf = p.rader.filter(function (r) { return r.vald; }).map(function (r) { return r.plats; });
      var t = "<h3>" + v.ar + ' <small class="liten">(mandatperioden ' + esc(v.mandatperiod) + ")</small></h3><ul class=\"utfall\">";
      t += "<li><strong>Fullmäktige:</strong> platserna " + EV.intervall(kf) + " (" + p.mandat + " mandat).</li>";
      if (v.uppdragStatus === "ejBeslutat") {
        t += "<li>KS, KSAU och nämnder väljs av fullmäktige i december 2026 och är inte beslutade än.</li>";
      } else {
        if (v.uppdragStatus === "partiell") {
          var d = v.protokollDatum || {};
          t += '<li class="liten">Delvis kartlagd ur närvarolistor: KS enligt protokollet ' + esc(d.KS || "saknas") +
            ", KSAU " + esc(d.KSAU || "saknas") + ". Platser som inte syns där är &quot;inte funna&quot;, inte &quot;nej&quot;.</li>";
        }
        t += EV.organRad(p.rader, "ks", "KS") + EV.organRad(p.rader, "ksau", "KSAU") +
          EV.posterRad(p.rader, "ordforande", "Ordförande") + EV.posterRad(p.rader, "vice", "Vice ordförande");
      }
      return t + "</ul>";
    }).join("");
  }

  function ritaPlatskarta(kod) {
    var sekt = el("sektion-platskarta");
    if (!kod || kod === "alla") { sekt.hidden = true; return; }
    var namn = "";
    data.val.forEach(function (v) {
      v.partier.forEach(function (p) { if (p.kod === kod) namn = p.namn; });
    });
    el("platskarta-rubrik").textContent = namn + ": plats på listan och uppdrag, val för val";
    el("platskarta-innehall").innerHTML =
      '<div class="tabell-rull">' + platskarta(kod) + "</div>" + kartforklaring() +
      '<details class="ev-mer utfall-lista"><summary>Var på listan hamnade uppdragen? Val för val, i text</summary>' +
      utfallLista(kod) + "</details>";
    sekt.hidden = false;
  }

  /* ---------- Sidan ---------- */

  /* Valda val: ett, eller alla (nyast först) när reglaget står på "alla". */
  function valda() {
    var ar = el("val-valjare").value;
    if (ar === "alla") return data.val;
    return [data.val.filter(function (v) { return String(v.ar) === ar; })[0] || data.val[0]];
  }

  /* Kort statusrad per val: en tagg och en mening. Allt annat om valet
     (källor, ersättare, styre, protokolldatum) ligger i en utfällbar del. */
  var STATUS = {
    komplett: { tagg: "Komplett", text: "Uppdragen kommer ur fullmäktiges beslut." },
    partiell: { tagg: "Delvis kartlagt", text: "Ur närvarolistor: en tom ruta betyder &quot;inte funnet&quot;, inte &quot;nej&quot;." },
    ejBeslutat: { tagg: "Inte beslutat", text: "KS, KSAU och nämnder väljs i december 2026." }
  };

  function statusRad(v, medAr) {
    var st = STATUS[v.uppdragStatus];
    return '<p class="ev-status">' + (medAr ? "" : "<strong>Valet " + v.ar + "</strong> · mandatperioden " + esc(v.mandatperiod) + " ") +
      '<span class="tagg tagg-' + esc(v.uppdragStatus) + '">' + st.tagg + "</span> " + st.text + "</p>";
  }

  function merOmVal(v) {
    var punkter = [];
    if (v.uppdragStatus === "komplett") {
      punkter.push("KS, KSAU, ordförande och vice ordförande enligt fullmäktiges och kommunstyrelsens valbeslut.");
    } else if (v.uppdragStatus === "partiell") {
      var d = v.protokollDatum || {};
      punkter.push("Fullmäktiges valbeslut saknas i arkivet. KS visar de närvarande vid protokollet " + esc(d.KS || "(saknas)") +
        (d.KSAU ? ", KSAU vid " + esc(d.KSAU) : ", KSAU saknas") + " – en ögonblicksbild, inte sammansättningen direkt efter valet.");
      punkter.push("Ersättare i KS och KSAU syns bara om de tjänstgjorde vid något av de lästa mötena.");
      punkter.push('<span class="senare">*</span> efter en nämnd: syns först vid ett senare möte (ett byte under perioden).');
    } else {
      punkter.push("Fullmäktige väljer KS och nämnder 2026-12-08 och KSAU i början av 2027.");
    }
    punkter.push(v.ersattareKalla
      ? "Ersättarna i fullmäktige är Valmyndighetens per " + esc(v.ersattareKalla.uppgiftPer) + ", inte de ursprungligen utsedda."
      : "Ersättarna i fullmäktige är okända: Valmyndigheten har ingen ersättarfil för valet.");
    if (v.styre) {
      var namn = v.styre.partier.map(function (k) {
        var p = v.partier.filter(function (q) { return q.kod === k; })[0];
        return p ? p.namn : k;
      });
      punkter.push("Styrande: " + esc(namn.join(", ")) + " – visas först. " +
        (v.styre.styrkt ? "Styrkt av en fristående källa." : "Inte styrkt i en fristående källa (se längst ned)."));
    } else {
      punkter.push("Styret är inte bildat än; partierna står efter antal mandat.");
    }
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
    if (status.ejBeslutat) poster.push(['<span class="vantar">·</span>', "inte beslutat än"]);
    if (status.partiell) poster.push(['<span class="senare">*</span>', "byte under perioden"]);
    poster.push(['<span class="osaker">(osäker)</span>', "namnet är en möjlig träff"]);
    return poster.map(function (x) {
      return '<li><span aria-hidden="true">' + x[0] + "</span> " + x[1] + "</li>";
    }).join("");
  }

  function ritaOm() {
    var vv = valda();
    var flera = vv.length > 1;
    var parti = el("parti-valjare").value;
    el("val-forklaring").innerHTML = flera
      ? '<p class="ev-status"><strong>Alla val</strong>, det senaste först. Varje val har sin status över tabellen.</p>'
      : statusRad(vv[0], false) + merOmVal(vv[0]);
    el("teckenforklaring").innerHTML = teckenforklaring(vv);
    var ut = "";
    vv.forEach(function (v) {
      v.partier.filter(function (p) { return parti === "alla" || p.kod === parti; })
        .forEach(function (p) { ut += ritaParti(p, v, flera); });
    });
    el("sektion-partier").innerHTML = ut || "<p>Partiet ställde inte upp i det här valet.</p>";
    ritaPlatskarta(parti);
  }

  function fyllReglage() {
    var vv = el("val-valjare");
    data.val.forEach(function (v) {
      var o = document.createElement("option");
      o.value = String(v.ar);
      o.textContent = v.ar + " (" + v.mandatperiod + ")";
      vv.appendChild(o);
    });
    var allaVal = document.createElement("option");
    allaVal.value = "alla";
    allaVal.textContent = "Alla val";
    vv.appendChild(allaVal);
    vv.value = "2022";
    EV.fyllValjare(el("parti-valjare"), EV.partiAlternativ(data.val));
  }

  function omSidan() {
    var styre = data.val.map(function (v) {
      if (!v.styre) return "<li><strong>" + esc(v.mandatperiod) + ":</strong> styret inte bildat än.</li>";
      return "<li><strong>" + esc(v.mandatperiod) + ":</strong> " + esc(v.styre.partier.join(", ")) + ". " +
        esc(v.styre.kalla) + (v.styre.url ? ' <a href="' + K.sakerUrl(v.styre.url) + '">Källa</a>' : "") + "</li>";
    }).join("");
    el("om-sidan-innehall").innerHTML =
      "<h2>Så är sidan gjord</h2>" +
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
      "<p><strong>Uppdragen</strong> (KS, KSAU, ordförande och vice ordförande) kommer 2014 och 2022 ur fullmäktiges och kommunstyrelsens beslut. " +
      "För 2010 och 2018 saknas besluten i arkivet, och uppdragen är hämtade ur närvarolistorna i de första protokollen med text per organ " +
      "(datumet står över tabellen; för KS 2019–2022 är det först 2021-01-19, två år in i perioden). Ersättare i KS och KSAU syns där bara om de " +
      "tjänstgjorde vid något av de lästa mötena. Övriga poster (revisorer, bolag, nämndledamöter) ingår inte.</p>" +
      "<p><strong>Platskartan</strong> ritar samma uppgifter per plats, ett val per rad, och listan under den säger var på listan uppdragen hamnade. " +
      "Den räknar inget och väger inget; den visar bara positionerna.</p>" +
      "<p><strong>Styrande partier:</strong></p><ul>" + styre + "</ul>" +
      "<p><strong>Luckor.</strong> 2018 saknar fullmäktiges decembermöte och 2010 flera nämnder, så uppdragsraderna är där ofullständiga. " +
      "Fyra platser (2018) och fyra (2010) hade en ersättare som tagit över, och namnet på den som valdes är okänt.</p>" +
      "<p>Allt är öppet: <a href=\"https://github.com/moggleif/politik/blob/main/data/KALLOR.md\">data/KALLOR.md</a> på GitHub beskriver varje källa och " +
      "varje beslut, och <a href=\"https://github.com/moggleif/politik\">koden och alla data</a> finns där.</p>" +
      "<p class=\"liten\">Sidan drar inga slutsatser och är fristående från Kungsbacka kommun.</p>";
  }

  function start(d) {
    data = d;
    fyllReglage();
    K.kopplaValjare(el("val-valjare"), "val", ritaOm);
    K.kopplaValjare(el("parti-valjare"), "parti", ritaOm);
    ritaOm();
    omSidan();
    el("sektion-reglage").hidden = false;
    el("sektion-partier").hidden = false;
    el("om-sidan").hidden = false;
  }

  K.starta(DATAFIL, { init: start });
})();
