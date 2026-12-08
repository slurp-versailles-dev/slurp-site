"""Génère les pages /brunch-versailles et /carte à partir de l'accueil (en-tête, menu, pied de page),
de config.js, de carte.js et de faq.py. Lancé par build.py ; ne pas modifier les pages générées à la main.

Textes : ils sont écrits ici, en français. Pour les traduire, voir _build/LISEZMOI.md."""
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
    url = f'{SITE}{path}'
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
  <meta property="og:image" content="{SITE}{image}">
  <meta name="twitter:card" content="summary_large_image">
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
<script src="/assets/js/config.js"></script>
<script src="/assets/js/gouttes.js"></script>
<script src="/assets/js/page.js"></script>
<script src="/assets/js/consent.js"></script>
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


PHOTOS_JSONLD = ['assets/img/slurp-salon-bar-960.jpg', 'assets/img/slurp-pancakes-cocoricain-960.jpg',
                 'assets/img/slurp-latte-douceur-960.jpg', 'assets/img/slurp-facade-rue-royale-700.jpg']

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
        <a class="link-arrow" href="/carte#panel-coffee">Voir tous les cafés {ARROW}</a>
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
      </div>
      <div class="faq__list">
{faq.html(faq.BRUNCH)}
      </div>
    </div>
  </section>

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

page('/brunch-versailles', 'brunch-versailles/index.html', B_TITLE, B_DESC, '/assets/img/slurp-pancakes-cocoricain-960.jpg',
     data.jsonld(data.restaurant(PHOTOS_JSONLD),
                 {**data.breadcrumb([('Accueil', f'{SITE}/'), ('Brunch à Versailles', f'{SITE}/brunch-versailles')])},
                 data.faq(faq.items(faq.BRUNCH))),
     brunch_main, '/brunch-versailles',
     preload='\n  <link rel="preload" as="image" type="image/webp" fetchpriority="high" imagesrcset="/assets/img/slurp-pancakes-cocoricain-640.webp 640w, '
             '/assets/img/slurp-pancakes-cocoricain-960.webp 960w, /assets/img/slurp-pancakes-cocoricain-1280.webp 1280w" imagesizes="(max-width: 900px) 92vw, 44vw">')

# ================================================================ /carte
C_TITLE = 'La carte de Slurp · Brunch, cafés & vins naturels à Versailles'
C_DESC = ('La carte de Slurp à Versailles : brunch maison, cafés de spécialité Lomi, tapas et vins naturels, '
          'avec les prix et les options végétariennes, vegan et sans gluten.')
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
  </div>"""

page('/carte', 'carte/index.html', C_TITLE, C_DESC, '/assets/img/slurp-pancakes-cocoricain-960.jpg',
     data.jsonld(data.restaurant(PHOTOS_JSONLD), data.menu(),
                 data.breadcrumb([('Accueil', f'{SITE}/'), ('La carte', f'{SITE}/carte')])),
     carte_main, '/carte')
print('pages seo ok')
