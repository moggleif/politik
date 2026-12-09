/* Platser på gymnasieprogrammen — avsnitt 4, skillnaden mellan beslut och
   utfall. Alla platser-filer delar läget och hjälparna genom
   window.PLATSSIDA. */
(function () {
  "use strict";

  var K = window.KIS;
  var FARG = K.FARG;
  var el = K.el;
  var talSv = K.talSv;
  var esc = K.esc;
  var rita = K.rita;
  var S = window.PLATSSIDA;
  var L = S.lage;
  var lasaret = S.lasaret;
  var programmen = S.programmen;

  /* ---------- Avsnitt 4: skillnaden mellan beslut och utfall ----------

     De två måtten dragna från varandra, program för program: elever i
     årskurs 1 minus platser, samma läsår. Subtraktionen görs i bygget
     (fältet `skillnad`), inte här – den är ett mått och hör hemma där
     måtten räknas och testas.

     Bilden är liggande staplar, ett läsår i taget. Två skäl: med ett
     dussin programnamn är etiketterna läsbara bara vågrätt, och ett
     tvåpoligt mått vill ha en nollinje att vända kring, inte en
     baslinje längst ned. Bara de läsår som har båda talen går att välja,
     och de är färre än platsåren: elevtalen publiceras våren efter. */

  function jamforelsen(a) {
    var r = L.data.sammanfattning.filter(function (s) {
      return s.ar === Number(a);
    })[0];
    return r && r.jamforelse ? r.jamforelse : null;
  }

  function skillnadsar() {
    return L.data.ar.filter(function (a) { return jamforelsen(a) !== null; });
  }

  /* Programmen som har båda talen det läsåret, störst plus först. Samma
     urval som jämförelsens summor: ett program utan elevtal står utanför
     på båda sidorna. */
  function skillnadsrader(a) {
    return programmen().filter(function (p) {
      return p.varden[a] && p.varden[a].skillnad !== null;
    }).map(function (p) {
      return {
        namn: p.namn,
        platser: p.varden[a].platser,
        borjade: p.varden[a].borjade,
        skillnad: p.varden[a].skillnad
      };
    }).sort(function (x, y) { return y.skillnad - x.skillnad; });
  }

  function tecknat(v) { return K.medTecken(v); }

  function skillnadPekruta(rader) {
    return {
      label: function (it) {
        var r = rader[it.dataIndex];
        return [
          talSv(r.platser) + " platser beslutade",
          talSv(r.borjade) + (r.borjade === 1 ? " elev" : " elever") +
            " i årskurs 1",
          r.skillnad === 0
            ? "Lika många elever som platser"
            : (r.skillnad > 0 ? "Fler elever än platser: "
              : "Färre elever än platser: ") + tecknat(r.skillnad)
        ];
      }
    };
  }

  function skillnadOptions(a, rader) {
    var options = K.diagramStomme({
      pekar: "nearest",
      legend: { display: false },
      tooltip: skillnadPekruta(rader)
    });
    options.indexAxis = "y";
    options.scales = {
      x: K.mattAxel({
        titel: "Elever i årskurs 1 minus platser, läsåret " + lasaret(a),
        ticks: { callback: function (v) { return tecknat(v); } }
      }),
      y: K.kategoriAxel({ ticks: {} })
    };
    /* Nollinjen är den här bildens baslinje och ritas starkare än
       rutnätet: det är den staplarna vänder kring. */
    options.scales.x.grid = {
      color: function (c) {
        return c.tick.value === 0 ? FARG.baseline : FARG.grid;
      }
    };
    return options;
  }

  function ritaSkillnadsdiagram(a, rader) {
    rita("diagram-skillnad", {
      type: "bar",
      data: {
        labels: rader.map(function (r) { return r.namn; }),
        datasets: [{
          label: "Elever i årskurs 1 minus platser",
          data: rader.map(function (r) { return r.skillnad; }),
          backgroundColor: rader.map(function (r) {
            return r.skillnad >= 0 ? FARG.bla : FARG.rod;
          }),
          borderRadius: 4,
          borderSkipped: "start",
          maxBarThickness: 22
        }]
      },
      options: skillnadOptions(a, rader)
    }, Math.max(260, rader.length * 30 + 120));
  }

  function ritaSkillnad() {
    var a = el("ar-valjare").value;
    var rader = skillnadsrader(a);
    if (!rader.length) return;
    ritaSkillnadsdiagram(a, rader);
    el("kalla-skillnad").textContent =
      "Antal elever i årskurs 1 den 15 oktober minus antalet platser " +
      "nämnden beslutat om, läsåret " + lasaret(a) + ". Stapel åt höger " +
      "(blå) = fler elever än platser, åt vänster (röd) = färre. Källor: " +
      "nämndens handlingar och Skolverkets utbildningsstatistik.";
    ritaSkillnadSlutsats(a, rader);
    ritaSkillnadTabell(a, rader);
  }

  /* Hur många program som hade fler, färre och lika många elever som
     platser, och vilket som låg längst ifrån. */
  function fordelning(rader) {
    var over = rader.filter(function (r) { return r.skillnad > 0; }).length;
    var under = rader.filter(function (r) { return r.skillnad < 0; }).length;
    return {
      over: over,
      under: under,
      lika: rader.length - over - under,
      storst: rader.slice().sort(function (x, y) {
        return Math.abs(y.skillnad) - Math.abs(x.skillnad);
      })[0]
    };
  }

  function ritaSkillnadSlutsats(a, rader) {
    var j = jamforelsen(a), f = fordelning(rader);
    el("slutsats-skillnad").innerHTML =
      "<p>Läsåret " + esc(lasaret(a)) + " beslutade nämnden om " +
      "<strong>" + talSv(j.platser) + " platser</strong> på de " +
      talSv(j.antalProgram) + " program som också har elevtal, och " +
      "<strong>" + talSv(j.borjade) + " elever</strong> gick första året " +
      "på dem. Skillnaden är <strong>" + tecknat(j.skillnad) +
      "</strong>.</p>" +
      "<p>" + talSv(f.over) + " av " + talSv(rader.length) +
      " program hade fler elever i årskurs 1 än platser, " + talSv(f.under) +
      " hade färre" + (f.lika ? " och " + talSv(f.lika) + " lika många" : "") +
      ". Störst avstånd hade <strong>" + esc(f.storst.namn) + "</strong> (" +
      tecknat(f.storst.skillnad) + ").</p>";
  }

  function ritaSkillnadTabell(a, rader) {
    var j = jamforelsen(a);
    var t = "<caption>Platser, elever i årskurs 1 och skillnaden mellan " +
      "dem, läsåret " + esc(lasaret(a)) + ". Bara de program som har båda " +
      "talen.</caption>";
    t += "<thead><tr><th scope=\"col\">Program</th>" +
      "<th scope=\"col\">Platser</th>" +
      "<th scope=\"col\">Elever i årskurs 1</th>" +
      "<th scope=\"col\">Skillnad</th></tr></thead><tbody>";
    rader.forEach(function (r) {
      t += "<tr><th scope=\"row\">" + esc(r.namn) + "</th><td>" +
        talSv(r.platser) + "</td><td>" + talSv(r.borjade) + "</td><td>" +
        tecknat(r.skillnad) + "</td></tr>";
    });
    t += "</tbody><tfoot><tr><th scope=\"row\">Summa</th><td>" +
      talSv(j.platser) + "</td><td>" + talSv(j.borjade) + "</td><td>" +
      tecknat(j.skillnad) + "</td></tr></tfoot>";
    el("tabell-skillnad").innerHTML = t;

    K.sattDataNot("not-skillnad",
      "Summan täcker programmen i tabellen, på båda sidorna. Skolverkets " +
      "egen summering för nationella program är högre: den räknar också " +
      "program vid skolorna som inte står i nämndens utbudsbeslut.");
  }

  S.skillnadsar = skillnadsar;
  S.skillnadsrader = skillnadsrader;
  S.fordelning = fordelning;
  S.ritaSkillnad = ritaSkillnad;
})();
