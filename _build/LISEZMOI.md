# Génération du site (_build)

`index.html`, `en/index.html`, `brunch-versailles/index.html`, `carte/index.html`, les pages légales, `404.html`, `sitemap.xml`, `robots.txt` et `favicon.svg` sont **générés** : ne les modifiez pas à la main, modifiez les sources puis relancez la génération.

- Accueil : modifier `index.src.html` (à la racine), puis `python3 _build/build.py`.
  Le script injecte les symboles SVG, remplace `{{SITE}}`, ajoute Google Tag Manager en haut du `<head>`
  (liste `GTM_IDS` dans `build.py`), génère les pages légales, le sitemap, robots.txt et les numéros de version `?v=`.
- Pages légales, 404, sitemap, robots.txt : textes dans `_build/pages.py`.
- Événement à la une (bloc au-dessus du titre de l'accueil) : textes dans `index.src.html`, date/prix/lien et données Event dans `EVENEMENT` (`_build/data.py`), phrases à traduire dans la liste `EVENT` de `mk_i18n.py` (lignes 403 à 407 de `tr/*.txt`). `EVENEMENT = None` retire le bloc.
- Traductions : `_build/tr/<langue>.txt` (lignes `N|traduction`, N = position dans `keys.json`, puis liste `EXTRA` de `mk_i18n.py`),
  puis `python3 _build/mk_i18n.py en de es zh ja` et enfin `python3 _build/build.py` (pour mettre à jour les `?v=`).
- Données communes (horaires, contacts, carte lus dans `config.js` et `carte.js`, données Schema.org JSON-LD) : `_build/data.py`.
  Nécessite **Node** (pour lire les fichiers JS).
- FAQ (questions/réponses de l'accueil et de la page brunch, aussi publiées en données FAQPage) : `_build/faq.py`.
- Pages `/brunch-versailles` et `/carte` : `_build/seo_pages.py` (reprend l'en-tête, le menu et le pied de page de l'accueil).
- Page anglaise `/en` : `_build/mk_en.mjs`, lancé par `build.py`. Il ouvre l'accueil dans un navigateur sans écran,
  applique `assets/i18n/en.js` et enregistre `en/index.html`. Nécessite Node + Playwright
  (`npm i -g playwright && npx playwright install chromium`) ; sans eux, la page anglaise existante est conservée.
- Traductions des textes ajoutés pour le référencement : liste `_build/keys_seo.json` (à la suite de `EXTRA`).
- Ce dossier n'est pas publié (voir `.vercelignore`).
