/* Kursbetygen i gymnasiet — sidans läge och uppslagen. Alla
   kursbetyg-filer delar läget och hjälparna genom window.KURSSIDA.
   Läser docs/data-kursbetyg.json, byggd av scripts/bygg_kursbetyg.py. */
(function () {
  "use strict";

  var K = window.KIS;
  var talSv = K.talSv;

  var S = window.KURSSIDA = { lage: { data: null } };
  var L = S.lage;

  S.DATAFIL = "data-kursbetyg.json";

  function lasar(a) { return L.data.lasar[String(a)] || String(a); }
  function sistaAr() { return L.data.ar[L.data.ar.length - 1]; }

  function hitta(lista, falt, varde) {
    for (var i = 0; i < lista.length; i++) {
      if (lista[i][falt] === varde) return lista[i];
    }
    return null;
  }

  function kurs(id) { return hitta(L.data.kurser, "id", id); }
  function program(namn) { return hitta(L.data.program, "namn", namn); }

  /* Ett års värde för programmet: kommunens skolor eller riket. */
  function arsvarde(p, ar, riket) {
    return (riket ? p.riket : p.varden)[String(ar)] || null;
  }

  function andel(p, ar, kursId, riket) {
    var v = arsvarde(p, ar, riket);
    return v ? v.andelar[kursId] : null;
  }

  function antal(p, ar, riket) {
    var v = arsvarde(p, ar, riket);
    return v ? v.antal : null;
  }

  /* Antalet som text. Ett dolt antal (färre än tio) skrivs så. */
  function antalText(p, ar) {
    var v = arsvarde(p, ar, false);
    if (!v) return "inga avgångselever";
    if (v.antal === null) return "färre än tio elever";
    return talSv(v.antal, 0) + " elever";
  }

  /* Andelen som text i en tabell: talet, prickningen eller ett streck
     när programmet inte hade avgångselever. */
  function andelCell(p, ar, kursId) {
    var v = arsvarde(p, ar, false);
    if (!v) return "&ndash;";
    var a = v.andelar[kursId];
    return a === null ? (v.prickar[kursId] || "..") : talSv(a, 1);
  }

  /* Raden i pekrutan: serien, andelen och hur många elever den bygger på. */
  function pekrad(etikett, a, n) {
    if (a === null || a === undefined) return etikett + ": uppgift saknas";
    var elever = n === null || n === undefined ? "" : " (" + talSv(n, 0) + " elever)";
    return etikett + ": " + talSv(a, 1) + " %" + elever;
  }

  S.lasar = lasar;
  S.sistaAr = sistaAr;
  S.kurs = kurs;
  S.program = program;
  S.andel = andel;
  S.antal = antal;
  S.antalText = antalText;
  S.andelCell = andelCell;
  S.pekrad = pekrad;
})();
