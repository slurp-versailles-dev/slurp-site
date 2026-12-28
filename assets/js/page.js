/* ==========================================================================
   SLURP — Pages secondaires (brunch, carte)
   Traduction, sélecteur de langue, menu mobile, horaires et statut « ouvert ».
   Le contenu est déjà écrit dans le HTML : ce script ne fait que l'enrichir.
   ========================================================================== */
(() => {
  "use strict";
  const CFG = window.SLURP_CONFIG;
  const I18N = window.SLURP_I18N && window.SLURP_I18N.t ? window.SLURP_I18N
    : { t: (s, v) => s.replace(/\{(\w+)\}/g, (a, k) => (v && v[k] != null ? v[k] : a)), lang: "fr" };
  const T = I18N.t, LANG = I18N.lang || "fr";
  if (I18N.apply) I18N.apply();
  if (I18N.buildSwitchers) I18N.buildSwitchers();
  const $ = (s, c = document) => c.querySelector(s);
  const $$ = (s, c = document) => Array.from(c.querySelectorAll(s));

  /* ---------- Menu mobile ---------- */
  const header = $("[data-header]"), burger = $("[data-burger]"), menu = $("[data-menu]");
  const setMenu = (open) => {
    document.body.classList.toggle("menu-open", open);
    burger.setAttribute("aria-expanded", String(open));
    burger.setAttribute("aria-label", T(open ? "Fermer le menu" : "Ouvrir le menu"));
    menu.setAttribute("aria-hidden", String(!open));
  };
  if (burger && menu) {
    burger.addEventListener("click", () => setMenu(!document.body.classList.contains("menu-open")));
    $$("a", menu).forEach((a) => a.addEventListener("click", () => setMenu(false)));
    document.addEventListener("keydown", (e) => { if (e.key === "Escape") setMenu(false); });
  }
  if (header) {
    let lastY = 0;
    window.addEventListener("scroll", () => {
      const y = window.scrollY;
      header.classList.toggle("is-scrolled", y > 40);
      if (!document.body.classList.contains("menu-open")) header.classList.toggle("is-hidden", y > lastY && y > 400);
      lastY = y;
    }, { passive: true });
  }

  /* ---------- Gouttes décoratives (même motif que l'accueil) ---------- */
  const DROPS = window.SLURP_GOUTTES;
  if (DROPS) $$("[data-drops]").forEach((el) => {
    const band = el.dataset.drops === "band", W = band ? DROPS.w * 2 : DROPS.w;
    const paths = DROPS.paths.map((d) => `<path d="${d}"/>`).join("");
    el.innerHTML = `<svg viewBox="0 0 ${W} ${DROPS.h}" preserveAspectRatio="${band ? "xMidYMax" : "xMidYMid"} slice" focusable="false"><g>${paths}</g>` +
      (band ? `<g transform="translate(${W} 0) scale(-1 1)">${paths}</g>` : "") + "</svg>";
  });

  if (!CFG) return;

  /* ---------- Horaires (dans la langue du visiteur) ---------- */
  const LOCALES = { fr: "fr-FR", en: "en-GB", de: "de-DE", es: "es-ES", zh: "zh-CN", ja: "ja-JP" };
  const FRJ = ["dimanche", "lundi", "mardi", "mercredi", "jeudi", "vendredi", "samedi"];
  const JOURS = LANG === "fr" ? FRJ
    : Array.from({ length: 7 }, (_, i) => new Intl.DateTimeFormat(LOCALES[LANG] || "fr-FR", { weekday: "long" }).format(new Date(2024, 0, 7 + i)));
  const fmtH = (hhmm) => (LANG === "fr" ? hhmm.replace(":", "h") : hhmm.replace(/^0/, ""));
  const parisNow = () => {
    const p = new Intl.DateTimeFormat("en-CA", { timeZone: "Europe/Paris", year: "numeric", month: "2-digit", day: "2-digit", hour: "2-digit", minute: "2-digit", hour12: false })
      .formatToParts(new Date()).reduce((a, x) => (a[x.type] = x.value, a), {});
    return new Date(+p.year, +p.month - 1, +p.day, +p.hour % 24, +p.minute);
  };
  const toMin = (s) => { const [h, m] = s.split(":").map(Number); return h * 60 + m; };

  const isoDate = (d) => `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, "0")}-${String(d.getDate()).padStart(2, "0")}`;
  const longDate = (d) => new Intl.DateTimeFormat(LOCALES[LANG] || "fr-FR", { weekday: "long", day: "numeric", month: "long" }).format(d);
  // Horaires d'une date : jour particulier (horairesSpeciaux) ou jour habituel
  const addDays = (d, n) => new Date(d.getFullYear(), d.getMonth(), d.getDate() + n);
  const hoursOf = (d) => {
    const s = CFG.horairesSpeciaux || {}, k = isoDate(d);
    return Object.prototype.hasOwnProperty.call(s, k) ? s[k] : CFG.horaires[d.getDay()];
  };
  const pastMidnight = (h) => !!h && toMin(h.fermeture) <= toMin(h.ouverture);
  // Horaires en cours à cet instant (y compris une soirée de la veille qui finit après minuit), sinon null
  const openNow = (now) => {
    const mins = now.getHours() * 60 + now.getMinutes(), y = hoursOf(addDays(now, -1)), h = hoursOf(now);
    if (pastMidnight(y) && mins < toMin(y.fermeture)) return y;
    return h && mins >= toMin(h.ouverture) && (pastMidnight(h) || mins < toMin(h.fermeture)) ? h : null;
  };
  // Lignes « jeudi 31 décembre : … » pour les jours particuliers des 14 prochains jours
  const specialRows = (now, label) => Object.keys(CFG.horairesSpeciaux || {}).sort()
    .filter((k) => k >= isoDate(now) && k <= isoDate(addDays(now, 14)))
    .map((k) => {
      const [y, m, d] = k.split("-").map(Number), n = longDate(new Date(y, m - 1, d));
      return `<li class="hours__special"><span>${n.charAt(0).toUpperCase() + n.slice(1)}</span><span>${label(CFG.horairesSpeciaux[k])}</span></li>`;
    }).join("");

  /* ---------- Événement daté : retiré tout seul le lendemain ---------- */
  $$("[data-event]").forEach((el) => {
    if (isoDate(parisNow()) <= el.dataset.eventFin) return;
    if (el.tagName === "IFRAME") el.src = el.dataset.srcApres; // réservation habituelle, sans date imposée
    else el.remove();
  });
  $$("[data-event-apres]").forEach((el) => (el.hidden = isoDate(parisNow()) <= el.dataset.eventApres));

  const today = parisNow().getDay();
  const CLOSED = T("Fermé");
  const label = (h) => (h ? `${fmtH(h.ouverture)} – ${fmtH(h.fermeture)}` : CLOSED);
  const groups = [];
  [1, 2, 3, 4, 5, 6, 0].forEach((d) => {
    const l = label(CFG.horaires[d]), last = groups[groups.length - 1];
    if (last && last.l === l) last.days.push(d); else groups.push({ l, days: [d] });
  });
  const html = groups.map((g) => {
    const a = JOURS[g.days[0]], b = JOURS[g.days[g.days.length - 1]];
    const name = g.days.length > 1 ? `${a} → ${b}` : a;
    const cls = [g.days.includes(today) ? "is-today" : "", g.l === CLOSED ? "is-closed" : ""].join(" ").trim();
    return `<li class="${cls}"><span>${name.charAt(0).toUpperCase() + name.slice(1)}</span><span>${g.l}</span></li>`;
  }).join("");
  $$("[data-hours]").forEach((ul) => (ul.innerHTML = html + specialRows(parisNow(), label)));

  /* ---------- Ouvert / fermé ---------- */
  const current = openNow(parisNow()), open = !!current;
  $$("[data-status]").forEach((el) => {
    el.classList.toggle("is-open", open);
    const t = $(".status__text", el);
    if (t) t.textContent = open ? T("Ouvert · jusqu'à {h}", { h: fmtH(current.fermeture) }) : T("Fermé");
  });
})();
