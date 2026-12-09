"""Génère les pages /brunch-versailles, /coffee-shop-versailles, /bar-a-vins-naturels-versailles,
/infos-pratiques et /carte à partir de l'accueil (en-tête, menu, pied de page),
de config.js, de carte.js et de faq.py. Lancé par build.py ; ne pas modifier les pages générées à la main.

Textes : ils sont écrits ici, en français. Pour les traduire, voir _build/LISEZMOI.md."""
from html import escape
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import data  # noqa: E402
import faq  # noqa: E402

S = data.ROOT
SITE = data.SITE
index = open(S + 'index.html', encoding='utf-8').read()


def block(start, end):
    i = index.index(start)
    j = index.index(end, i) + len(end)
    return index[i:j]


def absolute(html):
    """Liens de l'accueil (#lieu…) rendus valables depuis une autre page (/#lieu…)."""
    html = html.replace('href="#top"', 'href="/"').replace('href="#carte"', 'href="/carte"')
    html = re.sub(r'href="#(\w+)"', r'href="/#\1"', html)
    return re.sub(r'(href|src)="(?!https?:|/|#|mailto:|tel:)([^"]+)"', r'\1="/\2"', html)


SPRITE = block('<svg xmlns="http://www.w3.org/2000/svg" width="0"', '</svg>')
HEADER = absolute(block('<header class="header"', '</header>'))
MENU = absolute(block('<div class="menu" id="menu"', '\n</div>'))
FOOTER = absolute(block('<footer class="footer">', '</footer>'))
ARROW = '<svg viewBox="0 0 24 24"><path d="M5 12h14M13 6l6 6-6 6"/></svg>'


def mark_current(html, href):
    return html.replace(f'class="nav__link" href="{href}"', f'class="nav__link is-active" aria-current="page" href="{href}"')


def picture(name, sizes_w, alt, w, h, sizes, eager=False, fallback=None):
    srcset = ', '.join(f'/assets/img/{name}-{x}.webp {x}w' for x in sizes_w)
    fb = fallback or f'/assets/img/{name}-{sizes_w[-1] if fallback is None else ""}.jpg'
    load = 'fetchpriority="high" decoding="async"' if eager else 'loading="lazy" decoding="async"'
    return (f'<picture><source type="image/webp" srcset="{srcset}" sizes="{sizes}">'
            f'<img src="{fb}" alt="{alt}" width="{w}" height="{h}" {load}></picture>')


def head(path, title, desc, image, jsonld, preload=''):
    """image = (chemin, texte alternatif) d'une image de partage 1200×630."""
    url = f'{SITE}{path}'
    img, alt = image
    return f"""<!DOCTYPE html>
<html lang="fr">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{title}</title>
  <meta name="description" content="{desc}">
  <meta name="theme-color" content="#f1e7d8">
  <meta http-equiv="Content-Security-Policy" content="upgrade-insecure-requests">
  <link rel="canonical" href="{url}">
  <meta property="og:type" content="website">
  <meta property="og:site_name" content="Slurp Versailles">
  <meta property="og:url" content="{url}">
  <meta property="og:locale" content="fr_FR">
  <meta property="og:title" content="{title}">
  <meta property="og:description" content="{desc}">
  <meta property="og:image" content="{SITE}{img}">
  <meta property="og:image:width" content="1200">
  <meta property="og:image:height" content="630">
  <meta property="og:image:alt" content="{alt}">
  <meta name="twitter:card" content="summary_large_image">
  <meta name="twitter:title" content="{title}">
  <meta name="twitter:description" content="{desc}">
  <meta name="twitter:image" content="{SITE}{img}">
  <meta name="twitter:image:alt" content="{alt}">
  <link rel="icon" href="/favicon.ico" sizes="32x32">
  <link rel="icon" href="/assets/img/favicon.svg" type="image/svg+xml">
  <link rel="apple-touch-icon" href="/assets/img/apple-touch-icon.png">
  <link rel="manifest" href="/site.webmanifest">
  <script src="/assets/js/i18n.js"></script>
  <link rel="preload" as="font" type="font/woff2" href="/assets/fonts/fira-sans-latin-3edac7.woff2" crossorigin>
  <link rel="stylesheet" href="/assets/css/fonts.css">{preload}
  <link rel="stylesheet" href="/assets/css/style.css">
  {jsonld}
</head>
"""


def page(path, file, title, desc, image, jsonld, main, nav_href, preload=''):
    html = (head(path, title, desc, image, jsonld, preload) + f"""<body class="page-sub">
{SPRITE}
<a class="skip-link" href="#contenu">Aller au contenu</a>
{mark_current(HEADER, nav_href)}
{MENU}
<main id="contenu">
{main}
</main>
{FOOTER}
<script src="/assets/js/config.js" defer></script>
<script src="/assets/js/gouttes.js" defer></script>
<script src="/assets/js/page.js" defer></script>
<script src="/assets/js/consent.js" defer></script>
</body>
</html>
""")
    os.makedirs(os.path.dirname(S + file), exist_ok=True)
    open(S + file, 'w', encoding='utf-8').write(html)


def crumbs(name):
    return (f'<nav class="crumbs" aria-label="Fil d\'Ariane"><a href="/">Accueil</a>'
            f'<span aria-hidden="true">›</span><span aria-current="page">{name}</span></nav>')


def hours_card():
    return f"""<div class="info-card">
            <h3 class="info-card__title">Horaires</h3>
            <ul class="hours" data-hours>{data.hours_li()}</ul>
          </div>"""


def address_card():
    return f"""<div class="info-card">
            <h3 class="info-card__title">Adresse</h3>
            <p class="info-card__big" translate="no">31 rue Royale</p>
            <p translate="no">78000 Versailles</p>
            <p class="info-card__muted">Quartier Saint-Louis, à quelques minutes à pied du Château.</p>
            <a class="link-arrow" href="{data.MAPS}" target="_blank" rel="noopener">Itinéraire {ARROW}</a>
          </div>"""


def contact_card():
    return f"""<div class="info-card">
            <h3 class="info-card__title">Contact</h3>
            <ul class="contact-list">
              <li><a class="link-underline" href="{data.TEL_HREF}">{data.TEL}</a></li>
              <li><a class="link-underline" href="mailto:{data.EMAIL}">{data.EMAIL}</a></li>
              <li><a class="link-underline" href="{data.INSTA}" target="_blank" rel="noopener">@{data.C['instagram']}</a></li>
            </ul>
          </div>"""


RELATED = [('/brunch-versailles', 'Le brunch'), ('/coffee-shop-versailles', 'Le coffee shop'),
           ('/bar-a-vins-naturels-versailles', 'Le bar à vins naturels'), ('/carte', 'La carte'),
           ('/infos-pratiques', 'Infos pratiques')]


def related(current):
    """Liens vers les autres pages du site (maillage interne)."""
    links = ''.join(f'<a class="chip-link" href="{u}">{t}</a>' for u, t in RELATED if u != current)
    return f"""  <nav class="section sub-section sub-related" aria-labelledby="related-title">
    <div class="container">
      <p class="eyebrow" id="related-title">Aussi chez Slurp</p>
      <div class="carte-page__toc">{links}</div>
    </div>
  </nav>"""


def ld(path, name, title, desc, img=None, kind='WebPage', extra=()):
    """Données structurées d'une page : WebPage + fil d'Ariane (+ Menu…). La fiche Restaurant
    complète n'est déclarée que sur l'accueil ; ici, on y renvoie par son identifiant."""
    return data.jsonld(data.webpage(path, title, desc, img, kind), *extra,
                       data.breadcrumb([('Accueil', f'{SITE}/'), (name, f'{SITE}{path}')]))


def infos_section(eyebrow, title, key):
    return f"""  <section class="section infos sub-section" id="infos" aria-labelledby="infos-title">
    <div class="container">
      <p class="eyebrow">{eyebrow}</p>
      <h2 class="title-lg" id="infos-title">{title}</h2>
      <p class="sub-key">{key}</p>
      <div class="infos__grid sub-infos">
          {hours_card()}
          {address_card()}
          {contact_card()}
      </div>
    </div>
  </section>"""


def hero_img(name, alt):
    return picture(name, [640, 960, 1280], alt, 960, 1280, '(max-width: 900px) 92vw, 44vw', eager=True,
                   fallback=f'/assets/img/{name}-960.jpg')


def preload(name):
    return ('\n  <link rel="preload" as="image" type="image/webp" fetchpriority="high" imagesrcset="'
            + ', '.join(f'/assets/img/{name}-{w}.webp {w}w' for w in (640, 960, 1280))
            + '" imagesizes="(max-width: 900px) 92vw, 44vw">')


# ================================================================ /brunch-versailles
B_TITLE = 'Brunch à Versailles · Slurp, rue Royale'
B_DESC = ('Brunch maison à Versailles, du mardi au dimanche de 10h à 14h : pancakes, gaufres, toasts et café de spécialité, '
          'rue Royale. Réservez votre table.')
G = '(max-width: 900px) 46vw, 300px'
brunch_main = f"""  <section class="subhero" aria-labelledby="page-title">
    <div class="subhero__text">
      {crumbs('Brunch à Versailles')}
      <p class="pill"><span class="pill__dot"></span>Versailles · Quartier Saint-Louis</p>
      <h1 class="subhero__title" id="page-title">Le brunch à Versailles, <em>rue Royale</em></h1>
      <p class="subhero__lead">Chez Slurp, au 31 rue Royale, le brunch est fait maison et servi du mardi au dimanche, de 10h à 14h. Salé ou sucré, avec des produits de saison et des cafés de spécialité, à quelques minutes à pied du Château.</p>
      <div class="subhero__ctas">
        <a class="btn btn--primary" href="/#reserver" data-book="brunch"><span class="btn__label">Réserver un brunch</span><span class="btn__icon" aria-hidden="true">{ARROW}</span></a>
        <a class="btn btn--ghost" href="/carte"><span class="btn__label">Voir la carte</span></a>
      </div>
    </div>
    <figure class="subhero__media">
      {picture('slurp-pancakes-cocoricain', [640, 960, 1280], "Les pancakes Cocoricain au bacon et à l'œuf au plat, servis au brunch chez Slurp à Versailles", 960, 1280, '(max-width: 900px) 92vw, 44vw', eager=True, fallback='/assets/img/slurp-pancakes-cocoricain-960.jpg')}
    </figure>
  </section>

  <section class="section sub-section" id="concept" aria-labelledby="concept-title">
    <div class="container sub-split">
      <div>
        <p class="eyebrow">Le concept</p>
        <h2 class="title-lg" id="concept-title">Un brunch fait maison au cœur de <em>Versailles</em></h2>
      </div>
      <div class="sub-prose">
        <p>Slurp est un coffee shop et bar à vins naturels imaginé comme une véritable oasis urbaine au cœur de Versailles. Pensé autour du partage et de la convivialité, c'est un endroit où l'on vient prendre son café le matin, bruncher le midi, boire un verre le soir et surtout&nbsp;: <strong>prendre le temps</strong>.</p>
        <p>Le brunch se prend dans la salle, au comptoir ou dans le salon, entre céramiques terracotta, bois et banquettes vertes.</p>
      </div>
    </div>
  </section>

  <section class="section sub-section sub-section--sand" id="cuisine" aria-labelledby="cuisine-title">
    <div class="container sub-split">
      <div>
        <p class="eyebrow">Fait maison</p>
        <h2 class="title-lg" id="cuisine-title">Une cuisine de saison, <em>majoritairement végétale</em></h2>
      </div>
      <div class="sub-prose">
        <p>La carte suit le marché et change au rythme des récoltes. Les assiettes sont généreuses, colorées et réconfortantes, avec des maraîchers, fromagers et torréfacteurs choisis avec soin.</p>
        <p>Presque tout est préparé sur place&nbsp;: sauce chocolat, praliné noisette, granola, compotée de fruits rouges, sauce barbecue.</p>
        <ul class="values">
          <li class="value"><span class="value__num">01</span><h3>Produits de saison</h3><p>Une carte qui suit le marché et change au rythme des récoltes.</p></li>
          <li class="value"><span class="value__num">02</span><h3>Producteurs locaux</h3><p>Maraîchers, fromagers et torréfacteurs choisis avec soin.</p></li>
          <li class="value"><span class="value__num">03</span><h3>Majoritairement végétal</h3><p>Une cuisine généreuse, colorée et réconfortante.</p></li>
        </ul>
      </div>
    </div>
  </section>

  <section class="section carte sub-section" id="specialites" aria-labelledby="specialites-title">
    <div class="container">
      <div class="carte__head">
        <div>
          <p class="eyebrow">Les spécialités</p>
          <h2 class="title-lg" id="specialites-title">Pancakes, gaufres, toasts <em>et plats salés</em></h2>
        </div>
        <p class="carte__intro">Côté salé, le toast Burratissima, la gaufre des Mer'veilles, les pancakes Cocoricain ou le dahl en velouté. Côté sucré, les pancakes Choco Latinho, la gaufre Spécu'love, la Pomme perdue ou le pudding Chia'o Bella.</p>
      </div>
      {data.carte_static(['brunch'], tabs=False)[1]}
      <div class="carte__foot">
        <p>Carte de saison, susceptible d'évoluer. Prix nets, en euros. Allergènes disponibles sur demande.</p>
        <a class="link-arrow" href="/carte">Toute la carte sur une page {ARROW}</a>
      </div>
    </div>
  </section>

  <section class="section sub-section sub-section--dark" id="cafe" aria-labelledby="cafe-title">
    <div class="container sub-split sub-split--media">
      <figure class="sub-media">
        {picture('slurp-latte-douceur', [640, 960, 1280], 'Un latte au lait mousseux et une douceur maison sur une table de Slurp', 960, 1280, '(max-width: 900px) 92vw, 40vw', fallback='/assets/img/slurp-latte-douceur-960.jpg')}
      </figure>
      <div>
        <p class="eyebrow eyebrow--light">Café de spécialité</p>
        <h2 class="title-lg" id="cafe-title">Un café de spécialité <em>torréfié par Lomi</em></h2>
        <div class="sub-prose">
          <p>Au comptoir, des cafés de spécialité torréfiés par Lomi&nbsp;: espresso, filtre, cappuccino, flat white, latte, et aussi matcha latte. Lait de vache ou d'avoine inclus, et tous les lattes existent en glacé.</p>
          <p>Le coffee shop sert jusqu'à 17h du mardi au samedi, 15h le dimanche.</p>
        </div>
        <a class="link-arrow" href="/coffee-shop-versailles">Découvrir le coffee shop {ARROW}</a>
      </div>
    </div>
  </section>

  <section class="section sub-section" id="photos" aria-labelledby="photos-title">
    <div class="container">
      <p class="eyebrow">En images</p>
      <h2 class="title-lg" id="photos-title">Le brunch <em>chez Slurp</em></h2>
      <div class="sub-gallery">
        <figure>{picture('slurp-pomme-perdue', [400, 700], 'La Pomme perdue, brioche perdue aux pommes caramélisées, avec un café', 700, 933, G, fallback='/assets/img/slurp-pomme-perdue-700.jpg')}</figure>
        <figure>{picture('slurp-cappuccino-cookie-marbre', [400, 700], 'Un cappuccino, un cookie et une part de marbré maison', 700, 933, G, fallback='/assets/img/slurp-cappuccino-cookie-marbre-700.jpg')}</figure>
        <figure>{picture('slurp-matcha-latte', [400, 700], 'Un matcha latte avec un dessin de lait', 700, 933, G, fallback='/assets/img/slurp-matcha-latte-700.jpg')}</figure>
        <figure>{picture('slurp-salle-tables-rondes', [400, 700], 'La salle de Slurp, ses tables rondes et ses banquettes vertes', 700, 933, G, fallback='/assets/img/slurp-salle-tables-rondes-700.jpg')}</figure>
      </div>
    </div>
  </section>

  <section class="section infos sub-section" id="infos" aria-labelledby="infos-title">
    <div class="container">
      <p class="eyebrow">Infos pratiques</p>
      <h2 class="title-lg" id="infos-title">Horaires et <em>accès</em></h2>
      <p class="sub-key">Brunch&nbsp;: du mardi au dimanche, de 10h à 14h.</p>
      <div class="infos__grid sub-infos">
          {hours_card()}
          {address_card()}
          {contact_card()}
      </div>
    </div>
  </section>

  <section class="section sub-section" id="faq" aria-labelledby="faq-title">
    <div class="container faq__grid">
      <div class="faq__intro">
        <p class="eyebrow">Questions fréquentes</p>
        <h2 class="title-lg" id="faq-title">Le brunch, <em>en pratique</em></h2>
        <p class="faq__lead">Les réponses aux questions que l'on nous pose le plus sur Slurp et le brunch à Versailles.</p>
      </div>
      <div class="faq__list">
{faq.html(faq.BRUNCH)}
      </div>
    </div>
  </section>

{related('/brunch-versailles')}

  <section class="sub-cta" aria-labelledby="cta-title">
    <div class="sub-cta__drops drops" data-drops="bg" aria-hidden="true"></div>
    <div class="container sub-cta__inner">
      <h2 class="title-xl" id="cta-title">Venez bruncher <em>chez Slurp</em></h2>
      <p>Salé ou sucré, on vous garde une table du mardi au dimanche. Réservez en ligne ou appelez-nous au <a class="link-underline" href="{data.TEL_HREF}">{data.TEL}</a>.</p>
      <div class="subhero__ctas">
        <a class="btn btn--light" href="/#reserver" data-book="brunch"><span class="btn__label">Réserver un brunch</span><span class="btn__icon" aria-hidden="true">{ARROW}</span></a>
        <a class="link-underline" href="/#evenements">Un groupe ou un événement&nbsp;? Demander une privatisation</a>
      </div>
    </div>
  </section>"""

page('/brunch-versailles', 'brunch-versailles/index.html', B_TITLE, B_DESC,
     ('/assets/img/og-brunch.jpg', "Les pancakes Cocoricain servis au brunch chez Slurp, rue Royale à Versailles"),
     ld('/brunch-versailles', 'Brunch à Versailles', B_TITLE, B_DESC,
        ('assets/img/slurp-pancakes-cocoricain-960.jpg', 'Les pancakes Cocoricain servis au brunch chez Slurp', 960, 1280)),
     brunch_main, '/brunch-versailles', preload=preload('slurp-pancakes-cocoricain'))

# ================================================================ /carte
C_TITLE = 'La carte de Slurp · Brunch, cafés & vins naturels à Versailles'
C_DESC = ('La carte de Slurp à Versailles : brunch maison, cafés de spécialité Lomi, tapas et vins naturels, '
          'avec prix et options végétariennes, vegan et sans gluten.')
cats = ''.join(
    f"""
      <section class="carte-page__cat" aria-labelledby="cat-{c['id']}">
        <h2 class="title-lg" id="cat-{c['id']}">{c['titre']}</h2>
        {data.carte_static([c['id']], tabs=False)[1]}
      </section>""" for c in data.CARTE)
toc = ''.join(f'<a class="chip-link" href="#panel-{c["id"]}">{c["titre"]}</a>' for c in data.CARTE)
carte_main = f"""  <section class="subhero subhero--text" aria-labelledby="page-title">
    <div class="subhero__text">
      {crumbs('La carte')}
      <h1 class="subhero__title" id="page-title">La carte <em>de Slurp</em></h1>
      <p class="subhero__lead">Brunch maison du mardi au dimanche de 10h à 14h, cafés de spécialité torréfiés par Lomi, tapas et vins naturels du mardi au samedi de 18h30 à 22h. Des recettes qui changent avec les récoltes.</p>
      <nav class="carte-page__toc" aria-label="Rubriques de la carte">{toc}</nav>
    </div>
  </section>

  <div class="section carte carte-page">
    <div class="container">{cats}
      <div class="carte__foot">
        <p>Carte de saison, susceptible d'évoluer. Prix nets, en euros. Allergènes disponibles sur demande.</p>
        <a class="btn btn--primary" href="/#reserver"><span class="btn__label">Réserver une table</span><span class="btn__icon" aria-hidden="true">{ARROW}</span></a>
        <a class="link-arrow" href="/brunch-versailles">Découvrir le brunch {ARROW}</a>
      </div>
    </div>
  </div>

{related('/carte')}"""

page('/carte', 'carte/index.html', C_TITLE, C_DESC,
     ('/assets/img/og-carte.jpg', 'La salle de Slurp à Versailles, tables rondes et carte posée sur la table'),
     ld('/carte', 'La carte', C_TITLE, C_DESC,
        ('assets/img/slurp-salle-carte-1000.jpg', 'La salle de Slurp vue depuis une table, avec la carte', 1000, 1333),
        extra=(data.menu(),)),
     carte_main, '/carte')

# ================================================================ /coffee-shop-versailles
def _cat(cid):
    return next(c for c in data.CARTE if c['id'] == cid)


CS_TITLE = 'Coffee shop à Versailles · Café de spécialité chez Slurp'
CS_DESC = ('Coffee shop au 31 rue Royale à Versailles : café de spécialité torréfié par Lomi, espresso, filtre, V60, '
           'lattes et douceurs maison, dès 8h30 en semaine.')
coffee_main = f"""  <section class="subhero" aria-labelledby="page-title">
    <div class="subhero__text">
      {crumbs('Coffee shop à Versailles')}
      <p class="pill"><span class="pill__dot"></span>Versailles · Quartier Saint-Louis</p>
      <h1 class="subhero__title" id="page-title">Un coffee shop à Versailles, <em>café de spécialité</em></h1>
      <p class="subhero__lead">Slurp est un coffee shop et bar à vins naturels au 31 rue Royale, dans le quartier Saint-Louis à Versailles. Au comptoir, des cafés de spécialité torréfiés par Lomi, servis dès 8h30 en semaine et 9h30 le week-end, avec des douceurs faites maison.</p>
      <div class="subhero__ctas">
        <a class="btn btn--primary" href="#cafes"><span class="btn__label">Voir les cafés</span><span class="btn__icon" aria-hidden="true">{ARROW}</span></a>
        <a class="btn btn--ghost" href="/infos-pratiques"><span class="btn__label">Horaires et accès</span></a>
      </div>
    </div>
    <figure class="subhero__media">
      {hero_img('slurp-latte-douceur', 'Un latte au lait mousseux et une douceur maison au coffee shop Slurp, à Versailles')}
    </figure>
  </section>

  <section class="section sub-section" id="cafe" aria-labelledby="cafe-title">
    <div class="container sub-split">
      <div>
        <p class="eyebrow">Café de spécialité</p>
        <h2 class="title-lg" id="cafe-title">Torréfié par <em>Lomi</em></h2>
      </div>
      <div class="sub-prose">
        <p>Nos cafés de spécialité sont torréfiés par Lomi. Au comptoir, on les prépare en espresso, allongé, americano, noisette, cappuccino, flat white, latte ou mocha, et en filtre ou en V60 pour une extraction plus douce.</p>
        <p>Lait de vache ou d'avoine inclus, et tous les lattes existent en glacé.</p>
      </div>
    </div>
  </section>

  <section class="section sub-section sub-section--sand" id="sans-cafe" aria-labelledby="sans-cafe-title">
    <div class="container sub-split">
      <div>
        <p class="eyebrow">Sans café</p>
        <h2 class="title-lg" id="sans-cafe-title">Thés, matcha <em>et boissons maison</em></h2>
      </div>
      <div class="sub-prose">
        <p>Pour ceux qui ne boivent pas de café&nbsp;: thés et infusions de La Route du Thé, chaï latte, matcha latte, peanut latte, sesame latte, chocolat chaud noir, lait ou blanc, et un babyccino pour les plus petits.</p>
        <p>Côté frais&nbsp;: citronnade, thé glacé et jus maison (pomme, carotte, gingembre), shot de gingembre et kombucha framboise bio.</p>
      </div>
    </div>
  </section>

  <section class="section sub-section" id="matin" aria-labelledby="matin-title">
    <div class="container sub-split sub-split--media">
      <figure class="sub-media">
        {picture('slurp-cappuccino-cookie-marbre', [400, 700], 'Un cappuccino, un cookie et une part de marbré maison chez Slurp', 700, 933, '(max-width: 900px) 92vw, 40vw', fallback='/assets/img/slurp-cappuccino-cookie-marbre-700.jpg')}
      </figure>
      <div>
        <p class="eyebrow">Le matin</p>
        <h2 class="title-lg" id="matin-title">Un café <em>et une douceur</em></h2>
        <div class="sub-prose">
          <p>Dès l'ouverture, des douceurs faites maison accompagnent le café&nbsp;: cookie (chocolat blanc-matcha ou double chocolat), cinnamon roll, carrot cake, cake citron et pavot, marbré chocolat-vanille, brownie vegan.</p>
          <p>À partir de 10h, le brunch prend le relais, du mardi au dimanche.</p>
        </div>
        <a class="link-arrow" href="/brunch-versailles">Découvrir le brunch {ARROW}</a>
      </div>
    </div>
  </section>

  <section class="section carte sub-section" id="cafes" aria-labelledby="cafes-title">
    <div class="container">
      <div class="carte__head">
        <div>
          <p class="eyebrow">La carte</p>
          <h2 class="title-lg" id="cafes-title">La carte <em>du coffee shop</em></h2>
        </div>
        <p class="carte__intro">Cafés, boissons sans café, boissons fraîches et douceurs maison, avec les prix.</p>
      </div>
      {data.carte_static(['coffee'], tabs=False)[1]}
      <div class="carte__foot">
        <p>Carte de saison, susceptible d'évoluer. Prix nets, en euros. Allergènes disponibles sur demande.</p>
        <a class="link-arrow" href="/carte">Toute la carte sur une page {ARROW}</a>
      </div>
    </div>
  </section>

  <section class="section sub-section" id="lieu" aria-labelledby="lieu-title">
    <div class="container">
      <p class="eyebrow">Le lieu</p>
      <h2 class="title-lg" id="lieu-title">Un lieu pour <em>prendre le temps</em></h2>
      <div class="sub-prose sub-prose--wide">
        <p>Slurp est imaginé comme une oasis urbaine au cœur de Versailles&nbsp;: une salle, un comptoir et un salon, entre céramiques terracotta, bois et banquettes vertes. Pour un café, pas besoin de réserver&nbsp;: passez quand vous voulez.</p>
      </div>
      <div class="sub-gallery">
        <figure>{picture('slurp-matcha-latte', [400, 700], 'Un matcha latte avec un dessin de lait', 700, 933, G, fallback='/assets/img/slurp-matcha-latte-700.jpg')}</figure>
        <figure>{picture('slurp-bar-fauteuil', [400, 700], 'Le bar de Slurp et son fauteuil', 700, 933, G, fallback='/assets/img/slurp-bar-fauteuil-700.jpg')}</figure>
        <figure>{picture('slurp-salle-tables-rondes', [400, 700], 'La salle de Slurp, ses tables rondes et ses banquettes vertes', 700, 933, G, fallback='/assets/img/slurp-salle-tables-rondes-700.jpg')}</figure>
        <figure>{picture('slurp-facade-rue-royale', [400, 700], 'La façade verte de Slurp, 31 rue Royale à Versailles', 700, 933, G, fallback='/assets/img/slurp-facade-rue-royale-700.jpg')}</figure>
      </div>
    </div>
  </section>

{infos_section('Infos pratiques', 'Horaires et <em>accès</em>', "Coffee shop&nbsp;: jusqu'à 17h du mardi au samedi, 15h le dimanche.")}

{related('/coffee-shop-versailles')}

  <section class="sub-cta" aria-labelledby="cta-title">
    <div class="sub-cta__drops drops" data-drops="bg" aria-hidden="true"></div>
    <div class="container sub-cta__inner">
      <h2 class="title-xl" id="cta-title">Passez prendre <em>un café</em></h2>
      <p>Sans réservation, du mardi au dimanche, au 31 rue Royale. Pour le brunch ou le soir, réservez votre table en ligne ou au <a class="link-underline" href="{data.TEL_HREF}">{data.TEL}</a>.</p>
      <div class="subhero__ctas">
        <a class="btn btn--light" href="/#reserver"><span class="btn__label">Réserver une table</span><span class="btn__icon" aria-hidden="true">{ARROW}</span></a>
        <a class="link-underline" href="/brunch-versailles">Découvrir le brunch</a>
      </div>
    </div>
  </section>"""

page('/coffee-shop-versailles', 'coffee-shop-versailles/index.html', CS_TITLE, CS_DESC,
     ('/assets/img/og-coffee-shop.jpg', 'Un latte et une douceur maison au coffee shop Slurp, à Versailles'),
     ld('/coffee-shop-versailles', 'Coffee shop à Versailles', CS_TITLE, CS_DESC,
        ('assets/img/slurp-latte-douceur-960.jpg', 'Un latte et une douceur maison au coffee shop Slurp', 960, 1280)),
     coffee_main, '/coffee-shop-versailles', preload=preload('slurp-latte-douceur'))


# ================================================================ /bar-a-vins-naturels-versailles
def domaines():
    """Domaines des vins à la carte, lus dans carte.js (« Domaine X, Région. Cépages. »)."""
    seen = {}
    for g in _cat('vins')['groupes']:
        for p in g['plats']:
            d = p.get('desc', '')
            if ',' not in d:
                continue
            name, rest = d.split(',', 1)
            seen.setdefault(name.strip(), rest.split('.')[0].strip())
    return seen


DOM_LIST = ''.join(f'<li><strong>{escape(n)}</strong> <span>{escape(r)}</span></li>' for n, r in domaines().items())
V_TITLE = 'Bar à vins naturels à Versailles · Slurp, rue Royale'
V_DESC = ('Bar à vins naturels rue Royale à Versailles : vins au verre et à la bouteille, plus de 50 références en cave, '
          'tapas maison du mardi au samedi dès 18h30.')
vins_main = f"""  <section class="subhero" aria-labelledby="page-title">
    <div class="subhero__text">
      {crumbs('Bar à vins naturels')}
      <p class="pill"><span class="pill__dot"></span>Versailles · Quartier Saint-Louis</p>
      <h1 class="subhero__title" id="page-title">Un bar à vins naturels à Versailles, <em>rue Royale</em></h1>
      <p class="subhero__lead">Au 31 rue Royale, dans le quartier Saint-Louis, Slurp sert des vins naturels au verre et à la bouteille, avec une cave de plus de 50 références. Du mardi au samedi, de 18h30 à 22h, on les accompagne de tapas maison à partager.</p>
      <div class="subhero__ctas">
        <a class="btn btn--primary" href="/#reserver" data-book="soir"><span class="btn__label">Réserver pour le soir</span><span class="btn__icon" aria-hidden="true">{ARROW}</span></a>
        <a class="btn btn--ghost" href="#vins"><span class="btn__label">Voir les vins</span></a>
      </div>
    </div>
    <figure class="subhero__media">
      {hero_img('slurp-cave-vins-naturels', 'La cave de vins naturels de Slurp, rue Royale à Versailles')}
    </figure>
  </section>

  <section class="section carte sub-section" id="vins" aria-labelledby="vins-title">
    <div class="container">
      <div class="carte__head">
        <div>
          <p class="eyebrow">La sélection</p>
          <h2 class="title-lg" id="vins-title">Des vins naturels <em>au verre et à la bouteille</em></h2>
        </div>
        <p class="carte__intro">Blancs, rouges, rosé, pétillant et macération&nbsp;: la sélection change avec les arrivages. Pour aller plus loin, la cave compte plus de 50 références, uniquement disponibles en bouteille&nbsp;: demandez conseil.</p>
      </div>
      {data.carte_static(['vins'], tabs=False)[1]}
    </div>
  </section>

  <section class="section sub-section sub-section--sand" id="domaines" aria-labelledby="domaines-title">
    <div class="container sub-split">
      <div>
        <p class="eyebrow">Les vignerons</p>
        <h2 class="title-lg" id="domaines-title">Les domaines <em>à la carte</em></h2>
      </div>
      <div class="sub-prose">
        <p>Les vins servis en ce moment viennent de ces domaines, de l'Alsace au Languedoc&nbsp;:</p>
        <ul class="sub-list">{DOM_LIST}</ul>
      </div>
    </div>
  </section>

  <section class="section carte sub-section" id="tapas" aria-labelledby="tapas-title">
    <div class="container">
      <div class="carte__head">
        <div>
          <p class="eyebrow">Pour accompagner</p>
          <h2 class="title-lg" id="tapas-title">Des tapas <em>à partager</em></h2>
        </div>
        <p class="carte__intro">Faites maison, du mardi au samedi de 18h30 à 22h&nbsp;: planche de charcuterie et de fromages, focaccia maison, camembert rôti, trio de dips, quelques desserts, et des bières bio de la Brasserie Volcelest, au Perray-en-Yvelines.</p>
      </div>
      {data.carte_static(['tapas'], tabs=False)[1]}
      <div class="carte__foot">
        <p>Carte de saison, susceptible d'évoluer. Prix nets, en euros. Allergènes disponibles sur demande. L'abus d'alcool est dangereux pour la santé, à consommer avec modération.</p>
        <a class="link-arrow" href="/carte">Toute la carte sur une page {ARROW}</a>
      </div>
    </div>
  </section>

  <section class="section sub-section" id="lieu" aria-labelledby="lieu-title">
    <div class="container sub-split sub-split--media">
      <figure class="sub-media">
        {picture('slurp-comptoir-cave', [400, 700], 'Le comptoir et la cave à vins de Slurp', 700, 525, '(max-width: 900px) 92vw, 40vw', fallback='/assets/img/slurp-comptoir-cave-700.jpg')}
      </figure>
      <div>
        <p class="eyebrow">Le soir chez Slurp</p>
        <h2 class="title-lg" id="lieu-title">Un verre, <em>entre amis</em></h2>
        <div class="sub-prose">
          <p>Slurp est pensé autour du partage et de la convivialité&nbsp;: au comptoir, dans le salon ou autour d'une table, on vient boire un verre et partager quelques assiettes.</p>
          <p>Pour un anniversaire ou un événement, le lieu se privatise jusqu'à 25 personnes.</p>
        </div>
        <a class="link-arrow" href="/#evenements">Demander une privatisation {ARROW}</a>
      </div>
    </div>
  </section>

{infos_section('Infos pratiques', 'Horaires et <em>accès</em>', 'Vins et tapas&nbsp;: du mardi au samedi, de 18h30 à 22h.')}

{related('/bar-a-vins-naturels-versailles')}

  <section class="sub-cta" aria-labelledby="cta-title">
    <div class="sub-cta__drops drops" data-drops="bg" aria-hidden="true"></div>
    <div class="container sub-cta__inner">
      <h2 class="title-xl" id="cta-title">Un verre <em>ce soir&nbsp;?</em></h2>
      <p>Réservez votre table pour le soir en ligne ou appelez-nous au <a class="link-underline" href="{data.TEL_HREF}">{data.TEL}</a>.</p>
      <div class="subhero__ctas">
        <a class="btn btn--light" href="/#reserver" data-book="soir"><span class="btn__label">Réserver pour le soir</span><span class="btn__icon" aria-hidden="true">{ARROW}</span></a>
        <a class="link-underline" href="/#evenements">Un groupe ou un événement&nbsp;? Demander une privatisation</a>
      </div>
    </div>
  </section>"""

page('/bar-a-vins-naturels-versailles', 'bar-a-vins-naturels-versailles/index.html', V_TITLE, V_DESC,
     ('/assets/img/og-vins-naturels.jpg', 'La cave de vins naturels de Slurp, rue Royale à Versailles'),
     ld('/bar-a-vins-naturels-versailles', 'Bar à vins naturels', V_TITLE, V_DESC,
        ('assets/img/slurp-cave-vins-naturels-960.jpg', 'La cave de vins naturels de Slurp', 960, 1280)),
     vins_main, '/bar-a-vins-naturels-versailles', preload=preload('slurp-cave-vins-naturels'))


# ================================================================ /infos-pratiques
I_TITLE = 'Horaires, adresse et réservation · Slurp Versailles'
I_DESC = ('Slurp, 31 rue Royale à Versailles : horaires du coffee shop, du brunch et du soir, téléphone, e-mail, '
          'accès et réservation en ligne.')
infos_main = f"""  <section class="subhero subhero--text" aria-labelledby="page-title">
    <div class="subhero__text">
      {crumbs('Infos pratiques')}
      <h1 class="subhero__title" id="page-title">Infos pratiques&nbsp;: <em>horaires, adresse, réservation</em></h1>
      <p class="subhero__lead">Slurp est un coffee shop, restaurant de brunch et bar à vins naturels au 31 rue Royale, 78000 Versailles, dans le quartier Saint-Louis, à quelques minutes à pied du château. Ouvert du mardi au dimanche, fermé le lundi.</p>
    </div>
  </section>

  <section class="section infos sub-section" id="infos" aria-labelledby="infos-title">
    <div class="container">
      <p class="eyebrow">L'essentiel</p>
      <h2 class="title-lg" id="infos-title">Horaires, adresse <em>et contact</em></h2>
      <div class="infos__grid sub-infos">
          {hours_card()}
          {address_card()}
          {contact_card()}
      </div>
    </div>
  </section>

  <section class="section sub-section" id="services" aria-labelledby="services-title">
    <div class="container sub-split">
      <div>
        <p class="eyebrow">Selon le moment</p>
        <h2 class="title-lg" id="services-title">Café, brunch <em>ou un verre</em></h2>
      </div>
      <div class="sub-prose">
        <ul class="hours hours--services">
          <li><span><a class="link-underline" href="/coffee-shop-versailles">Coffee shop</a></span><span>Dès l'ouverture, jusqu'à 17h du mardi au samedi et 15h le dimanche</span></li>
          <li><span><a class="link-underline" href="/brunch-versailles">Brunch</a></span><span>De 10h à 14h, du mardi au dimanche</span></li>
          <li><span><a class="link-underline" href="/bar-a-vins-naturels-versailles">Vins et tapas</a></span><span>De 18h30 à 22h, du mardi au samedi</span></li>
        </ul>
        <p>Toute la carte, avec les prix, est sur la page <a class="link-underline" href="/carte">La carte</a>.</p>
      </div>
    </div>
  </section>

  <section class="section sub-section sub-section--sand" id="reserver" aria-labelledby="reserver-title">
    <div class="container sub-split">
      <div>
        <p class="eyebrow">Réservation</p>
        <h2 class="title-lg" id="reserver-title">Réserver <em>une table</em></h2>
      </div>
      <div class="sub-prose">
        <p><strong>Brunch et soir&nbsp;:</strong> réservez en ligne sur le site, ou par téléphone au <a class="link-underline" href="{data.TEL_HREF}">{data.TEL}</a>.</p>
        <p><strong>Café&nbsp;:</strong> sans réservation, passez quand vous voulez.</p>
        <p><strong>Groupes et événements&nbsp;:</strong> Slurp se privatise jusqu'à 25 personnes (anniversaire, fête entre amis, événement professionnel). Réponse sous 48 h avec une proposition sur mesure.</p>
        <div class="subhero__ctas">
          <a class="btn btn--primary" href="/#reserver"><span class="btn__label">Réserver en ligne</span><span class="btn__icon" aria-hidden="true">{ARROW}</span></a>
          <a class="btn btn--ghost" href="/#evenements"><span class="btn__label">Demander une privatisation</span></a>
        </div>
      </div>
    </div>
  </section>

  <section class="section sub-section" id="acces" aria-labelledby="acces-title">
    <div class="container sub-split sub-split--media">
      <figure class="sub-media">
        {picture('slurp-facade-rue-royale', [400, 700], 'La façade verte de Slurp, 31 rue Royale à Versailles', 700, 933, '(max-width: 900px) 92vw, 40vw', fallback='/assets/img/slurp-facade-rue-royale-700.jpg')}
      </figure>
      <div>
        <p class="eyebrow">Accès</p>
        <h2 class="title-lg" id="acces-title">Nous <em>trouver</em></h2>
        <div class="sub-prose">
          <p>Slurp est au <strong>31 rue Royale, 78000 Versailles</strong>, dans le quartier Saint-Louis, à quelques minutes à pied du château de Versailles. La façade est verte.</p>
        </div>
        <a class="link-arrow" href="{data.MAPS}" target="_blank" rel="noopener">Itinéraire sur Google Maps {ARROW}</a>
      </div>
    </div>
  </section>

{related('/infos-pratiques')}"""

page('/infos-pratiques', 'infos-pratiques/index.html', I_TITLE, I_DESC,
     ('/assets/img/og-slurp.jpg', 'Slurp, café, brunch et vins naturels au 31 rue Royale à Versailles'),
     ld('/infos-pratiques', 'Infos pratiques', I_TITLE, I_DESC,
        ('assets/img/slurp-facade-rue-royale-700.jpg', 'La façade verte de Slurp, 31 rue Royale à Versailles', 700, 933),
        kind='ContactPage'),
     infos_main, '/infos-pratiques')

print('pages seo ok')
