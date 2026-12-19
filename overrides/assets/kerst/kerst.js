/* Kersthomepage: zacht vallende sneeuw.
   Wordt alleen op de homepage geladen (overrides/main.html). Zonder dit script
   blijven menukaart, titel en namen gewoon zichtbaar; er is dan geen sneeuw. */
(function () {
  "use strict";
  var hero = document.querySelector(".kk-hero");
  if (!hero) { return; }

  var rustig = window.matchMedia("(prefers-reduced-motion: reduce)");
  if (rustig.matches) { return; } // vaste compositie: geen sneeuw

  var sneeuw = hero.querySelector(".kk-sneeuw");
  var aantal = window.innerWidth < 700 ? 28 : 56;
  var fragment = document.createDocumentFragment();
  for (var i = 0; i < aantal; i++) {
    var vlok = document.createElement("span");
    var duur = 10 + Math.random() * 12;
    vlok.className = "kk-vlok";
    vlok.style.setProperty("--l", (Math.random() * 100).toFixed(1) + "%");
    vlok.style.setProperty("--s", (2 + Math.random() * 4.5).toFixed(1) + "px");
    vlok.style.setProperty("--d", duur.toFixed(1) + "s");
    vlok.style.setProperty("--w", ((Math.random() - 0.5) * 80).toFixed(0) + "px");
    vlok.style.setProperty("--dl", "-" + (Math.random() * duur).toFixed(1) + "s");
    vlok.style.setProperty("--o", (0.45 + Math.random() * 0.5).toFixed(2));
    fragment.appendChild(vlok);
  }
  sneeuw.appendChild(fragment);
})();
