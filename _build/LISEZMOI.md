# Génération du site (_build)

`index.html`, les pages légales, `404.html`, `sitemap.xml`, `robots.txt` et `favicon.svg` sont **générés** : ne les modifiez pas à la main, modifiez les sources puis relancez la génération.

- Accueil : modifier `index.src.html` (à la racine), puis `python3 _build/build.py`.
  Le script injecte les symboles SVG, remplace `{{SITE}}`, ajoute Google Tag Manager en haut du `<head>`
  (liste `GTM_IDS` dans `build.py`), génère les pages légales, le sitemap, robots.txt et les numéros de version `?v=`.
- Pages légales, 404, sitemap, robots.txt : textes dans `_build/pages.py`.
- Traductions : `_build/tr/<langue>.txt` (lignes `N|traduction`, N = position dans `keys.json`, puis liste `EXTRA` de `mk_i18n.py`),
  puis `python3 _build/mk_i18n.py en de es zh ja` et enfin `python3 _build/build.py` (pour mettre à jour les `?v=`).
- Ce dossier n'est pas publié (voir `.vercelignore`).
