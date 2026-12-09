# Génération du site (_build)

`index.html`, `en/index.html`, les 5 pages thématiques (`brunch-versailles/`, `coffee-shop-versailles/`, `bar-a-vins-naturels-versailles/`, `carte/`, `infos-pratiques/`), les pages légales, `404.html`, `sitemap.xml`, `robots.txt` et `favicon.svg` sont **générés** : ne les modifiez pas à la main, modifiez les sources puis relancez la génération.

- Accueil : modifier `index.src.html` (à la racine), puis `python3 _build/build.py`.
  Le script injecte les symboles SVG, remplace `{{SITE}}`, ajoute Google Tag Manager en haut du `<head>`
  (liste `GTM_IDS` dans `build.py`), génère les pages légales, le sitemap, robots.txt et les numéros de version `?v=`.
- Pages légales, 404, sitemap, robots.txt : textes dans `_build/pages.py`.
  robots.txt est construit depuis la liste `BOTS` (un robot par ligne, avec un commentaire) ; pour bloquer un robot,
  remplacer « Allow: / » par « Disallow: / » sous son nom. Changer `MAJ_SITEMAP` à chaque mise à jour de contenu.
- Traductions : `_build/tr/<langue>.txt` (lignes `N|traduction`, N = position dans `keys.json`, puis liste `EXTRA` de `mk_i18n.py`),
  puis `python3 _build/mk_i18n.py en de es zh ja` et enfin `python3 _build/build.py` (pour mettre à jour les `?v=`).
- Données communes (horaires, contacts, carte lus dans `config.js` et `carte.js`, données Schema.org JSON-LD) : `_build/data.py`.
  La fiche `Restaurant` complète n'est publiée que sur l'accueil (`@id` …/#restaurant) ; les autres pages ont une `WebPage`
  et un fil d'Ariane qui y renvoient, pour éviter les doublons. Photos de la fiche : liste `PHOTOS`.
  Nécessite **Node** (pour lire les fichiers JS).
- FAQ (questions/réponses de l'accueil et de la page brunch) : `_build/faq.py`. Pas de balisage FAQPage
  (Google n'affiche plus les FAQ enrichies depuis mai 2026) : les réponses sont en HTML visible.
- Pages `/brunch-versailles`, `/coffee-shop-versailles`, `/bar-a-vins-naturels-versailles`, `/carte` et `/infos-pratiques` :
  `_build/seo_pages.py` (reprend l'en-tête, le menu et le pied de page de l'accueil). Ces pages sont en français uniquement.
  N'y écrire que des informations confirmées (horaires, prix, services viennent de `config.js` et `carte.js`).
- Page anglaise `/en` : `_build/mk_en.mjs`, lancé par `build.py`. Il ouvre l'accueil dans un navigateur sans écran,
  applique `assets/i18n/en.js` et enregistre `en/index.html`. Nécessite Node + Playwright
  (`npm i -g playwright && npx playwright install chromium`) ; sans eux, la page anglaise existante est conservée.
- Traductions des textes ajoutés pour le référencement : liste `_build/keys_seo.json` (à la suite de `EXTRA`).
- Ce dossier n'est pas publié (voir `.vercelignore`).
