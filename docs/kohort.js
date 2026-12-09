/* Kohortframskrivningen på 16–19-årssidan – läses bara av
   gymnasiealdern.html, efter gemensam-*.js och kohort-grund.js till
   kohort-fel.js, och före prognos-*.js. Registrerar K.kohortInit, som
   prognos.js anropar när datat är läst; på sidor utan de här filerna
   (totalsidan) finns varken funktionen eller kohortdatat, och prognos.js
   hoppar då över den. */
(function () {
  "use strict";

  var K = window.KIS;
  var S = window.KOHORTSIDA;

  /* Spagettidiagrammet i prognos-spagetti.js ritar in kohortlinjen när den finns */
  K.kohortDataset = S.kohortDataset;

  K.kohortInit = function (data) {
    S.initKohort(data);
    S.initKohortAlla(data);
    S.initKohortfel(data);
  };
})();
