/* Génère en/index.html : la page d'accueil traduite en anglais, écrite dans le HTML
   (lisible par Google, Bing et les moteurs IA, qui n'exécutent pas toujours JavaScript).

   Lancé par build.py, après la génération de index.html. Ouvre index.html dans un
   navigateur sans écran (Playwright), applique les traductions de assets/i18n/en.js
   (comme le ferait le site pour un visiteur anglais), puis enregistre le résultat.
   Les animations (main.js), Zenchef, Google Tag Manager et le bandeau cookies ne sont
   pas exécutés pendant la génération : ils se lancent normalement chez le visiteur.

   Nécessite Node et Playwright (npm i -g playwright && npx playwright install chromium).
   Sans eux, build.py garde la page anglaise existante et affiche un avertissement. */
import { createRequire } from 'module';
import fs from 'fs';
import path from 'path';
import { fileURLToPath } from 'url';

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const SITE = process.argv[2];
const HOURS_EN = process.argv[3];

let pw;
for (const p of [process.env.PLAYWRIGHT, 'playwright', '/opt/node22/lib/node_modules/playwright'].filter(Boolean)) {
  try { pw = createRequire(import.meta.url)(p); break; } catch (e) {}
}
if (!pw) { console.error('playwright introuvable'); process.exit(2); }
const chrome = [process.env.CHROME, '/usr/bin/google-chrome'].find((p) => p && fs.existsSync(p));
const browser = await pw.chromium.launch(chrome ? { executablePath: chrome, args: ['--no-sandbox'] } : {});
const page = await browser.newPage({ userAgent: 'Mozilla/5.0 SlurpBuild' });

const TYPES = { '.html': 'text/html', '.js': 'text/javascript', '.css': 'text/css', '.json': 'application/json' };
await page.route('**/*', (route) => {
  const u = new URL(route.request().url());
  if (u.host !== 'slurp.local') return route.abort();
  // Rien qui modifie la page : pas d'animations, de bandeau cookies, de réservation
  if (/\/(main|consent|zenchef[^/]*)\.js$/.test(u.pathname)) return route.abort();
  let f = u.pathname === '/en' ? '/index.html' : u.pathname;
  f = path.join(ROOT, decodeURIComponent(f));
  if (!f.startsWith(ROOT) || !fs.existsSync(f) || fs.statSync(f).isDirectory()) return route.abort();
  route.fulfill({ body: fs.readFileSync(f), contentType: TYPES[path.extname(f)] || 'application/octet-stream' });
});

const html = fs.readFileSync(path.join(ROOT, 'index.html'), 'utf8');
await page.route('http://slurp.local/en', (route) =>
  route.fulfill({ body: html.replace('<html lang="fr"', '<html lang="en" data-lang-page="en"'), contentType: 'text/html' }));
await page.goto('http://slurp.local/en', { waitUntil: 'load' });

const out = await page.evaluate(({ SITE }) => {
  const I = window.SLURP_I18N, d = I.en;
  const norm = (s) => s.replace(/[ \t\r\n]+/g, ' ').trim().replace(/ /g, '&nbsp;');
  const tr = (s) => (Object.prototype.hasOwnProperty.call(d, norm(s)) ? d[norm(s)].replace(/&nbsp;/g, ' ') : s);
  I.apply();
  const de = document.documentElement;
  // Classes ajoutées pendant la génération (« js » est remise par le script en tête de page)
  de.classList.remove('i18n-pending', 'js');
  if (!de.className) de.removeAttribute('class');
  de.setAttribute('lang', 'en');
  de.setAttribute('data-lang', 'en');
  // Scripts de traduction ajoutés par i18n.js : il les rajoutera lui-même chez le visiteur
  document.querySelectorAll('script[src*="assets/i18n/"]').forEach((s) => s.remove());
  // Adresses propres à la page anglaise
  const set = (sel, attr, v) => document.querySelectorAll(sel).forEach((el) => el.setAttribute(attr, v));
  set('link[rel="canonical"]', 'href', SITE + '/en');
  set('meta[property="og:url"]', 'content', SITE + '/en');
  set('meta[property="og:locale"]', 'content', 'en_GB');
  set('meta[property="og:locale:alternate"]', 'content', 'fr_FR');
  // FAQ des données structurées, dans la langue de la page
  document.querySelectorAll('script[type="application/ld+json"]').forEach((s) => {
    const j = JSON.parse(s.textContent);
    // La fiche Restaurant et le site sont décrits sur l'accueil français : ici, seulement la page anglaise
    if (j['@graph']) j['@graph'] = j['@graph'].filter((n) => !['Restaurant', 'WebSite'].includes(n['@type']));
    (j['@graph'] || [j]).forEach((n) => {
      if (n['@type'] === 'WebPage') {
        n['@id'] = SITE + '/en#webpage'; n.url = SITE + '/en'; n.inLanguage = 'en';
        n.name = document.title;
        n.description = document.querySelector('meta[name="description"]').content;
        if (n.primaryImageOfPage) n.primaryImageOfPage.caption = tr(n.primaryImageOfPage.caption);
      }
      if (n['@type'] === 'FAQPage') n.mainEntity.forEach((q) => {
        q.name = tr(q.name);
        q.acceptedAnswer.text = tr(q.acceptedAnswer.text);
      });
    });
    s.textContent = '\n' + JSON.stringify(j, null, 1).replace(/<\//g, '<\\/') + '\n';
  });
  // Lien « English » du pied de page → « Français »
  document.querySelectorAll('a[href="/en"][hreflang="en"]').forEach((a) => {
    a.href = '/'; a.hreflang = 'fr'; a.lang = 'fr'; a.textContent = 'Français';
  });
  return '<!DOCTYPE html>\n' + de.outerHTML + '\n';
}, { SITE });

await browser.close();

// Chemins relatifs → absolus (la page est servie à /en)
let t = out.replace(/(\s(?:src|href|srcset|imagesrcset|content)=")(?!\/|#|[a-z]+:|data:)([^"]*\.(?:js|css|webp|jpg|png|svg|ico|woff2|webmanifest|html)[^"]*)"/g,
  (m, a, v) => a + v.split(/,\s*/).map((p) => '/' + p.replace(/^\.\//, '')).join(', ') + '"');
// Horaires en anglais (dans le HTML, comme en français)
t = t.replace(/(<ul class="hours[^"]*" data-hours>)[\s\S]*?(<\/ul>)/g, (m, a, b) => a + HOURS_EN + b);
fs.mkdirSync(path.join(ROOT, 'en'), { recursive: true });
fs.writeFileSync(path.join(ROOT, 'en', 'index.html'), t);
console.log('en ok', t.length);
