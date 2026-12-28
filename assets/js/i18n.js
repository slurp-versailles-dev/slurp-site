/* ==========================================================================
   SLURP — Traductions
   Le site est écrit en français. Les traductions se trouvent dans
   assets/i18n/<langue>.js : chaque ligne associe une phrase française
   (à gauche) à sa traduction (à droite). Une phrase absente reste en français.
   Ce script choisit la langue (lien ?lang=en, choix mémorisé, puis langue du
   navigateur), charge le bon fichier et traduit la page.
   ========================================================================== */
(function () {
  "use strict";

  var LANGS = {
    fr: { label: "FR", name: "Français", locale: "fr-FR", html: "fr", zenchef: "fr" },
    en: { label: "EN", name: "English", locale: "en-GB", html: "en", zenchef: "en" },
    de: { label: "DE", name: "Deutsch", locale: "de-DE", html: "de", zenchef: "de" },
    es: { label: "ES", name: "Español", locale: "es-ES", html: "es", zenchef: "es" },
    zh: { label: "中文", name: "简体中文", locale: "zh-CN", html: "zh-Hans", zenchef: "en", cjk: true },
    ja: { label: "日本語", name: "日本語", locale: "ja-JP", html: "ja", zenchef: "en", cjk: true },
  };
  var ORDER = ["fr", "en", "de", "es", "zh", "ja"];
  var STORE = "slurp-lang";

  function pick() {
    // Page écrite dans une langue (ex. /en) : cette langue, toujours
    var fixed = document.documentElement.getAttribute("data-lang-page");
    if (fixed && LANGS[fixed]) return fixed;
    var m = /[?&]lang=([a-z]{2})/i.exec(location.search);
    if (m && LANGS[m[1].toLowerCase()]) return m[1].toLowerCase();
    // Moteurs de recherche : la page sans « ?lang= » reste en français (référencement)
    if (/bot|crawl|spider|slurp|lighthouse|facebookexternalhit|preview/i.test(navigator.userAgent)) return "fr";
    try { var s = localStorage.getItem(STORE); if (s && LANGS[s]) return s; } catch (e) {}
    var nav = navigator.languages || [navigator.language || "fr"];
    for (var i = 0; i < nav.length; i++) {
      var code = String(nav[i]).slice(0, 2).toLowerCase();
      if (LANGS[code]) return code;
    }
    return "fr";
  }

  var lang = pick();
  var I = (window.SLURP_I18N = window.SLURP_I18N || {});
  I.langs = LANGS;
  I.order = ORDER;
  I.lang = lang;
  I.info = LANGS[lang];

  var html = document.documentElement;
  html.lang = LANGS[lang].html;
  html.setAttribute("data-lang", lang);

  // Dossier du site, déduit de l'adresse de ce script
  var me = document.currentScript && document.currentScript.src;
  var base = me ? me.replace(/assets\/js\/i18n\.js.*$/, "") : "";
  I.base = base;

  if (lang !== "fr") {
    html.classList.add("i18n-pending");
    // Filet de sécurité : la page s'affiche même si la traduction échoue
    setTimeout(function () { html.classList.remove("i18n-pending"); }, 2500);
    /* Les demandes envoyées par e-mail au restaurant sont rédigées en anglais
       pour les visiteurs étrangers : on charge donc aussi le fichier anglais. */
    // ?v=… : numéro de version ajouté à la publication, pour que les navigateurs prennent la dernière traduction
    var ver = (me && me.match(/\?v=\w+/) || [""])[0];
    if (lang !== "en") document.write('<script src="' + base + 'assets/i18n/en.js' + ver + '"><\/script>');
    document.write('<script src="' + base + 'assets/i18n/' + lang + '.js' + ver + '"><\/script>');
  }

  /* ---------- Traduction d'une phrase ---------- */
  function fill(s, vars) {
    if (!vars) return s;
    return s.replace(/\{(\w+)\}/g, function (all, k) { return vars[k] != null ? vars[k] : all; });
  }
  function tr(code, key, vars) {
    var d = I[code];
    var v = d && Object.prototype.hasOwnProperty.call(d, key) ? d[key] : key;
    return fill(v, vars);
  }
  I.t = function (key, vars) { return tr(lang, key, vars); };
  // Langue des e-mails envoyés au restaurant : français, ou anglais pour les visiteurs étrangers
  I.mailLang = lang === "fr" ? "fr" : "en";
  I.tm = function (key, vars) { return tr(I.mailLang, key, vars); };

  /* ---------- Traduction de la page ---------- */
  var NBSP = / /g;
  var norm = function (s) { return s.replace(/[ \t\r\n]+/g, " ").trim().replace(NBSP, "&nbsp;"); };
  var unNbsp = function (s) { return s.replace(/&nbsp;/g, " ").replace(/&amp;/g, "&"); };
  var hasLetters = function (s) { return /[A-Za-zÀ-ÿ]/.test(s); };
  var ATTRS = ["alt", "aria-label", "title", "placeholder", "data-text", "data-cursor", "content"];
  var FORMAT = { EM: 1, STRONG: 1, B: 1, I: 1, BR: 1, SMALL: 1, MARK: 1 };
  var SKIP = { SCRIPT: 1, STYLE: 1, NOSCRIPT: 1, TEMPLATE: 1, IFRAME: 1, INPUT: 1, TEXTAREA: 1 };

  function isFormat(el) {
    if (FORMAT[el.tagName]) return true;
    // <span class="nowrap"> ou <span data-…> (valeur remplie par le site)
    if (el.tagName === "SPAN") return el.className === "nowrap" || (!el.className && el.attributes.length > 0);
    return false;
  }
  function inlineOnly(el) {
    var all = el.getElementsByTagName("*");
    if (!all.length) return false;
    for (var i = 0; i < all.length; i++) if (!isFormat(all[i])) return false;
    return true;
  }
  function skip(el) {
    return SKIP[el.tagName] || el.getAttribute("translate") === "no" || el.hasAttribute("data-contact");
  }

  function each(fn, keys, el) {
    for (var i = 0; i < ATTRS.length; i++) {
      var a = ATTRS[i];
      if (a === "content" && el.tagName !== "META") continue;
      var v = el.getAttribute(a);
      if (v && hasLetters(v)) fn("attr", norm(v), el, a);
    }
  }

  /* Parcourt la page et appelle fn(type, phrase, élément, attribut) pour chaque
     phrase traduisible. Sert à traduire et à extraire la liste des phrases. */
  function visit(root, fn) {
    (function walk(el) {
      if (skip(el)) return;
      each(fn, null, el);
      if (el.namespaceURI === "http://www.w3.org/2000/svg") {
        if (el.tagName === "textPath" && hasLetters(el.textContent)) fn("text", norm(el.textContent), el);
        else for (var s = el.firstElementChild; s; s = s.nextElementSibling) walk(s);
        return;
      }
      var direct = false;
      for (var n = el.firstChild; n; n = n.nextSibling) if (n.nodeType === 3 && hasLetters(n.data)) direct = true;
      if (direct && inlineOnly(el)) {
        fn("html", norm(el.innerHTML), el);
        var subs = el.getElementsByTagName("*");
        for (var j = 0; j < subs.length; j++) each(fn, null, subs[j]);
        return;
      }
      for (var c = el.firstChild; c; c = c.nextSibling) {
        if (c.nodeType === 3) { if (hasLetters(c.data)) fn("node", norm(c.data), c); }
        else if (c.nodeType === 1) walk(c);
      }
    })(root);
  }
  I.visit = visit;

  /* Référencement : l'adresse canonique reste celle écrite dans la page (version française,
     ou /en pour l'anglais). Les autres langues sont une traduction affichée au visiteur. */

  I.apply = function (root) {
    var d = I[lang];
    if (lang === "fr" || !d) { html.classList.remove("i18n-pending"); return; }
    var has = function (k) { return Object.prototype.hasOwnProperty.call(d, k); };
    if (!root) {
      if (has(norm(document.title))) document.title = unNbsp(d[norm(document.title)]);
      var metas = document.head.querySelectorAll("meta[content]");
      for (var i = 0; i < metas.length; i++) visit(metas[i], doIt);
      root = document.body;
    }
    function doIt(type, key, el, attr) {
      if (!has(key)) return;
      var v = d[key];
      if (type === "attr") el.setAttribute(attr, unNbsp(v));
      else if (type === "html") el.innerHTML = v;
      else if (type === "text") el.textContent = unNbsp(v);
      else {
        var lead = /^\s*/.exec(el.data)[0], trail = /\s*$/.exec(el.data)[0];
        el.data = lead + unNbsp(v) + trail;
      }
    }
    visit(root, doIt);
    html.classList.remove("i18n-pending");
  };

  /* ---------- Sélecteur de langue ---------- */
  I.href = function (code) {
    // Accueil : le français est à « / », l'anglais a sa propre page « /en »
    if (/^\/(index\.html|en\/?(index\.html)?)?$/.test(location.pathname)) {
      return (code === "en" ? "/en" : code === "fr" ? "/" : "/?lang=" + code) + location.hash;
    }
    // Page écrite dans une seule langue (data-lang-page) : les autres langues mènent à l'accueil traduit
    if (document.documentElement.hasAttribute("data-lang-page")) {
      return code === lang ? location.pathname : code === "en" ? "/en" : "/?lang=" + code;
    }
    var u = location.pathname + location.search.replace(/([?&])lang=[a-z]{2}&?/i, "$1").replace(/[?&]$/, "");
    return u + (u.indexOf("?") > -1 ? "&" : "?") + "lang=" + code + location.hash;
  };
  I.choose = function (code) {
    try { localStorage.setItem(STORE, code); } catch (e) {}
  };
  I.buildSwitchers = function () {
    var nodes = document.querySelectorAll("[data-lang-switch]");
    for (var i = 0; i < nodes.length; i++) {
      var box = nodes[i];
      var list = box.querySelector("[data-lang-list]") || box;
      var cur = box.querySelector("[data-lang-current]");
      if (cur) cur.textContent = LANGS[lang].label;
      list.innerHTML = ORDER.map(function (c) {
        return '<a href="' + I.href(c) + '" hreflang="' + LANGS[c].html + '" lang="' + LANGS[c].html + '" data-lang-code="' + c + '"' +
          (c === lang ? ' aria-current="true"' : "") + ' translate="no">' + LANGS[c].name + "</a>";
      }).join("");
      list.addEventListener("click", function (e) {
        var a = e.target.closest("a[data-lang-code]");
        if (a) I.choose(a.getAttribute("data-lang-code"));
      });
    }
  };
})();
