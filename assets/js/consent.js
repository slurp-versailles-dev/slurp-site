/* ==========================================================================
   SLURP — Consentement aux cookies
   Le site ne dépose aucun cookie publicitaire ni de mesure d'audience.
   Seule la carte Google Maps (section « Nous trouver ») dépose des cookies :
   elle n'est chargée qu'avec l'accord du visiteur. Le choix est gardé 6 mois.
   Lien « Gestion des cookies » : n'importe quel élément avec [data-consent-open].
   ========================================================================== */
(function () {
  "use strict";
  var KEY = "slurp-consent";
  var MAX_AGE = 182 * 24 * 3600 * 1000; // 6 mois (recommandation CNIL)
  var I = window.SLURP_I18N || {};
  var T = I.t || function (s) { return s; };
  var listeners = [];

  function read() {
    try {
      var c = JSON.parse(localStorage.getItem(KEY) || "null");
      if (c && Date.now() - c.date < MAX_AGE) return c;
    } catch (e) {}
    return null;
  }
  function write(maps) {
    var c = { maps: !!maps, date: Date.now() };
    try { localStorage.setItem(KEY, JSON.stringify(c)); } catch (e) {}
    listeners.forEach(function (fn) { fn(c); });
    return c;
  }

  var C = (window.SLURP_CONSENT = {
    get: read,
    allows: function (what) { var c = read(); return !!(c && c[what]); },
    set: function (maps) { var c = write(maps); hide(); return c; },
    onChange: function (fn) { listeners.push(fn); },
    open: show,
  });

  /* ---------- Bandeau ---------- */
  var banner;
  var base = I.base || "";
  function build() {
    banner = document.createElement("div");
    banner.className = "consent";
    banner.setAttribute("role", "dialog");
    banner.setAttribute("aria-live", "polite");
    banner.setAttribute("aria-label", T("Cookies"));
    banner.innerHTML =
      '<p class="consent__title">' + T("Un cookie ?") + "</p>" +
      '<p class="consent__text">' + T("Pas de publicité ni de mesure d'audience ici. Seule la carte Google Maps dépose des cookies, et uniquement si vous l'acceptez.") +
      ' <a href="' + base + 'confidentialite.html#cookies">' + T("En savoir plus") + "</a></p>" +
      '<div class="consent__actions">' +
      '<button type="button" class="consent__btn" data-consent="0">' + T("Refuser") + "</button>" +
      '<button type="button" class="consent__btn consent__btn--yes" data-consent="1">' + T("Accepter") + "</button>" +
      "</div>";
    banner.addEventListener("click", function (e) {
      var b = e.target.closest("[data-consent]");
      if (b) C.set(b.getAttribute("data-consent") === "1");
    });
    document.body.appendChild(banner);
  }
  function show() {
    if (!banner) build();
    banner.hidden = false;
    requestAnimationFrame(function () { banner.classList.add("is-visible"); });
  }
  function hide() {
    if (!banner) return;
    banner.classList.remove("is-visible");
    setTimeout(function () { banner.hidden = true; }, 400);
  }

  /* ---------- Carte Google Maps ---------- */
  function setupMap() {
    var frame = document.querySelector("[data-map]");
    if (!frame) return;
    var box = frame.parentNode;
    var holder = document.createElement("div");
    holder.className = "map-consent";
    holder.innerHTML =
      "<p>" + T("La carte Google Maps est masquée tant que vous n'avez pas accepté ses cookies.") + "</p>" +
      '<button type="button" class="btn btn--light btn--sm" data-map-accept><span class="btn__label">' + T("Afficher la carte") + "</span></button>";
    box.appendChild(holder);
    holder.querySelector("[data-map-accept]").addEventListener("click", function () { C.set(true); });
    function sync(c) {
      var ok = !!(c && c.maps);
      holder.hidden = ok;
      frame.hidden = !ok;
      if (ok && !frame.src) frame.src = frame.getAttribute("data-src");
      if (!ok && frame.src) frame.removeAttribute("src");
    }
    C.onChange(sync);
    sync(read());
  }

  function init() {
    setupMap();
    document.addEventListener("click", function (e) {
      var a = e.target.closest("[data-consent-open]");
      if (a) { e.preventDefault(); show(); }
    });
    if (!read()) setTimeout(show, 1200);
  }
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", init);
  else init();
})();
