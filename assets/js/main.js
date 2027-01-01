/* ==========================================================================
   SLURP — Interactions & motion design
   ========================================================================== */
(() => {
  "use strict";

  const CFG = window.SLURP_CONFIG;
  const CARTE = window.SLURP_CARTE || [];

  /* Traductions (assets/js/i18n.js + assets/i18n/*.js) */
  const I18N = window.SLURP_I18N && window.SLURP_I18N.t ? window.SLURP_I18N
    : { t: (s, v) => s.replace(/\{(\w+)\}/g, (a, k) => (v && v[k] != null ? v[k] : a)), lang: "fr", mailLang: "fr", info: { locale: "fr-FR", zenchef: "fr" } };
  if (!I18N.tm) I18N.tm = I18N.t;
  const T = I18N.t, TM = I18N.tm;
  const LANG = I18N.lang;
  const CJK = !!(I18N.info && I18N.info.cjk);
  if (I18N.apply) I18N.apply();
  if (I18N.buildSwitchers) I18N.buildSwitchers();
  const $ = (s, c = document) => c.querySelector(s);
  const $$ = (s, c = document) => Array.from(c.querySelectorAll(s));

  const hasGSAP = typeof window.gsap !== "undefined";
  const reduceMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  const finePointer = window.matchMedia("(hover: hover) and (pointer: fine)").matches;
  const animate = hasGSAP && !reduceMotion;

  // Si GSAP n'a pas pu se charger, on affiche tout le contenu normalement
  if (!hasGSAP) document.documentElement.classList.remove("js");

  /* ------------------------------------------------------------------
     Utilitaires date / heure (heure de Paris)
     ------------------------------------------------------------------ */
  const FR = {
    jours: ["dimanche", "lundi", "mardi", "mercredi", "jeudi", "vendredi", "samedi"],
    joursCourts: ["Dim", "Lun", "Mar", "Mer", "Jeu", "Ven", "Sam"],
    mois: ["janvier", "février", "mars", "avril", "mai", "juin", "juillet", "août", "septembre", "octobre", "novembre", "décembre"],
    moisCourts: ["janv.", "févr.", "mars", "avr.", "mai", "juin", "juil.", "août", "sept.", "oct.", "nov.", "déc."],
  };
  const LOCALES = { fr: "fr-FR", en: "en-GB", de: "de-DE", es: "es-ES", zh: "zh-CN", ja: "ja-JP" };
  const fmt = (code, opts) => (d) => new Intl.DateTimeFormat(LOCALES[code] || "fr-FR", opts).format(d);
  const names = (code, n, mk, opts) => code === "fr" ? null : Array.from({ length: n }, (_, i) => fmt(code, opts)(mk(i)));
  const JOURS = names(LANG, 7, (i) => new Date(2024, 0, 7 + i), { weekday: "long" }) || FR.jours;
  const JOURS_COURTS = names(LANG, 7, (i) => new Date(2024, 0, 7 + i), { weekday: "short" }) || FR.joursCourts;
  const MOIS_COURTS = names(LANG, 12, (i) => new Date(2024, i, 15), { month: "short" }) || FR.moisCourts;
  const dateIn = (code) => code === "fr"
    ? (d) => `${FR.jours[d.getDay()]} ${d.getDate()} ${FR.mois[d.getMonth()]}`
    : fmt(code, { weekday: "long", day: "numeric", month: "long" });

  const parisNow = () => {
    const parts = new Intl.DateTimeFormat("en-CA", {
      timeZone: "Europe/Paris", year: "numeric", month: "2-digit", day: "2-digit",
      hour: "2-digit", minute: "2-digit", hour12: false,
    }).formatToParts(new Date()).reduce((a, p) => (a[p.type] = p.value, a), {});
    return new Date(+parts.year, +parts.month - 1, +parts.day, +parts.hour % 24, +parts.minute);
  };
  const toMin = (hhmm) => { const [h, m] = hhmm.split(":").map(Number); return h * 60 + m; };
  const hourIn = (code) => (hhmm) => code === "fr" ? hhmm.replace(":", "h") : hhmm.replace(/^0/, "");
  const fmtH = hourIn(LANG), fmtHM = hourIn(I18N.mailLang || "fr");
  const isoDate = (d) => `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, "0")}-${String(d.getDate()).padStart(2, "0")}`;
  const longDate = dateIn(LANG), longDateM = dateIn(I18N.mailLang || "fr");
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
  // Lignes « mercredi 14 juillet : … » pour les jours particuliers des 14 prochains jours
  const specialRows = (now, label) => Object.keys(CFG.horairesSpeciaux || {}).sort()
    .filter((k) => k >= isoDate(now) && k <= isoDate(addDays(now, 14)))
    .map((k) => {
      const [y, m, d] = k.split("-").map(Number), n = longDate(new Date(y, m - 1, d));
      return `<li class="hours__special"><span>${n.charAt(0).toUpperCase() + n.slice(1)}</span><span>${label(CFG.horairesSpeciaux[k])}</span></li>`;
    }).join("");
  const telHref = (t) => "tel:+33" + t.replace(/\s/g, "").replace(/^0/, "");

  /* ------------------------------------------------------------------
     Contacts & horaires
     ------------------------------------------------------------------ */
  function fillContacts() {
    const c = CFG.contact;
    $$('[data-contact="adresse"]').forEach((el) => (el.textContent = c.adresse));
    $$('[data-contact="ville"]').forEach((el) => (el.textContent = c.ville));
    $$('[data-contact="adresse-complete"]').forEach((el) => (el.textContent = `${c.adresse}, ${c.ville}`));
    $$("[data-contact-maps]").forEach((el) => { el.href = c.mapsLien; el.target = "_blank"; el.rel = "noopener"; });
    $$("[data-contact-mail]").forEach((el) => { el.href = "mailto:" + c.email; el.textContent = c.email; });
    $$("[data-contact-insta]").forEach((el) => { el.href = `https://www.instagram.com/${c.instagram}/`; el.textContent = "@" + c.instagram; });
    $$("[data-contact-tel]").forEach((el) => { el.href = telHref(c.telephones[0]); el.textContent = c.telephones[0]; });
    $$("[data-contact-tels]").forEach((el) => {
      el.innerHTML = c.telephones.map((t) => `<a class="link-underline" href="${telHref(t)}">${t}</a>`).join("");
    });
    $$("[data-max-pax]").forEach((el) => (el.textContent = CFG.reservation.couvertsMax));
    $$("[data-year]").forEach((el) => (el.textContent = new Date().getFullYear()));
    const map = $("[data-map]");
    if (map) map.setAttribute("data-src", c.mapsEmbed); // chargée par consent.js si le visiteur accepte
  }

  // Avant le premier jour d'ouverture : Slurp est fermé, on annonce la date
  const beforeOpening = () => !!CFG.premiereOuverture && isoDate(parisNow()) < CFG.premiereOuverture;
  function openingInfo(withWeekday) {
    const [y, m, d] = CFG.premiereOuverture.split("-").map(Number);
    const day = new Date(y, m - 1, d);
    const fmt = withWeekday ? { weekday: "long", day: "numeric", month: "long" } : { day: "numeric", month: "long" };
    const h = CFG.horaires[day.getDay()];
    return {
      date: new Intl.DateTimeFormat((I18N.info && I18N.info.locale) || "fr-FR", fmt).format(day),
      h: h ? fmtH(h.ouverture) : "",
    };
  }

  /* Événement à la une (accueil) : retiré de la page le lendemain de data-event-fin */
  function renderEvent() {
    const today = isoDate(parisNow());
    $$("[data-event]").forEach((el) => { if (today > el.dataset.eventFin) el.remove(); });
  }

  function renderHours() {
    const lists = $$("[data-hours]");
    if (!lists.length) return;
    const today = parisNow().getDay();
    const order = [1, 2, 3, 4, 5, 6, 0];
    const CLOSED = T("Fermé");
    const label = (h) => (h ? `${fmtH(h.ouverture)} – ${fmtH(h.fermeture)}` : CLOSED);
    // on regroupe les jours consécutifs aux horaires identiques
    const groups = [];
    order.forEach((d) => {
      const l = label(CFG.horaires[d]);
      const last = groups[groups.length - 1];
      if (last && last.l === l) last.days.push(d);
      else groups.push({ l, days: [d] });
    });
    const html = groups.map((g) => {
      const first = JOURS[g.days[0]], lastD = JOURS[g.days[g.days.length - 1]];
      const name = g.days.length > 1 ? `${first} → ${lastD}` : first;
      const cls = [g.days.includes(today) ? "is-today" : "", g.l === CLOSED ? "is-closed" : ""].join(" ").trim();
      return `<li class="${cls}"><span>${name.charAt(0).toUpperCase() + name.slice(1)}</span><span>${g.l}</span></li>`;
    }).join("");
    const note = beforeOpening()
      ? `<li class="hours__note">${T("Nous ouvrons le {date} : première journée dès {h}. D'ici là, le lieu est fermé.", openingInfo(true))}</li>`
      : "";
    const special = specialRows(parisNow(), label);
    lists.forEach((list) => (list.innerHTML = note + html + special));
  }

  function renderStatus() {
    const now = parisNow();
    const mins = now.getHours() * 60 + now.getMinutes();
    const h = hoursOf(now), current = openNow(now);
    let open = false, text, hoursText;

    if (current) {
      open = true;
      text = T("Ouvert · jusqu'à {h}", { h: fmtH(current.fermeture) });
    } else if (h && mins < toMin(h.ouverture)) {
      text = T("Ouvre aujourd'hui à {h}", { h: fmtH(h.ouverture) });
    } else {
      // prochain jour d'ouverture
      let i = 1, next;
      while (i <= 7 && !(next = hoursOf(addDays(now, i)))) i++;
      const when = i === 1 ? T("demain") : JOURS[addDays(now, i).getDay()];
      text = next ? T("Fermé · ouvre {jour} à {h}", { jour: when, h: fmtH(next.ouverture) }) : T("Fermé");
    }
    hoursText = h ? T("Aujourd'hui : {de} – {a}", { de: fmtH(h.ouverture), a: fmtH(h.fermeture) }) : T("Fermé aujourd'hui");
    if (beforeOpening()) {
      open = false;
      text = T("Ouverture le {date} dès {h}", openingInfo(false));
      hoursText = T("Fermé pour le moment");
    }

    $$("[data-status]").forEach((el) => {
      el.classList.toggle("is-open", open);
      el.classList.toggle("is-closed", !open);
      $(".status__text", el).textContent = text;
    });
    $$("[data-today-hours]").forEach((el) => (el.textContent = hoursText));

    // Bandeau en haut de l'accueil : annonce de l'ouverture
    const pill = $(".hero__eyebrow");
    if (pill && beforeOpening()) {
      pill.classList.add("hero__eyebrow--opening");
      pill.innerHTML = `<span class="pill__dot"></span>${T("Ouverture le {date} dès {h}", openingInfo(true))}`;
    }
  }

  /* ------------------------------------------------------------------
     La carte (onglets)
     ------------------------------------------------------------------ */
  function renderCarte() {
    const tabs = $("[data-tabs]");
    const panels = $("[data-carte-panels]");
    if (!tabs || !panels) return;
    // La carte est déjà écrite dans le HTML (pour les moteurs de recherche) : on la reconstruit traduite
    if (CARTE.length) { $$(".tab", tabs).forEach((t) => t.remove()); panels.innerHTML = ""; }

    CARTE.forEach((cat, i) => {
      const tab = document.createElement("button");
      tab.className = "tab";
      tab.type = "button";
      tab.id = `tab-${cat.id}`;
      tab.setAttribute("role", "tab");
      tab.setAttribute("aria-controls", `panel-${cat.id}`);
      tab.setAttribute("aria-selected", i === 0 ? "true" : "false");
      tab.tabIndex = i === 0 ? 0 : -1;
      tab.dataset.tab = cat.id;
      tab.textContent = T(cat.titre);
      tabs.appendChild(tab);

      const panel = document.createElement("div");
      panel.className = "carte__panel" + (cat.compact ? " carte__panel--compact" : "");
      panel.id = `panel-${cat.id}`;
      panel.setAttribute("role", "tabpanel");
      panel.setAttribute("aria-labelledby", tab.id);
      if (i !== 0) panel.hidden = true;
      panel.innerHTML = `
        ${cat.note ? `<p class="carte__note">${T(cat.note)}</p>` : ""}
        ${cat.alerte ? `<p class="carte__alerte">${T(cat.alerte)}</p>` : ""}
        <div class="carte__groups">
          ${cat.groupes.map((g) => `
            <div class="carte__group">
              <h3 class="carte__group-title">${T(g.titre)}</h3>
              ${g.plats.map((p) => `
                <article class="dish${p.desc || (p.tags && p.tags.length) ? "" : " dish--compact"}">
                  <h4 class="dish__name">${T(p.nom)}</h4>
                  <span class="dish__price">${String(p.prix).includes("€") ? p.prix.replace(/ €/g, "&nbsp;€") : p.prix + "&nbsp;€"}</span>
                  ${p.desc ? `<p class="dish__desc">${T(p.desc)}</p>` : ""}
                  ${p.tags && p.tags.length ? `<div class="dish__tags">${p.tags.map((t) => `<span class="tag">${T(t)}</span>`).join("")}</div>` : ""}
                </article>`).join("")}
              ${g.note ? `<p class="carte__group-note">${T(g.note)}</p>` : ""}
              ${g.alerte ? `<p class="carte__alerte carte__alerte--group">${T(g.alerte)}</p>` : ""}
            </div>`).join("")}
        </div>`;
      panels.appendChild(panel);
    });

    const indicator = $(".tabs__indicator", tabs);
    const moveIndicator = (tab) => {
      indicator.style.width = tab.offsetWidth + "px";
      indicator.style.transform = `translateX(${tab.offsetLeft}px)`;
      indicator.style.top = tab.offsetTop + "px";
      indicator.style.height = tab.offsetHeight + "px";
    };

    const select = (id, focus = false) => {
      $$(".tab", tabs).forEach((t) => {
        const on = t.dataset.tab === id;
        t.setAttribute("aria-selected", on);
        t.tabIndex = on ? 0 : -1;
        if (on) { moveIndicator(t); if (focus) t.focus(); }
      });
      $$(".carte__panel", panels).forEach((p) => {
        const on = p.id === `panel-${id}`;
        p.hidden = !on;
        if (on && animate) {
          gsap.fromTo($$(".carte__note, .carte__alerte, .carte__group-title, .dish", p),
            { y: 24, opacity: 0 },
            { y: 0, opacity: 1, duration: .8, ease: "expo.out", stagger: .045, overwrite: true });
        }
      });
      if (window.ScrollTrigger) ScrollTrigger.refresh();
    };

    tabs.addEventListener("click", (e) => {
      const t = e.target.closest(".tab");
      if (t) select(t.dataset.tab);
    });
    tabs.addEventListener("keydown", (e) => {
      const list = $$(".tab", tabs);
      const i = list.indexOf(document.activeElement);
      if (i < 0) return;
      if (e.key === "ArrowRight") { e.preventDefault(); select(list[(i + 1) % list.length].dataset.tab, true); }
      if (e.key === "ArrowLeft") { e.preventDefault(); select(list[(i - 1 + list.length) % list.length].dataset.tab, true); }
    });

    const first = $(".tab", tabs);
    if (first) {
      requestAnimationFrame(() => moveIndicator(first));
      document.fonts && document.fonts.ready.then(() => moveIndicator($('.tab[aria-selected="true"]', tabs)));
      window.addEventListener("resize", () => moveIndicator($('.tab[aria-selected="true"]', tabs)));
    }

    // liens « Voir les cafés » etc.
    $$("[data-tab-link]").forEach((a) => a.addEventListener("click", () => select(a.dataset.tabLink)));
  }

  /* ------------------------------------------------------------------
     Réservation
     ------------------------------------------------------------------ */
  const Booking = (() => {
    const form = $("[data-booking]");
    if (!form) return { setService() {} };
    const R = CFG.reservation;

    // Réservations pas encore ouvertes : on remplace le formulaire par un message.
    if (R.ouvertureLe && isoDate(parisNow()) < R.ouvertureLe) {
      const [y, m, d] = R.ouvertureLe.split("-").map(Number);
      const date = new Intl.DateTimeFormat((I18N.info && I18N.info.locale) || "fr-FR", { day: "numeric", month: "long" }).format(new Date(y, m - 1, d));
      const tel = CFG.contact.telephones[0];
      const pause = document.createElement("div");
      pause.className = "booking booking--pause";
      pause.innerHTML = `<svg class="booking__done-emblem" aria-hidden="true"><use href="#sym-emblem"/></svg>`
        + `<h3>${T("Réservations bientôt ouvertes")}</h3>`
        + `<p>${T("Les réservations en ligne ouvrent le {date}. D'ici là, une question ? Appelez-nous au {tel}.", { date: `<strong>${date}</strong>`, tel: `<a class="link-underline" href="${telHref(tel)}">${tel}</a>` })}</p>`;
      form.replaceWith(pause);
      return { setService() {} };
    }

    // Zenchef : le module de réservation est intégré directement dans la page, à la place du formulaire
    if (R.zenchefRid && String(R.zenchefRid).trim()) {
      const zl = (I18N.info && I18N.info.zenchef) || "fr";
      const color = String(R.zenchefCouleur || "925737").replace("#", "");
      const box = document.createElement("div");
      box.className = "booking booking--zenchef";
      box.innerHTML = `<iframe src="https://bookings.zenchef.com/results?rid=${encodeURIComponent(R.zenchefRid)}&lang=${zl}&sdk=1&primaryColor=${color}" title="${T("Réserver une table chez Slurp")}" loading="lazy"></iframe>`;
      form.replaceWith(box);
      return { setService() {} };
    }
    const useZenchef = !!(R.zenchefRid && String(R.zenchefRid).trim());
    const state = { service: "brunch", pax: 2, date: null, slot: null };

    const paxWrap = $("[data-pax]", form);
    const daysWrap = $("[data-days]", form);
    const slotsWrap = $("[data-slots]", form);
    const slotsEmpty = $("[data-slots-empty]", form);
    const recap = $("[data-recap]", form);
    const submit = $("[data-submit]", form);
    const error = $("[data-booking-error]", form);
    const done = $("[data-booking-done]", form);

    // Libellés des services selon la config
    Object.entries(CFG.services).forEach(([k, s]) => {
      const hint = $(`[data-service-hint="${k}"]`, form);
      if (hint) {
        const days = Object.keys(s.creneaux).map(Number);
        const first = Object.values(s.creneaux).flat().sort()[0];
        hint.textContent = summarizeDays(days) + (k === "soir" && first ? T(", dès {h}", { h: fmtH(first).replace("h00", "h") }) : "");
      }
    });

    function summarizeDays(days) {
      const order = [1, 2, 3, 4, 5, 6, 0].filter((d) => days.includes(d));
      if (order.length === 7) return T("Tous les jours");
      // plage consécutive ?
      const seq = [1, 2, 3, 4, 5, 6, 0];
      const idx = order.map((d) => seq.indexOf(d));
      const consecutive = idx.every((v, i) => i === 0 || v === idx[i - 1] + 1);
      const cap = (s) => s.charAt(0).toUpperCase() + s.slice(1);
      if (consecutive && order.length > 2) return `${cap(JOURS[order[0]])} → ${JOURS[order[order.length - 1]]}`;
      return cap(order.map((d) => JOURS[d]).join(", "));
    }

    if (useZenchef) {
      $$("[data-fallback-only]", form).forEach((el) => (el.hidden = true));
      $(".btn__label span", submit).textContent = T("Voir les disponibilités");
      $(".btn__label span", submit).dataset.text = T("Voir les disponibilités");
    }

    // Nombre de personnes
    for (let n = 1; n <= R.couvertsMax; n++) {
      const b = document.createElement("button");
      b.type = "button"; b.className = "chip"; b.textContent = n;
      b.setAttribute("aria-pressed", n === state.pax);
      b.setAttribute("aria-label", T(n > 1 ? "{n} personnes" : "{n} personne", { n }));
      b.addEventListener("click", () => { state.pax = n; $$(".chip", paxWrap).forEach((c) => c.setAttribute("aria-pressed", c === b)); update(); });
      paxWrap.appendChild(b);
    }
    const more = document.createElement("a");
    more.className = "chip chip--more";
    more.href = telHref(CFG.contact.telephones[0]);
    more.textContent = T("{n}+ : appelez-nous", { n: R.couvertsMax + 1 });
    paxWrap.appendChild(more);

    function slotsFor(date) {
      const all = (CFG.services[state.service].creneaux[date.getDay()] || []);
      const now = parisNow();
      if (isoDate(date) !== isoDate(now)) return all;
      const limit = now.getHours() * 60 + now.getMinutes() + (R.delaiMinutes || 0);
      return all.filter((s) => toMin(s) >= limit);
    }

    function renderDays() {
      daysWrap.innerHTML = "";
      const start = parisNow(); start.setHours(0, 0, 0, 0);
      let firstAvailable = null;
      for (let i = 0; i < R.joursOuverts; i++) {
        const d = new Date(start); d.setDate(start.getDate() + i);
        const available = slotsFor(d).length > 0;
        const iso = isoDate(d);
        if (available && !firstAvailable) firstAvailable = iso;
        const b = document.createElement("button");
        b.type = "button"; b.className = "day"; b.dataset.date = iso;
        b.disabled = !available;
        b.setAttribute("aria-label", longDate(d) + (available ? "" : ` (${T("indisponible")})`));
        b.innerHTML = `<span class="day__dow">${i === 0 ? T("Auj.") : i === 1 ? T("Dem.") : JOURS_COURTS[d.getDay()]}</span><span class="day__num">${d.getDate()}</span><span class="day__month">${MOIS_COURTS[d.getMonth()]}</span>`;
        b.addEventListener("click", () => { state.date = iso; state.slot = null; syncDays(); renderSlots(); update(); });
        daysWrap.appendChild(b);
      }
      // garde la date choisie si elle reste possible
      const still = state.date && $(`.day[data-date="${state.date}"]:not([disabled])`, daysWrap);
      if (!still) state.date = firstAvailable;
      syncDays();
    }
    function syncDays() {
      $$(".day", daysWrap).forEach((d) => d.setAttribute("aria-pressed", d.dataset.date === state.date));
    }
    $("[data-days-prev]", form).addEventListener("click", () => daysWrap.scrollBy({ left: -daysWrap.clientWidth * .8, behavior: "smooth" }));
    $("[data-days-next]", form).addEventListener("click", () => daysWrap.scrollBy({ left: daysWrap.clientWidth * .8, behavior: "smooth" }));

    function renderSlots() {
      slotsWrap.innerHTML = "";
      if (!state.date) { slotsEmpty.hidden = false; return; }
      const [y, m, d] = state.date.split("-").map(Number);
      const slots = slotsFor(new Date(y, m - 1, d));
      slotsEmpty.hidden = slots.length > 0;
      if (state.slot && !slots.includes(state.slot)) state.slot = null;
      slots.forEach((s) => {
        const b = document.createElement("button");
        b.type = "button"; b.className = "chip"; b.textContent = fmtH(s);
        b.setAttribute("aria-pressed", s === state.slot);
        b.addEventListener("click", () => { state.slot = s; $$(".chip", slotsWrap).forEach((c) => c.setAttribute("aria-pressed", c === b)); update(); });
        slotsWrap.appendChild(b);
      });
      if (animate) gsap.fromTo(slotsWrap.children, { y: 12, opacity: 0 }, { y: 0, opacity: 1, duration: .6, ease: "expo.out", stagger: .025 });
    }

    function recapText() {
      const s = T(CFG.services[state.service].label);
      if (useZenchef) return `<strong>${s}</strong> · ` + T("choisissez votre jour, votre heure et le nombre de personnes à l'étape suivante.");
      const parts = [`<strong>${s}</strong>`, T("{n} pers.", { n: state.pax })];
      if (state.date) { const [y, m, d] = state.date.split("-").map(Number); parts.push(longDate(new Date(y, m - 1, d))); }
      parts.push(state.slot ? `<strong>${fmtH(state.slot)}</strong>` : T("heure à choisir"));
      return parts.join(" · ");
    }

    function update() {
      const html = recapText();
      if (recap.innerHTML !== html) {
        if (animate) {
          gsap.to(recap, { opacity: 0, y: -6, duration: .18, onComplete: () => {
            recap.innerHTML = html;
            gsap.fromTo(recap, { opacity: 0, y: 8 }, { opacity: 1, y: 0, duration: .45, ease: "expo.out" });
          } });
        } else recap.innerHTML = html;
      }
      error.hidden = true;
    }

    function setService(v) {
      const input = $(`input[name="service"][value="${v}"]`, form);
      if (!input) return;
      input.checked = true;
      state.service = v;
      if (!useZenchef) { renderDays(); renderSlots(); }
      update();
    }
    $$('input[name="service"]', form).forEach((i) => i.addEventListener("change", () => setService(i.value)));

    function showError(msg) {
      error.textContent = msg; error.hidden = false;
      if (animate) gsap.fromTo(error, { x: -8 }, { x: 0, duration: .5, ease: "elastic.out(1, .4)" });
    }

    /* Module Zenchef officiel (SDK), chargé seulement au premier clic :
       aucun service tiers n'est contacté tant que le visiteur ne veut pas réserver. */
    const zcLang = (I18N.info && I18N.info.zenchef) || "fr";
    const zcUrl = () => `https://bookings.zenchef.com/results?rid=${encodeURIComponent(R.zenchefRid)}&lang=${zcLang}`;
    let zcState = null;
    function openZenchef() {
      if (window.ZenchefWidget) { window.ZenchefWidget.open(); return; }
      if (zcState === "loading") return;
      if (zcState === "failed") { window.open(zcUrl(), "_blank", "noopener"); return; }
      zcState = "loading";
      const cfg = document.createElement("div");
      cfg.className = "zc-widget-config";
      cfg.setAttribute("data-restaurant", R.zenchefRid);
      cfg.setAttribute("data-lang", zcLang);
      cfg.setAttribute("data-open", "true");
      cfg.setAttribute("data-hide-default-button", "");
      document.body.appendChild(cfg);
      const js = document.createElement("script");
      js.id = "zenchef-sdk"; js.async = true;
      js.src = "https://sdk.zenchef.com/v1/sdk.min.js";
      js.onload = () => { zcState = "ready"; };
      js.onerror = () => { zcState = "failed"; cfg.remove(); window.open(zcUrl(), "_blank", "noopener"); };
      document.head.appendChild(js);
    }
    window.addEventListener("zc-widget-opened", () => lenis && lenis.stop());
    window.addEventListener("zc-widget-closed", () => lenis && lenis.start());

    form.addEventListener("submit", async (e) => {
      e.preventDefault();
      if (useZenchef) { openZenchef(); return; }

      if (!state.date) return showError(T("Choisissez un jour."));
      if (!state.slot) return showError(T("Choisissez un horaire."));
      const fields = ["nom", "telephone", "email"].map((n) => form.elements[n]);
      let ok = true;
      fields.forEach((f) => {
        const valid = f.value.trim() && f.checkValidity();
        f.closest(".field").classList.toggle("is-invalid", !valid);
        if (!valid) ok = false;
      });
      if (!ok) return showError(T("Merci de renseigner votre nom, votre téléphone et un e-mail valide."));

      const [y, m, d] = state.date.split("-").map(Number);
      const dateTxt = longDate(new Date(y, m - 1, d));
      const dateMail = longDateM(new Date(y, m - 1, d)), heureMail = fmtHM(state.slot);
      const svc = TM(CFG.services[state.service].label);
      const data = {
        service: svc, date: dateMail, heure: heureMail, personnes: state.pax,
        nom: form.elements.nom.value.trim(), telephone: form.elements.telephone.value.trim(),
        email: form.elements.email.value.trim(), message: form.elements.message.value.trim(),
      };
      const subject = TM("Réservation {svc} · {date} à {h} · {n} pers.", { svc, date: dateMail, h: heureMail, n: data.personnes });
      const body =
        TM("Bonjour Slurp,\n\nJe souhaite réserver une table :") + "\n\n" +
        `• ${svc}\n• ` + TM("{date} à {h}", { date: dateMail, h: heureMail }) + "\n• " +
        TM(data.personnes > 1 ? "{n} personnes" : "{n} personne", { n: data.personnes }) + "\n\n" +
        TM("Nom : {v}", { v: data.nom }) + "\n" + TM("Téléphone : {v}", { v: data.telephone }) + "\n" + TM("E-mail : {v}", { v: data.email }) + "\n" +
        (data.message ? "\n" + TM("Précision : {v}", { v: data.message }) + "\n" : "") +
        (LANG !== "fr" ? "\n" + TM("Langue du client : {v}", { v: I18N.info.name }) + "\n" : "") + "\n" + TM("Merci !");

      const doneText = $("[data-done-text]", form);
      if (R.modeSecours === "formspree" && R.formspreeId) {
        submit.disabled = true;
        try {
          const res = await fetch(`https://formspree.io/f/${R.formspreeId}`, {
            method: "POST", headers: { "Content-Type": "application/json", Accept: "application/json" },
            body: JSON.stringify({ _subject: subject, ...data }),
          });
          if (!res.ok) throw new Error();
          doneText.textContent = T("Votre demande pour {n} pers. le {date} à {h} est bien envoyée. Nous vous confirmons la table très vite par téléphone ou par e-mail.", { n: state.pax, date: dateTxt, h: fmtH(state.slot) });
        } catch {
          submit.disabled = false;
          return showError(T("L'envoi n'a pas fonctionné. Appelez-nous au {tel}.", { tel: CFG.contact.telephones[0] }));
        }
        submit.disabled = false;
      } else {
        window.location.href = `mailto:${CFG.contact.email}?subject=${encodeURIComponent(subject)}&body=${encodeURIComponent(body)}`;
        doneText.textContent = T("Votre messagerie s'est ouverte avec la demande pré-remplie ({n} pers., {date} à {h}). Il ne reste qu'à l'envoyer : nous vous confirmons la table très vite.", { n: state.pax, date: dateTxt, h: fmtH(state.slot) });
      }
      showDone();
    });

    function showDone() {
      done.hidden = false;
      if (form.getBoundingClientRect().top < 0) scrollToTarget(form);
      if (animate) {
        gsap.fromTo(done, { clipPath: "circle(0% at 50% 100%)" }, { clipPath: "circle(150% at 50% 100%)", duration: 1, ease: "expo.inOut" });
        gsap.fromTo($$(".booking__done > *", form), { y: 30, opacity: 0 }, { y: 0, opacity: 1, duration: .9, ease: "expo.out", stagger: .07, delay: .35 });
        gsap.fromTo($(".booking__done-emblem", form), { rotate: -25, scale: .6 }, { rotate: 0, scale: 1, duration: 1.4, ease: "elastic.out(1, .5)", delay: .35 });
      }
    }
    $("[data-booking-reset]", form).addEventListener("click", () => {
      done.hidden = true; form.reset(); state.slot = null;
      setService("brunch");
      $$(".field", form).forEach((f) => f.classList.remove("is-invalid"));
    });

    if (!useZenchef) { renderDays(); renderSlots(); }
    update();
    return { setService };
  })();


  /* ------------------------------------------------------------------
     Formulaire événements & privatisations
     ------------------------------------------------------------------ */
  (() => {
    const form = $("[data-events-form]");
    if (!form) return;
    const error = $("[data-events-error]", form);
    const done = $("[data-events-done]", form);
    const dateInput = form.elements.date;
    const today = parisNow();
    dateInput.min = isoDate(today);

    const fail = (msg) => {
      error.textContent = msg; error.hidden = false;
      if (window.gsap && !reduceMotion) gsap.fromTo(error, { x: -8 }, { x: 0, duration: .5, ease: "elastic.out(1, .4)" });
    };

    form.addEventListener("submit", async (e) => {
      e.preventDefault();
      error.hidden = true;
      const req = ["date", "personnes", "nom", "telephone", "email"].map((n) => form.elements[n]);
      let ok = true;
      req.forEach((f) => {
        const valid = f.value.trim() && f.checkValidity();
        f.closest(".field").classList.toggle("is-invalid", !valid);
        if (!valid) ok = false;
      });
      if (!ok) {
        const n = +form.elements.personnes.value;
        return fail(T(n > 25 ? "Slurp peut accueillir 25 personnes maximum." : "Merci de remplir la date, le nombre de personnes, votre nom, votre téléphone et un e-mail valide."));
      }
      const f = form.elements;
      const [y, m, d] = f.date.value.split("-").map(Number);
      const dateTxt = longDate(new Date(y, m - 1, d));
      const dateMail = longDateM(new Date(y, m - 1, d));
      const data = {
        evenement: TM(f.type.value), date: dateMail, moment: TM(f.moment.value), personnes: f.personnes.value,
        nom: f.nom.value.trim(), telephone: f.telephone.value.trim(), email: f.email.value.trim(),
        societe: f.societe.value.trim(), message: f.message.value.trim(),
      };
      const subject = TM("Privatisation · {type} · {date} · {n} pers.", { type: data.evenement, date: dateMail, n: data.personnes });
      const body =
        TM("Bonjour Slurp,\n\nJe souhaite organiser un événement chez vous :") + "\n\n" +
        "• " + TM("Type : {v}", { v: data.evenement }) + "\n• " + TM("Date : {v}", { v: `${dateMail} (${data.moment.toLowerCase()})` }) + "\n• " +
        TM("Nombre de personnes : {v}", { v: data.personnes }) + "\n\n" +
        TM("Nom : {v}", { v: data.nom }) + "\n" + (data.societe ? TM("Société : {v}", { v: data.societe }) + "\n" : "") +
        TM("Téléphone : {v}", { v: data.telephone }) + "\n" + TM("E-mail : {v}", { v: data.email }) + "\n" +
        (data.message ? "\n" + TM("Mon projet :") + "\n" + data.message + "\n" : "") +
        (LANG !== "fr" ? "\n" + TM("Langue du client : {v}", { v: I18N.info.name }) + "\n" : "") + "\n" + TM("Merci !");

      const R = CFG.reservation;
      const doneText = $("[data-events-done-text]", form);
      if (R.modeSecours === "formspree" && R.formspreeId) {
        try {
          const res = await fetch(`https://formspree.io/f/${R.formspreeId}`, {
            method: "POST", headers: { "Content-Type": "application/json", Accept: "application/json" },
            body: JSON.stringify({ _subject: subject, ...data }),
          });
          if (!res.ok) throw new Error();
          doneText.textContent = T("Votre demande pour {n} personnes le {date} est bien envoyée. Nous revenons vers vous sous 48 h avec une proposition.", { n: data.personnes, date: dateTxt });
        } catch {
          return fail(T("L'envoi n'a pas fonctionné. Appelez-nous au {tel}.", { tel: CFG.contact.telephones[0] }));
        }
      } else {
        window.location.href = `mailto:${CFG.contact.email}?subject=${encodeURIComponent(subject)}&body=${encodeURIComponent(body)}`;
        doneText.textContent = T("Votre messagerie s'est ouverte avec la demande pré-remplie ({type}, {n} pers., {date}). Il ne reste qu'à l'envoyer : nous revenons vers vous sous 48 h.", { type: T(f.type.value).toLowerCase(), n: data.personnes, date: dateTxt });
      }
      done.hidden = false;
      if (window.gsap && !reduceMotion) {
        gsap.fromTo(done, { clipPath: "circle(0% at 50% 100%)" }, { clipPath: "circle(150% at 50% 100%)", duration: 1, ease: "expo.inOut" });
        gsap.fromTo(done.children, { y: 30, opacity: 0 }, { y: 0, opacity: 1, duration: .9, ease: "expo.out", stagger: .07, delay: .35 });
      }
    });
    $("[data-events-reset]", form).addEventListener("click", () => {
      done.hidden = true; form.reset();
      $$(".field", form).forEach((x) => x.classList.remove("is-invalid"));
    });
  })();


  /* ------------------------------------------------------------------
     Motif de gouttes (carte de visite) : génération des SVG
     ------------------------------------------------------------------ */
  const DROPS = window.SLURP_GOUTTES;
  const dropSets = {};
  $$("[data-drops]").forEach((el) => {
    if (!DROPS) return;
    const kind = el.dataset.drops;
    const NS = "http://www.w3.org/2000/svg";
    const svg = document.createElementNS(NS, "svg");
    const mirror = kind === "band"; // bande large : motif + son miroir côte à côte
    const W = mirror ? DROPS.w * 2 : DROPS.w;
    svg.setAttribute("viewBox", `0 0 ${W} ${DROPS.h}`);
    svg.setAttribute("preserveAspectRatio", kind === "band" ? "xMidYMax slice" : "xMidYMid slice");
    svg.setAttribute("focusable", "false");
    const add = (g) => DROPS.paths.forEach((d) => { const p = document.createElementNS(NS, "path"); p.setAttribute("d", d); g.appendChild(p); });
    const g1 = document.createElementNS(NS, "g"); add(g1); svg.appendChild(g1);
    if (mirror) { const g2 = document.createElementNS(NS, "g"); g2.setAttribute("transform", `translate(${W} 0) scale(-1 1)`); add(g2); svg.appendChild(g2); }
    el.appendChild(svg);
    dropSets[kind] = $$("path", svg);
  });

  /* ------------------------------------------------------------------
     Défilement fluide & ancres
     ------------------------------------------------------------------ */
  let lenis = null;
  if (animate && typeof window.Lenis !== "undefined") {
    lenis = new Lenis({ lerp: 0.09, wheelMultiplier: 1 });
    lenis.on("scroll", ScrollTrigger.update);
    gsap.ticker.add((t) => lenis.raf(t * 1000));
    gsap.ticker.lagSmoothing(0);
  }

  const scrollToTarget = (target) => {
    const off = -($("[data-header]").offsetHeight - 10);
    if (lenis) lenis.scrollTo(target, { offset: target === 0 ? 0 : off, duration: 1.4, easing: (t) => 1 - Math.pow(1 - t, 4) });
    else if (target === 0) window.scrollTo({ top: 0, behavior: "smooth" });
    else target.scrollIntoView({ behavior: reduceMotion ? "auto" : "smooth" });
  };

  document.addEventListener("click", (e) => {
    const a = e.target.closest('a[href^="#"]');
    if (!a) return;
    const id = a.getAttribute("href");
    if (a.dataset.book) Booking.setService(a.dataset.book);
    if (id === "#" ) return;
    const target = id === "#top" ? 0 : $(id);
    if (target === null) return;
    e.preventDefault();
    closeMenu();
    scrollToTarget(target);
    if (id === "#reserver") history.replaceState(null, "", id);
  });

  /* ------------------------------------------------------------------
     Sélecteur de langue
     ------------------------------------------------------------------ */
  $$("[data-lang-toggle]").forEach((btn) => {
    const box = btn.closest("[data-lang-switch]");
    const set = (open) => { box.classList.toggle("is-open", open); btn.setAttribute("aria-expanded", open); };
    btn.addEventListener("click", (e) => { e.stopPropagation(); set(!box.classList.contains("is-open")); });
    document.addEventListener("click", (e) => { if (!box.contains(e.target)) set(false); });
    document.addEventListener("keydown", (e) => { if (e.key === "Escape") set(false); });
    window.addEventListener("scroll", () => set(false), { passive: true });
  });

  /* ------------------------------------------------------------------
     En-tête & menu mobile
     ------------------------------------------------------------------ */
  const header = $("[data-header]");
  const burger = $("[data-burger]");
  const menu = $("[data-menu]");
  function closeMenu() {
    if (!document.body.classList.contains("menu-open")) return;
    document.body.classList.remove("menu-open");
    burger.setAttribute("aria-expanded", "false");
    burger.setAttribute("aria-label", T("Ouvrir le menu"));
    menu.setAttribute("aria-hidden", "true");
    lenis && lenis.start();
  }
  burger.addEventListener("click", () => {
    const open = !document.body.classList.contains("menu-open");
    if (!open) return closeMenu();
    document.body.classList.add("menu-open");
    burger.setAttribute("aria-expanded", "true");
    burger.setAttribute("aria-label", T("Fermer le menu"));
    menu.setAttribute("aria-hidden", "false");
    header.classList.remove("is-hidden");
    lenis && lenis.stop();
  });

  let lastY = 0;
  const onScroll = (y) => {
    header.classList.toggle("is-scrolled", y > 40);
    if (!document.body.classList.contains("menu-open")) {
      header.classList.toggle("is-hidden", y > lastY && y > 400);
    }
    lastY = y;
  };
  if (lenis) lenis.on("scroll", ({ scroll }) => onScroll(scroll));
  else window.addEventListener("scroll", () => onScroll(window.scrollY), { passive: true });

  /* ------------------------------------------------------------------
     Initialisation du contenu
     ------------------------------------------------------------------ */
  fillContacts();
  renderEvent();
  renderHours();
  renderStatus();
  setInterval(renderStatus, 60 * 1000);
  renderCarte();

  if (!animate) {
    $(".loader") && $(".loader").remove();
    return;
  }

  /* ==================================================================
     MOTION DESIGN
     ================================================================== */
  gsap.registerPlugin(ScrollTrigger, SplitText);
  gsap.defaults({ ease: "expo.out" });

  /* ---------- Curseur ---------- */
  if (finePointer) {
    const cursor = $(".cursor");
    const dot = $(".cursor__dot"), ring = $(".cursor__ring"), label = $(".cursor__label");
    const dx = gsap.quickTo(dot, "x", { duration: .15, ease: "power3" });
    const dy = gsap.quickTo(dot, "y", { duration: .15, ease: "power3" });
    const rx = gsap.quickTo(ring, "x", { duration: .55, ease: "power3" });
    const ry = gsap.quickTo(ring, "y", { duration: .55, ease: "power3" });
    window.addEventListener("pointermove", (e) => { dx(e.clientX); dy(e.clientY); rx(e.clientX); ry(e.clientY); cursor.classList.remove("is-hidden"); });
    document.addEventListener("pointerleave", () => cursor.classList.add("is-hidden"));
    document.addEventListener("pointerover", (e) => {
      const withLabel = e.target.closest("[data-cursor]");
      const interactive = e.target.closest("a, button, label, .tab, .day, .chip, input, textarea");
      cursor.classList.toggle("is-label", !!withLabel);
      cursor.classList.toggle("is-hover", !withLabel && !!interactive);
      if (withLabel) label.innerHTML = withLabel.dataset.cursor;
    });
  }

  /* ---------- Boutons magnétiques & remplissage depuis le curseur ---------- */
  if (finePointer) {
    $$(".magnetic").forEach((el) => {
      const strength = el.classList.contains("footer__big") ? .12 : .32;
      const xTo = gsap.quickTo(el, "x", { duration: .8, ease: "elastic.out(1, .4)" });
      const yTo = gsap.quickTo(el, "y", { duration: .8, ease: "elastic.out(1, .4)" });
      el.addEventListener("pointermove", (e) => {
        const r = el.getBoundingClientRect();
        xTo((e.clientX - r.left - r.width / 2) * strength);
        yTo((e.clientY - r.top - r.height / 2) * strength);
      });
      el.addEventListener("pointerleave", () => { xTo(0); yTo(0); });
    });
  }
  $$(".btn").forEach((btn) => {
    const setOrigin = (e) => {
      const r = btn.getBoundingClientRect();
      btn.style.setProperty("--mx", `${e.clientX - r.left}px`);
      btn.style.setProperty("--my", `${e.clientY - r.top}px`);
    };
    btn.addEventListener("pointerenter", setOrigin);
    btn.addEventListener("pointerleave", setOrigin);
  });

  /* ---------- Loader + intro ---------- */
  const firstVisit = !sessionStorage.getItem("slurp-visited");
  sessionStorage.setItem("slurp-visited", "1");
  const loader = $(".loader");
  const intro = gsap.timeline({ paused: true });

  const fontsReady = document.fonts ? document.fonts.ready : Promise.resolve();

  fontsReady.then(() => {
    // Découpage des titres en lignes masquées
    const heroTitle = $("[data-hero-title]");
    const heroSplit = SplitText.create(heroTitle, { type: "lines", mask: "lines", linesClass: "line", aria: "auto" });
    heroTitle.classList.add("split-ready");

    $$("[data-split]").forEach((el) => {
      const split = SplitText.create(el, { type: "lines", mask: "lines", linesClass: "line" });
      el.classList.add("split-ready");
      gsap.from(split.lines, {
        yPercent: 110, duration: 1.3, stagger: .1,
        scrollTrigger: { trigger: el, start: "top 85%" },
      });
    });

    // Phrase « Le lieu » : les mots se colorent au fil du défilement
    $$("[data-fill-words]").forEach((el) => {
      const split = CJK ? SplitText.create(el, { type: "chars", charsClass: "fill-word" })
        : SplitText.create(el, { type: "words", wordsClass: "fill-word" });
      gsap.to(CJK ? split.chars : split.words, {
        opacity: 1, stagger: .1, ease: "none",
        scrollTrigger: { trigger: el, start: "top 80%", end: "bottom 45%", scrub: true },
      });
    });

    intro
      .from(heroSplit.lines, { yPercent: 115, duration: 1.5, stagger: .12 }, 0)
      .to("[data-hero-fade]", { opacity: 1, y: 0, duration: 1.2, stagger: .1 }, .35)
      .fromTo("[data-hero-badge]", { opacity: 0, scale: .4, rotate: -90 }, { opacity: 1, scale: 1, rotate: 0, duration: 1.6, ease: "elastic.out(1, .6)" }, .9)
      .fromTo("[data-hero-card]", { opacity: 0, y: 30 }, { opacity: 1, y: 0, duration: 1.2 }, 1)
      .from([".header__logo", ".nav", ".header__right"], { y: -30, opacity: 0, duration: 1.2, stagger: .08 }, .6);

    if (firstVisit) {
      const lt = gsap.timeline({ onComplete: () => loader.remove() });
      lt.to(".loader__emblem-fill", { clipPath: "inset(0% 0 0 0)", duration: 1.3, ease: "power2.inOut" })
        .from(".loader__word", { y: 20, opacity: 0, duration: .9 }, .3)
        .to(".loader__inner", { y: -40, opacity: 0, duration: .7, ease: "power3.in" }, "+=.15")
        .to(loader, { clipPath: "inset(0 0 100% 0)", duration: 1.1, ease: "expo.inOut" }, "-=.3")
        .add(() => intro.play(), "-=.7");
    } else {
      gsap.to(loader, { opacity: 0, duration: .5, onComplete: () => loader.remove() });
      intro.play(.15);
    }
    lenis && lenis.scrollTo(0, { immediate: true });
    ScrollTrigger.refresh();
  });

  /* ---------- Apparitions au défilement ---------- */
  ScrollTrigger.batch("[data-reveal]", {
    start: "top 88%",
    once: true,
    onEnter: (els) => gsap.to(els, { opacity: 1, y: 0, duration: 1.2, stagger: .09, overwrite: true }),
  });
  $$("[data-reveal-img]").forEach((el) => {
    gsap.to(el, {
      clipPath: "inset(0% 0% 0% 0% round 0px)", duration: 1.6, ease: "expo.inOut",
      scrollTrigger: { trigger: el, start: "top 85%" },
    });
  });

  /* ---------- Parallaxe des images ---------- */
  $$("[data-parallax]").forEach((img) => {
    const amt = parseFloat(img.dataset.parallax) * 100;
    gsap.fromTo(img, { yPercent: -amt / 2 }, {
      yPercent: amt / 2, ease: "none",
      scrollTrigger: { trigger: img.closest("picture, figure, div"), start: "top bottom", end: "bottom top", scrub: true },
    });
  });

  /* ---------- Gouttes : réagissent à la souris ---------- */
  // le cadre de l'accueil « respire » doucement au défilement
  if (dropSets.hero) {
    gsap.to(".hero__drops svg", { scale: 1.08, rotate: 3, ease: "none", scrollTrigger: { trigger: ".hero", start: "top top", end: "bottom top", scrub: true } });
  }

  const dropsFollowMouse = (zone, paths, { radius = 260, strength = 80, spin = 22 } = {}) => {
    if (!zone || !paths || !paths.length || !finePointer) return;
    const items = paths.map((p) => {
      const b = p.getBBox();
      return {
        p, cx: b.x + b.width / 2, cy: b.y + b.height / 2, on: false,
        x: gsap.quickTo(p, "x", { duration: .9, ease: "power3.out" }),
        y: gsap.quickTo(p, "y", { duration: .9, ease: "power3.out" }),
        r: gsap.quickTo(p, "rotation", { duration: 1.2, ease: "power3.out" }),
      };
    });
    gsap.set(paths, { transformOrigin: "50% 50%" });
    let evt = null, raf = 0;
    const update = () => {
      raf = 0;
      if (!evt) return;
      const ctms = new Map();
      items.forEach((it) => {
        const parent = it.p.parentNode;
        let q = ctms.get(parent);
        if (!q) {
          const pt = parent.ownerSVGElement.createSVGPoint();
          pt.x = evt.clientX; pt.y = evt.clientY;
          q = pt.matrixTransform(parent.getScreenCTM().inverse());
          ctms.set(parent, q);
        }
        const dx = it.cx - q.x, dy = it.cy - q.y;
        const dist = Math.hypot(dx, dy) || 1;
        if (dist < radius) {
          const f = Math.pow(1 - dist / radius, 2);
          it.x((dx / dist) * f * strength);
          it.y((dy / dist) * f * strength);
          it.r(f * spin * (dx > 0 ? 1 : -1));
          it.on = true;
        } else if (it.on) {
          it.x(0); it.y(0); it.r(0); it.on = false;
        }
      });
    };
    zone.addEventListener("pointermove", (e) => { evt = e; if (!raf) raf = requestAnimationFrame(update); });
    zone.addEventListener("pointerleave", () => {
      evt = null;
      items.forEach((it) => { it.on = false; });
      gsap.to(paths, { x: 0, y: 0, rotation: 0, duration: 1.4, ease: "elastic.out(1, .45)", overwrite: "auto" });
    });
    // survol d'une goutte : elle gonfle et se fonce légèrement
    paths.forEach((p) => {
      p.addEventListener("pointerenter", () => gsap.to(p, { scale: 1.22, duration: .6, ease: "back.out(3)" }));
      p.addEventListener("pointerleave", () => gsap.to(p, { scale: 1, duration: .9, ease: "elastic.out(1, .5)" }));
    });
  };
  dropsFollowMouse($(".hero__visual"), dropSets.hero, { radius: 300, strength: 90 });
  dropsFollowMouse($(".events__card"), dropSets.card, { radius: 340, strength: 110 });
  dropsFollowMouse($(".footer"), dropSets.band, { radius: 320, strength: 90 });
  dropsFollowMouse($(".reserver"), dropSets.bg, { radius: 380, strength: 120, spin: 30 });

  /* ---------- Hero : léger effet de profondeur au défilement ---------- */
  gsap.to(".hero__text", {
    yPercent: -12, opacity: .25, ease: "none",
    scrollTrigger: { trigger: ".hero", start: "top top", end: "bottom top", scrub: true },
  });
  gsap.to(".badge", {
    rotation: 120, ease: "none",
    scrollTrigger: { trigger: ".hero", start: "top top", end: "bottom top", scrub: true },
  });

  /* ---------- Bandeau défilant (réagit à la vitesse de défilement) ---------- */
  const track = $("[data-marquee]");
  if (track) {
    const group = $(".marquee__group", track);
    track.appendChild(group.cloneNode(true));
    const loop = gsap.to(track, { xPercent: -50, duration: 28, ease: "none", repeat: -1 });
    let dir = 1;
    ScrollTrigger.create({
      trigger: ".marquee", start: "top bottom", end: "bottom top",
      onUpdate: (self) => {
        const v = self.getVelocity();
        if (self.direction !== 0) dir = self.direction;
        const boost = 1 + Math.min(Math.abs(v) / 250, 5);
        gsap.to(loop, { timeScale: boost * dir, duration: .2, overwrite: true, onComplete: () => gsap.to(loop, { timeScale: dir, duration: 1.2, ease: "power2.out" }) });
      },
    });
  }

  /* ---------- Matin, midi & soir ---------- */
  const mm = gsap.matchMedia();
  mm.add("(min-width: 901px)", () => {
    const section = $("[data-moments]");
    const trackEl = $("[data-moments-track]");
    const moments = $$(".moment", trackEl);
    const dots = $$("[data-moment-dot]", section);
    const themes = [
      { bg: "#f1e7d8", fg: "#45432d" },
      { bg: "#925737", fg: "#f1e7d8" }, // terracotta foncé : contraste AA
      { bg: "#45432d", fg: "#f1e7d8" },
    ];
    gsap.set(section, { "--bg": themes[0].bg, "--fg": themes[0].fg });
    const dist = () => trackEl.scrollWidth - window.innerWidth;

    const tl = gsap.timeline({
      scrollTrigger: {
        trigger: section, pin: ".moments__pin", start: "top top",
        end: () => "+=" + dist() * 1.1, scrub: 1, invalidateOnRefresh: true,
        snap: { snapTo: 1 / (moments.length - 1), duration: { min: .3, max: .9 }, delay: .05, ease: "power2.inOut" },
        onUpdate: (self) => {
          const i = Math.round(self.progress * (moments.length - 1));
          dots.forEach((d, j) => d.classList.toggle("is-active", j === i));
        },
      },
    });
    tl.to(trackEl, { x: () => -dist(), ease: "none", duration: 1 }, 0)
      .to(section, { "--bg": themes[1].bg, "--fg": themes[1].fg, duration: .2, ease: "none" }, .3)
      .to(section, { "--bg": themes[2].bg, "--fg": themes[2].fg, duration: .2, ease: "none" }, .8);

    // contenu de chaque moment : léger décalage (parallaxe horizontale)
    moments.forEach((m, i) => {
      if (i === 0) return;
      const start = (i - .9) / (moments.length - 1);
      tl.from($(".moment__body", m), { xPercent: 30, opacity: 0, duration: .35, ease: "power2.out" }, start);
      tl.from($(".moment__media img", m), { scale: 1.35, duration: .45, ease: "power2.out" }, start - .05);
    });
  });

  /* ---------- Galerie : défile horizontalement avec la page ---------- */
  mm.add("(min-width: 901px)", () => {
    const g = $("[data-gallery]");
    if (!g) return;
    gsap.fromTo(g, { x: 0 }, {
      x: () => -Math.max(0, g.scrollWidth - window.innerWidth), ease: "none",
      scrollTrigger: { trigger: ".gallery", start: "top 75%", end: "bottom top", scrub: .8, invalidateOnRefresh: true },
    });
    gsap.from($$(".gallery__item", g), { y: 50, opacity: 0, duration: 1.2, stagger: .06, scrollTrigger: { trigger: ".gallery", start: "top 85%" } });
  });

  /* ---------- Navigation : section active ---------- */
  ["lieu", "moments", "carte", "evenements", "infos"].forEach((id) => {
    const link = $(`.nav__link[href="#${id}"]`);
    const sec = $("#" + id);
    if (!link || !sec) return;
    ScrollTrigger.create({
      trigger: sec, start: "top 50%", end: "bottom 50%",
      onToggle: (self) => link.classList.toggle("is-active", self.isActive),
    });
  });

  /* ---------- Réservation : entrée du formulaire ---------- */
  gsap.from(".booking", {
    y: 80, opacity: 0, rotate: 1.5, duration: 1.4,
    scrollTrigger: { trigger: ".booking", start: "top 88%" },
  });
  gsap.to(".reserver__motif", {
    rotate: 30, yPercent: 20, ease: "none",
    scrollTrigger: { trigger: ".reserver", start: "top bottom", end: "bottom top", scrub: true },
  });

  /* ---------- Pied de page : grand logo qui émerge ---------- */
  gsap.from("[data-footer-word]", {
    yPercent: 45, scaleY: .7, transformOrigin: "50% 100%", ease: "none",
    scrollTrigger: { trigger: "[data-footer-word]", start: "top bottom", end: "bottom bottom", scrub: true },
  });

  window.addEventListener("load", () => ScrollTrigger.refresh());
})();
