/* ==========================================================================
   SLURP — Consentement aux cookies
   Deux services déposent des cookies, et seulement avec l'accord du visiteur :
   - Google Tag Manager (mesure de fréquentation), identifiants GTM_IDS ci-dessous ;
   - la carte Google Maps (section « Nous trouver »).
   « Accepter » autorise les deux ; « Afficher la carte » n'autorise que la carte.
   Le choix est gardé 6 mois. Lien « Gestion des cookies » : tout élément [data-consent-open].
   ========================================================================== */
(function () {
  "use strict";
  var GTM_IDS = ["GTM-57KJL8MS", "GTM-WJB7L4QG"]; // conteneurs Google Tag Manager ([] pour désactiver)
  var VERSION = 2;             // à augmenter si les services changent : le bandeau est alors reposé
  var KEY = "slurp-consent";
  var MAX_AGE = 182 * 24 * 3600 * 1000; // 6 mois (recommandation CNIL)
  var I = window.SLURP_I18N || {};
  var T = I.t || function (s) { return s; };
  var listeners = [];

  function read() {
    try {
      var c = JSON.parse(localStorage.getItem(KEY) || "null");
      if (c && c.v === VERSION && Date.now() - c.date < MAX_AGE) return c;
    } catch (e) {}
    return null;
  }
  function write(maps, stats) {
    var c = { v: VERSION, maps: !!maps, stats: !!stats, date: Date.now() };
    try { localStorage.setItem(KEY, JSON.stringify(c)); } catch (e) {}
    listeners.forEach(function (fn) { fn(c); });
    return c;
  }

  var C = (window.SLURP_CONSENT = {
    get: read,
    allows: function (what) { var c = read(); return !!(c && c[what]); },
    set: function (all) { var c = write(all, all); hide(); return c; },
    allowMap: function () { var p = read(); var c = write(true, p && p.stats); hide(); return c; },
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
      '<p class="consent__text">' + T("Avec votre accord, nous mesurons la fréquentation du site (Google Tag Manager) et affichons la carte Google Maps. Ces deux services déposent des cookies. Aucune publicité ici.") +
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
    holder.querySelector("[data-map-accept]").addEventListener("click", function () { C.allowMap(); });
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

  /* ---------- Google Tag Manager (mesure de fréquentation) ---------- */
  var gtmLoaded = false;
  function gtag() { window.dataLayer.push(arguments); }
  function syncStats(c) {
    if (!GTM_IDS.length) return;
    var ok = !!(c && c.stats);
    window.dataLayer = window.dataLayer || [];
    if (ok && !gtmLoaded) {
      gtmLoaded = true;
      gtag("consent", "default", { analytics_storage: "granted", ad_storage: "denied", ad_user_data: "denied", ad_personalization: "denied" });
      window.dataLayer.push({ "gtm.start": new Date().getTime(), event: "gtm.js" });
      GTM_IDS.forEach(function (id) {
        var s = document.createElement("script");
        s.async = true;
        s.src = "https://www.googletagmanager.com/gtm.js?id=" + id;
        document.head.appendChild(s);
      });
    } else if (!ok && gtmLoaded) {
      // retrait de l'accord : on coupe la mesure et on efface les cookies Google Analytics
      gtag("consent", "update", { analytics_storage: "denied" });
      document.cookie.split(";").forEach(function (k) {
        var name = k.split("=")[0].trim();
        if (/^_ga|^_gid|^_gat/.test(name)) {
          var host = location.hostname.replace(/^www\./, "");
          ["", "; domain=" + host, "; domain=." + host].forEach(function (d) {
            document.cookie = name + "=; expires=Thu, 01 Jan 1970 00:00:00 GMT; path=/" + d;
          });
        }
      });
    }
  }

  function init() {
    setupMap();
    C.onChange(syncStats);
    syncStats(read());
    document.addEventListener("click", function (e) {
      var a = e.target.closest("[data-consent-open]");
      if (a) { e.preventDefault(); show(); }
    });
    if (!read()) setTimeout(show, 1200);
  }
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", init);
  else init();
})();
