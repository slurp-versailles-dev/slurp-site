# Site Slurp Versailles

## Voir le site
Double-cliquez sur **index.html** : il s'ouvre dans votre navigateur (une connexion internet est nécessaire pour les photos provisoires et la carte Google Maps ; les polices sont incluses dans le site).

## Modifier le contenu (sans toucher au code)
| Quoi | Fichier |
|---|---|
| La carte, les plats et les prix | `assets/data/carte.js` |
| Horaires, créneaux de réservation, adresse, téléphones, e-mail, Instagram | `assets/js/config.js` |
| Photos | `assets/img/` (remplacez un fichier en gardant le même nom) |
| Événement à la une (en haut de l'accueil) | textes dans `index.src.html` (bloc « ÉVÉNEMENT À LA UNE »), date, prix et lien de réservation dans `_build/data.py` (`EVENEMENT`), traductions dans `_build/mk_i18n.py` (`EVENT`) |

Ouvrez ces fichiers avec TextEdit (ou VS Code), changez le texte entre guillemets, enregistrez, puis rechargez la page.

**Important (référencement)** : les horaires, la carte, les contacts et les données pour Google (Schema.org) sont aussi écrits directement dans les pages, pour que Google, Bing et les moteurs IA les lisent sans JavaScript. Après une modification de `carte.js` ou `config.js`, relancez `python3 _build/build.py` (voir `_build/LISEZMOI.md`) pour mettre à jour l'accueil, `/en`, `/brunch-versailles` et `/carte`.

## Pages du site
| Adresse | Contenu | Source |
|---|---|---|
| `/` | Accueil (français) | `index.src.html` |
| `/en` | Accueil en anglais, traduit à la génération | `_build/mk_en.mjs` + `assets/i18n/en.js` |
| `/brunch-versailles` | Page dédiée au brunch | `_build/seo_pages.py` |
| `/carte` | Toute la carte sur une page | `_build/seo_pages.py` + `carte.js` |
| FAQ (accueil et brunch) | Questions et réponses | `_build/faq.py` |

## Événement à la une
Un bloc en haut de l'accueil, au-dessus du titre, annonce l'événement du moment (photo, date, prix, bouton de réservation Zenchef). Il est aussi publié pour Google (données Event).
- Il disparaît tout seul le lendemain de la date de l'événement.
- Pour l'enlever tout de suite : dans `_build/data.py`, mettez `EVENEMENT = None`, puis relancez `python3 _build/build.py`.
- Pour un nouvel événement : remplacez la photo (`assets/img/slurp-degustation-champagne-*`, ou de nouveaux fichiers), les textes du bloc dans `index.src.html`, la fiche `EVENEMENT` dans `_build/data.py`, puis les phrases de la liste `EVENT` dans `_build/mk_i18n.py` et leurs traductions (lignes 403 à 407 de `_build/tr/<langue>.txt`). Relancez ensuite `python3 _build/mk_i18n.py en de es zh ja` et `python3 _build/build.py`.

## Brancher Zenchef
Dans `assets/js/config.js`, renseignez `zenchefRid: "12345"` (le nombre après `rid=` dans votre lien de réservation Zenchef).
Le formulaire se simplifie alors (choix brunch ou soir) et le bouton ouvre le module Zenchef avec les disponibilités en temps réel.
Tant que ce champ est vide, la demande de réservation est préparée par e-mail vers slurp.versailles@gmail.com.

## Langues (FR, EN, DE, ES, 中文, 日本語)
Le site est écrit en français ; les traductions sont dans `assets/i18n/` (un fichier par langue : `en.js`, `de.js`, `es.js`, `zh.js`, `ja.js`).
- Chaque ligne associe la phrase française (à gauche) à sa traduction (à droite). Ne modifiez que le texte de droite, en gardant les balises (`<em>`, `<br>`…) et les repères entre accolades (`{h}`, `{n}`, `{date}`…).
- Si vous changez une phrase en français dans le site ou dans la carte, recopiez la nouvelle phrase à gauche dans chaque fichier de langue. Une phrase sans traduction s'affiche simplement en français.
- Pour ajouter un plat : ajoutez-le dans `assets/data/carte.js`, puis ajoutez son nom et sa description (en français à gauche) dans chaque fichier de langue.
- La langue est choisie automatiquement selon le navigateur du visiteur, puis mémorisée quand il en choisit une avec le bouton « globe ». Lien direct vers une langue : `/en` pour l'anglais (vraie page, indexée par Google), `/?lang=de` (ou es, zh, ja) pour les autres langues.
- Les demandes de réservation envoyées par e-mail par un visiteur étranger arrivent en anglais, avec la langue du client indiquée en bas.
- Les noms des vins et des bières restent en version originale.
- Chinois et japonais : les idéogrammes utilisent les polices de l'appareil du visiteur (PingFang, Hiragino, Noto…).
- Les traductions ont été rédigées par Claude : faites-les relire par une personne de langue maternelle avant la mise en ligne, surtout la carte.

## Polices
- Texte : National Park (celle de la charte, gratuite).
- Titres : Fira Sans Light, la police gratuite la plus proche d'Auster (en version light).
- Accents (mots en terracotta) : Caprasimo, la police gratuite la plus proche de Decoy Ultra Black.
Les trois polices sont hébergées sur le site (`assets/fonts`, déclarées dans `assets/css/fonts.css`), sous licence libre SIL OFL : aucun appel à Google Fonts.
Si vous achetez les licences web d'Auster et de Decoy, il suffira d'ajouter leurs fichiers dans `assets/fonts`, de les déclarer dans `fonts.css` et de changer --f-title et --f-accent en haut de `assets/css/style.css`.

## Contenu provisoire à remplacer
- Les photos : des photos d'illustration libres de droits (Unsplash), chargées depuis internet

## Mise en ligne
Le site est statique : il suffit de déposer le dossier sur un hébergeur (Netlify, Vercel, OVH…) et d'y relier le nom de domaine.

## Mise en ligne sur Vercel
1. Créez un compte gratuit sur vercel.com (offre « Hobby »).
2. Mettez le site en ligne, au choix :
   - **Avec GitHub (recommandé)** : créez un dépôt sur github.com, envoyez-y le contenu du dossier `site-web` (bouton « Add file → Upload files »), puis sur vercel.com/new importez ce dépôt. Réglages : « Framework Preset » = Other, aucune commande de build.
   - **Avec le Terminal** : dans le dossier `site-web`, tapez `npx vercel --prod` et suivez les questions (connexion à votre compte, nom du projet).
3. Le site est en ligne en quelques secondes sur une adresse en `.vercel.app`.
4. Nom de domaine : dans le projet Vercel, Settings → Domains, ajoutez votre domaine (avec et sans « www ») et suivez les indications DNS chez votre registraire. Vercel redirige automatiquement l'un vers l'autre.
- Le HTTPS est automatique et forcé sur Vercel (certificat gratuit). `vercel.json` ajoute les en-têtes de sécurité et la mise en cache ; la compression est faite par Vercel.
- La page `404.html` est utilisée automatiquement pour toute adresse introuvable.
- `.vercelignore` empêche la mise en ligne des fichiers de travail (`index.src.html`, `LISEZMOI.md`, `.htaccess`).
- `.htaccess` ne sert que si vous revenez un jour vers un hébergeur Apache (Hostinger, OVH…) ; Vercel l'ignore.
- Nom de domaine du site : `https://www.slurp-versailles.com` (balises de partage, adresse canonique, sitemap, robots.txt). Dans Vercel, `www.slurp-versailles.com` est le domaine principal et `slurp-versailles.com` redirige vers lui. Pour changer de domaine plus tard, remplacez cette adresse dans `index.html`, `mentions-legales.html`, `confidentialite.html`, `cgu.html`, `404.html`, `sitemap.xml` et `robots.txt` (rechercher / remplacer).
- Après la mise en ligne, déclarez `sitemap.xml` dans Google Search Console.
- Pour mettre le site à jour : envoyez les fichiers modifiés sur GitHub (Vercel republie tout seul en une minute), ou relancez `npx vercel --prod`.

## Cookies et données personnelles
- Le bandeau cookies (`assets/js/consent.js`) ne concerne que la carte Google Maps : elle n'est chargée qu'avec l'accord du visiteur. Le choix est gardé 6 mois et peut être modifié avec « Gestion des cookies » en bas de page.
- Pages légales : `mentions-legales.html`, `confidentialite.html` (RGPD), `cgu.html`. Si vous ajoutez un outil (statistiques, pixel Facebook, newsletter…), il faudra mettre à jour la politique de confidentialité et le bandeau.
- Aucune clé secrète n'est présente dans le site. L'identifiant Zenchef et l'identifiant Formspree de `config.js` sont publics par nature. N'ajoutez jamais de mot de passe ou de clé secrète dans les fichiers du site.

## Images
- Les photos sont compressées en plusieurs tailles (`lieu-interieur-640/960/1400/2050.webp`, `moodboard-420/708.webp`) : le navigateur charge celle qui convient à l'écran.
- Image d'aperçu pour les réseaux sociaux : `assets/img/og-slurp.jpg` (1200 × 630).

## Modifier le site
Les pages HTML, le sitemap et robots.txt sont générés : voir `_build/LISEZMOI.md`. Modifiez `index.src.html` ou les scripts de `_build/`, puis lancez `python3 _build/build.py`.
