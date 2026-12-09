# Slurp Versailles · Audit et optimisation SEO + GEO

Site : https://www.slurp-versailles.com · Slurp, coffee shop, brunch et bar à vins naturels, 31 rue Royale, 78000 Versailles.
Deuxième passe, décembre 2026. Branche Git `seo-geo-2`. Le diff complet de chaque modification est dans la demande de fusion GitHub.
Rien n'est mis en ligne sans validation de Noellie.

Ce rapport décrit ce qui a été fait. Il ne garantit aucun positionnement dans Google ni aucune citation dans les réponses des IA :
il met le site dans les meilleures conditions pour être compris, exploré et cité.

---

## 1. État initial

Mesures du 9 décembre 2026 sur la version en ligne (après la première passe SEO, fusionnée le même jour).

| Domaine | Constat |
|---|---|
| Pages indexables | 4 : `/`, `/en`, `/brunch-versailles`, `/carte`, plus 3 pages légales et une 404 en `noindex`. Sitemap de 7 URL. |
| Pages stratégiques | Pas de page Coffee shop, Bar à vins naturels ni Informations pratiques : ces sujets n'existaient que comme sections de l'accueil. |
| FAQ | FAQ de la page brunch à 5 questions. |
| Données structurées | Fiche `Restaurant` complète répétée sur 4 pages (`/`, `/en`, `/brunch-versailles`, `/carte`). Balisage `FAQPage` sur l'accueil, `/en` et la page brunch. Pas de `WebPage` ni d'`ImageObject`. |
| Performance mobile (Lighthouse) | Accueil : score 83, LCP 3,4 s, TBT 140 ms, CLS 0. Brunch 98, Carte 99. Aucun script en `defer` (0 sur 10 à l'accueil). 3 fichiers bloquaient l'affichage (`config.js`, `lenis.css`, `fonts.css`). L'animation d'ouverture durait environ 3 s. |
| Balises | Titles uniques, un seul H1 par page. Meta description de `/carte` trop longue (163 caractères). Pas d'`og:image:alt` ni de balises Twitter détaillées sur les sous-pages ; la page Carte partageait la photo des pancakes. |
| Images | Vraies photos en WebP avec JPG de secours, textes alternatifs à 100 %, `loading="lazy"` hors premier écran. 16 fichiers inutilisés (anciennes images, environ 1,6 Mo) encore publiés. |
| Indexabilité | robots.txt ouvert à tous (`User-agent: *` / `Allow: /`), canonical et hreflang corrects, aucun en-tête `noindex` en production, pare-feu Vercel par défaut. |
| Contenu lisible sans JavaScript | Adresse, téléphone, horaires et carte présents dans le HTML brut. |
| Cohérence locale | Le registre des entreprises (societe.com) indique 31 rue Royale. Une mention « 33 rue Royale » a été vue ailleurs : source non retrouvée, à contrôler à la main. |
| Visibilité locale | Slurp absent des pages « cafés et brunchs » de l'Office de tourisme de Versailles. |

## 2. Problèmes détectés

Par ordre de priorité.

1. **Haute** : aucune page dédiée aux requêtes « coffee shop Versailles », « café de spécialité Versailles », « bar à vin naturel Versailles », « horaires / adresse Slurp ».
2. **Haute** : la FAQ brunch ne répondait pas à « Peut-on déjeuner ? », « Vins naturels ? », « Que peut-on manger ? », « Comment contacter Slurp ? ».
3. **Moyenne** : fiche `Restaurant` dupliquée sur 4 pages, balisage `FAQPage` devenu inutile (Google n'affiche plus de FAQ enrichies depuis mai 2026).
4. **Moyenne** : LCP mobile de l'accueil à 3,4 s, au-dessus de l'objectif de 2,5 s.
5. **Moyenne** : maillage interne limité (l'accueil ne renvoyait qu'à Brunch et Carte).
6. **Basse** : meta description de `/carte` trop longue, image de partage commune aux sous-pages, balises Twitter incomplètes.
7. **Basse** : images inutilisées publiées.
8. **Hors site** : cohérence de l'adresse (31 / 33) et absence des guides de l'Office de tourisme.

## 3. Modifications réalisées

Le design, les couleurs, les polices et la réservation ne changent pas. Seules exceptions, justifiées techniquement :
l'animation d'ouverture est plus rapide (même animation, validé par Noellie) et le texte en gras passe en couleur sous-bois
sur le fond sable des nouvelles pages (contraste AA, le terracotta y descendait à 4,2:1).

| # | Modification | Fichiers sources |
|---|---|---|
| 1 | Page **Coffee shop** `/coffee-shop-versailles` : café de spécialité torréfié par Lomi, méthodes de la carte, boissons sans café, douceurs maison, carte du coffee shop avec prix, horaires, photos réelles | `_build/seo_pages.py` |
| 2 | Page **Bar à vins naturels** `/bar-a-vins-naturels-versailles` : vins de la carte avec domaines et régions (lus dans `carte.js`), tapas, horaires du soir, réservation | `_build/seo_pages.py` |
| 3 | Page **Infos pratiques** `/infos-pratiques` : horaires (généraux et par service), adresse, téléphone, e-mail, Instagram, réservation, privatisation, accès, photo de la façade | `_build/seo_pages.py` |
| 4 | **FAQ brunch** : exactement les 8 questions demandées, en HTML visible (`<details>`), réponses tirées de la carte et des horaires. Pas de balisage `FAQPage` | `_build/faq.py` |
| 5 | **Maillage interne** : liens « Découvrir le coffee shop », « Découvrir le bar à vins » et « Toutes les infos pratiques » sur l'accueil ; pied de page « Pages du site » complété ; bloc « Aussi chez Slurp » en bas de chaque page thématique. Menu principal inchangé | `index.src.html`, `_build/seo_pages.py` |
| 6 | **Données structurées** sans doublon (voir section 6) | `_build/data.py`, `_build/build.py`, `_build/mk_en.mjs` |
| 7 | **Vitesse** : tous les scripts en `defer`, `lenis.css` intégré à `style.css` (une requête bloquante de moins), animation d'ouverture d'environ 3 s ramenée à environ 1,5 s | `index.src.html`, `assets/css/style.css`, `assets/js/main.js` |
| 8 | **Balises** : meta description de `/carte` raccourcie (155 caractères), `og:image:width/height/alt` et balises `twitter:*` complètes sur chaque sous-page, une image de partage par page (`og-brunch.jpg`, `og-coffee-shop.jpg`, `og-vins-naturels.jpg`, `og-carte.jpg`, recadrages 1200×630 de vraies photos) | `_build/seo_pages.py`, `assets/img/` |
| 9 | **robots.txt** explicite : chaque robot nommé avec un commentaire sur son rôle. Les règles ne changent pas : tout reste autorisé | `_build/pages.py` |
| 10 | **Sitemap** : 10 URL (les 3 nouvelles pages ajoutées), date de mise à jour | `_build/pages.py` |
| 11 | **Images inutilisées** (16 fichiers, 1,6 Mo) déplacées dans `_archives/img/`, dossier exclu de la publication. Rien n'est supprimé | `.vercelignore` |
| 12 | **Version anglaise** `/en` : nouveaux liens de l'accueil traduits (aussi en allemand, espagnol, chinois, japonais). Les 3 nouvelles pages restent en français | `_build/keys_seo.json`, `_build/tr/*.txt` |
| 13 | Documentation mise à jour | `LISEZMOI.md`, `_build/LISEZMOI.md` |

Les deux conteneurs Google Tag Manager (`GTM-57KJL8MS`, `GTM-WJB7L4QG`) sont conservés à l'identique.
Aucune URL existante n'a changé, aucune redirection n'est nécessaire.

## 4. Pages optimisées

| Page | Title | H1 |
|---|---|---|
| `/` | Slurp Versailles · Brunch, café de spécialité & vins naturels | Café, brunch & vins naturels à Versailles |
| `/brunch-versailles` (prioritaire) | Brunch à Versailles · Slurp, rue Royale | Le brunch à Versailles, rue Royale |
| `/coffee-shop-versailles` (nouvelle) | Coffee shop à Versailles · Café de spécialité chez Slurp | Un coffee shop à Versailles, café de spécialité |
| `/bar-a-vins-naturels-versailles` (nouvelle) | Bar à vins naturels à Versailles · Slurp, rue Royale | Un bar à vins naturels à Versailles, rue Royale |
| `/infos-pratiques` (nouvelle) | Horaires, adresse et réservation · Slurp Versailles | Infos pratiques : horaires, adresse, réservation |
| `/carte` | La carte de Slurp · Brunch, cafés & vins naturels à Versailles | La carte de Slurp |
| `/en` | Slurp Versailles · Brunch, specialty coffee & natural wines | Coffee, brunch & natural wines in Versailles |

Chaque page a un title unique (39 à 63 caractères), une meta description unique (132 à 155 caractères), un seul H1,
une URL canonique, un fil d'Ariane visible et des textes alternatifs sur toutes les images.
Chaque nouvelle page a un contenu propre (carte, horaires et photos de son service) : pas de page vide ni dupliquée.

## 5. Mots-clés ciblés

Chaque expression apparaît dans le title, le H1 ou l'introduction de sa page, puis naturellement dans le texte, sans répétition artificielle.

| Requête | Page principale |
|---|---|
| brunch Versailles, meilleur brunch Versailles, où bruncher à Versailles, restaurant brunch Versailles | `/brunch-versailles` |
| brunch près du château de Versailles | `/brunch-versailles` (et `/infos-pratiques` pour l'accès) |
| coffee shop Versailles, café de spécialité Versailles | `/coffee-shop-versailles` |
| petit déjeuner Versailles | `/coffee-shop-versailles` (douceurs du matin dès l'ouverture) |
| bar à vin naturel Versailles | `/bar-a-vins-naturels-versailles` |
| restaurant fait maison Versailles | `/` (et `/carte`) |
| horaires, adresse, réservation Slurp | `/infos-pratiques` |

« Meilleur brunch » n'est pas écrit comme une affirmation : ce classement dépend des avis et des guides, pas du site.

## 6. Données structurées implémentées (Schema.org, JSON-LD)

Principe : une seule fiche `Restaurant`, sur l'accueil, que les autres pages référencent par son `@id`
(`https://www.slurp-versailles.com/#restaurant`). Aucune information non confirmée (pas de note, pas d'avis, pas de gamme de prix inventée).

| Page | Types |
|---|---|
| `/` | `Restaurant` (adresse, coordonnées GPS confirmées, téléphone, e-mail, horaires, cuisine, lien vers la carte, `sameAs` Instagram, logo et 5 photos en `ImageObject` avec légende et dimensions), `WebSite`, `WebPage` |
| `/en` | `WebPage` en anglais, qui renvoie à la fiche `Restaurant` |
| `/brunch-versailles`, `/coffee-shop-versailles`, `/bar-a-vins-naturels-versailles` | `WebPage` (`about` → Restaurant, `primaryImageOfPage`) + `BreadcrumbList` |
| `/carte` | `WebPage` + `Menu` (sections et plats avec prix, lus dans `carte.js`) + `BreadcrumbList` |
| `/infos-pratiques` | `ContactPage` + `BreadcrumbList` |

Supprimé : le balisage `FAQPage` (sans effet dans Google depuis mai 2026) et les copies de la fiche `Restaurant` sur les sous-pages.
Les réponses de la FAQ restent visibles en HTML, ce qui est ce que lisent les moteurs et les IA.

À valider après la mise en ligne avec le [test des résultats enrichis](https://search.google.com/test/rich-results)
et le [validateur Schema.org](https://validator.schema.org/).

## 7. Robots autorisés et bloqués

**Aucun robot n'est bloqué**, ni par robots.txt, ni par un en-tête HTTP, ni par le pare-feu Vercel.
La seule modification de robots.txt est de nommer chaque robot avec un commentaire, pour qu'un blocage futur soit simple et lisible.
Les fichiers de travail (`index.src.html`, `LISEZMOI.md`, `_build/`, `_archives/`) ne sont pas publiés du tout (`.vercelignore`).

| Robot | Éditeur | Rôle | Statut |
|---|---|---|---|
| Googlebot | Google | Indexation Google Search, y compris AI Overviews et AI Mode | Autorisé |
| Bingbot | Microsoft | Indexation Bing, utilisée aussi par Copilot | Autorisé |
| OAI-SearchBot | OpenAI | Recherche dans ChatGPT | Autorisé |
| ChatGPT-User | OpenAI | Page consultée à la demande d'un utilisateur (robots.txt ne s'applique généralement pas) | Autorisé |
| PerplexityBot | Perplexity | Recherche dans Perplexity, pas d'entraînement | Autorisé |
| Perplexity-User | Perplexity | Page consultée à la demande d'un utilisateur | Autorisé |
| Claude-SearchBot | Anthropic | Recherche dans Claude | Autorisé |
| Claude-User | Anthropic | Page consultée à la demande d'un utilisateur | Autorisé |
| GPTBot | OpenAI | Entraînement des modèles | Autorisé (choix de Noellie) |
| ClaudeBot | Anthropic | Entraînement des modèles | Autorisé (choix de Noellie) |
| Google-Extended | Google | Entraînement Gemini et ancrage dans Gemini hors Search ; aucun effet sur Google Search ni AI Overviews | Autorisé (choix de Noellie) |
| Tous les autres (`*`) | | | Autorisés |

Robots de **recherche et découverte** (Googlebot, Bingbot, OAI-SearchBot, PerplexityBot, Claude-SearchBot) : ils doivent rester autorisés, ce sont eux qui font apparaître Slurp.
Robots d'**entraînement** (GPTBot, ClaudeBot, Google-Extended) : c'est un choix ; les laisser autorisés aide les modèles à connaître Slurp, au prix de laisser textes et photos servir à l'entraînement.
Pour bloquer l'un d'eux plus tard : remplacer `Allow: /` par `Disallow: /` sous son nom dans `_build/pages.py`, puis relancer la génération.

**llms.txt** : étudié, non ajouté. Ce n'est pas un standard reconnu, Google a indiqué ne pas l'utiliser et aucun effet mesurable n'est démontré.
Le contenu utile (horaires, adresse, carte, FAQ) est déjà dans le HTML des pages, que tous ces robots lisent.

**Bing** : le site n'est pas bloqué. L'inscription à Bing Webmaster Tools reste à faire (section 9). IndexNow est facultatif et n'a pas été ajouté.

## 8. Performance

Mesures Lighthouse mobile (simulation 4G lente, processeur ralenti), version française. Les valeurs varient de quelques dixièmes de seconde d'un essai à l'autre.
La colonne « Avant » vient du site en ligne ; la colonne « Après » d'un serveur local (l'aperçu Vercel est protégé et inaccessible à Lighthouse).
Pour une comparaison à conditions égales, l'accueil mesuré avant les changements sur le même serveur local donnait 90 et LCP 2,6 s.
Les vrais chiffres à suivre sont ceux des visiteurs, dans Search Console (Core Web Vitals), quelques semaines après la mise en ligne.

| Page | Avant (en ligne, 9 déc.) | Après (serveur local, médiane de 3 essais pour l'accueil) |
|---|---|---|
| Accueil | 83 · LCP 3,4 s · CLS 0 | 94 · LCP 2,6 s · CLS 0,02 |
| Brunch | 98 | 98 · LCP 2,3 s · CLS 0 |
| Carte | 99 | 99 · LCP 1,7 s · CLS 0,02 |
| Coffee shop | (n'existait pas) | 99 · LCP 2,0 s · CLS 0 |
| Bar à vins naturels | (n'existait pas) | 97 · LCP 2,6 s · CLS 0,01 |
| Infos pratiques | (n'existait pas) | 99 · LCP 1,7 s · CLS 0,06 |

SEO Lighthouse : 100 sur toutes les pages. Accessibilité : 100 sur les pages thématiques, 97 sur l'accueil
(un mot décoratif de l'animation, masqué aux lecteurs d'écran, est mesuré en cours d'apparition ; inchangé depuis la première passe).

- **LCP** : scripts différés, une feuille de style bloquante en moins, animation d'ouverture deux fois plus courte. En laboratoire, le score de l'accueil gagne environ 4 points mais le LCP reste autour de 2,6 s : le délai restant vient surtout du temps d'exécution des scripts d'animation (GSAP, Lenis), qui font l'identité du site et sont conservés. L'animation plus courte se voit surtout pour les vrais visiteurs : la page est utilisable environ 1,5 s plus tôt.
- **INP** : pas de tâche longue ajoutée ; TBT de 0 ms sur les pages thématiques.
- **CLS** : sous 0,1 partout (0 à 0,06).
- **Polices** : déjà auto-hébergées en WOFF2, la principale préchargée ; inchangées.
- **Images** : WebP avec JPG de secours, tailles adaptées, `lazy` hors premier écran, image principale préchargée. AVIF non ajouté : gain faible ici, le délai ne venant pas du poids des photos.

## 9. Points restant à traiter

Informations à confirmer par Noellie. Tant qu'elles ne sont pas confirmées, rien n'est écrit sur le site :

- temps de marche depuis le château et les gares (Rive Droite, Rive Gauche, Chantiers), stationnement le plus proche ;
- terrasse, accès en fauteuil roulant, chaises hautes, chiens acceptés ;
- moyens de paiement (cartes, titres-restaurant) ;
- l'endroit où apparaît « 33 rue Royale », pour demander la correction.

Points techniques possibles plus tard :

- traduire les 3 nouvelles pages (aujourd'hui en français uniquement) si la clientèle étrangère le justifie ;
- IndexNow pour prévenir Bing à chaque mise à jour (facultatif) ;
- revoir l'animation d'ouverture si les données réelles de Search Console (Core Web Vitals) restent au-dessus de 2,5 s.

## 10. Actions manuelles (hors site)

**Fiche Google Business Profile** : vérifier que tout correspond exactement au site.

- [ ] Nom : « Slurp » (sans mots-clés ajoutés au nom)
- [ ] Adresse : **31 rue Royale, 78000 Versailles** (pas 33)
- [ ] Téléphone : 01 80 90 28 66
- [ ] Site web : https://www.slurp-versailles.com/
- [ ] Horaires identiques au site, y compris les horaires spéciaux (jours fériés, fermetures)
- [ ] Catégorie principale (par exemple « Restaurant de brunch » ou « Café ») et catégories secondaires : coffee shop, bar à vin
- [ ] Lien de réservation et lien vers la carte (`/carte`)
- [ ] Attributs : options végétariennes, réservation, privatisation (seulement ce qui est vrai)
- [ ] Photos récentes : façade, salle, brunch, café, vins
- [ ] Description reprenant les trois moments (café, brunch, vins naturels) sans liste de mots-clés
- [ ] Répondre aux avis, positifs comme négatifs

**Autres actions** :

- [ ] Google Search Console : soumettre `sitemap.xml`, demander l'indexation des 3 nouvelles pages, suivre les Core Web Vitals
- [ ] Bing Webmaster Tools : inscription (import possible depuis Search Console) et soumission du sitemap
- [ ] Apple Business Connect : fiche Plans avec la même adresse, les mêmes horaires et le même téléphone
- [ ] Office de tourisme de Versailles : demander l'ajout de Slurp à ses pages « cafés et brunchs »
- [ ] Annuaires (TripAdvisor, TheFork, Pages Jaunes, Facebook, Instagram) : corriger toute mention de « 33 rue Royale »
- [ ] Faire une réservation test en ligne après la mise en ligne
- [ ] Après la mise en ligne, tester les pages avec le test des résultats enrichis de Google

## 11. Recommandations pour les 3 prochains mois

**Mois 1 (janvier)**

- Mettre en ligne cette version après validation de l'aperçu.
- Faire les actions manuelles ci-dessus (Search Console, Bing, fiche Google, Apple, annuaires).
- Contacter l'Office de tourisme.
- Répondre aux questions de la section 9 pour compléter la page Infos pratiques.

**Mois 2 (février)**

- Lire Search Console : requêtes qui affichent Slurp, pages qui reçoivent des clics, Core Web Vitals réels.
- Ajuster les titles et introductions des pages qui sont vues mais peu cliquées.
- Mettre à jour la carte (`carte.js`) à chaque changement de saison : les pages et les données structurées suivent automatiquement.
- Encourager les avis Google de vrais clients (carte en caisse, lien dans les e-mails de réservation), sans avis rédigé ni incitation payée.

**Mois 3 (mars)**

- Tester quelques questions dans ChatGPT, Perplexity, Copilot et Google (« où bruncher à Versailles », « café de spécialité Versailles ») et noter si Slurp est cité et avec quelles informations ; corriger toute information fausse à la source (fiche Google, annuaires).
- Chercher des mentions locales : blogs et médias de Versailles, partenaires (Lomi, domaines de vins), événements.
- Décider de la traduction des nouvelles pages selon la part de visiteurs étrangers.
- Refaire un audit Lighthouse et une vérification du balisage après les changements de carte.
