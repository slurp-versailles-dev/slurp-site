"""Génère les pages /brunch-versailles et /carte à partir de l'accueil (en-tête, menu, pied de page),
de config.js, de carte.js et de faq.py. Lancé par build.py ; ne pas modifier les pages générées à la main.

Textes : ils sont écrits ici, en français. Pour les traduire, voir _build/LISEZMOI.md."""
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import data  # noqa: E402
import evenement  # noqa: E402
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


def head(path, title, desc, image, jsonld, preload='', lang_page=False):
    url = f'{SITE}{path}'
    return f"""<!DOCTYPE html>
<html lang="fr"{' data-lang-page="fr"' if lang_page else ''}>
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


def page(path, file, title, desc, image, jsonld, main, nav_href, preload='', lang_page=False):
    html = (head(path, title, desc, image, jsonld, preload, lang_page) + f"""<body class="page-sub">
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

# ================================================================ /nouvel-an-versailles-reservation
# Page de l'événement à la une (date, prix et menu lus dans evenement.py). Écrite en français uniquement :
# data-lang-page="fr" évite un mélange de langues ; le sélecteur renvoie vers l'accueil traduit.
if evenement.EVENEMENT:
    E = evenement.EVENEMENT
    JOUR = E['date'][:10]
    N_URL = SITE + E['page']
    ZC = (f"https://bookings.zenchef.com/results?rid={data.CFG['reservation']['zenchefRid']}&amp;lang=fr&amp;sdk=1"
          f"&amp;primaryColor={data.CFG['reservation']['zenchefCouleur']}")
    ZC_JOUR = f"{ZC}&amp;day={JOUR}&amp;pax=2&amp;shxpid={E['zenchef_offre']}"  # soirée du 31 présélectionnée
    MAXPAX = data.CFG['reservation']['couvertsMax']
    N_TITLE = f"Nouvel An à Versailles : menu à {E['prix']} € et réservation | Slurp"
    N_DESC = (f"Réveillon du Nouvel An à Versailles, jeudi 31 décembre 2026 dès 19h : menu à {E['prix']} € par personne, "
              "coupe de champagne comprise. Réservez votre table en ligne chez Slurp.")
    N_FAQ = [
        ("Où fêter le Nouvel An à Versailles ?",
         "Slurp, restaurant et bar à vins naturels du 31 rue Royale, dans le quartier Saint-Louis, propose un dîner de réveillon "
         "le jeudi 31 décembre 2026, dès 19h et jusqu'à 1h du matin."),
        ("Comment réserver une table pour le réveillon du 31 décembre ?",
         "Directement sur cette page, avec le module de réservation en ligne : choisissez le nombre de personnes et votre heure "
         f"d'arrivée. Vous pouvez aussi réserver par téléphone au {data.TEL}."),
        ("Quel est le prix du menu du Nouvel An ?",
         f"Le menu du Réveillon est à {E['prix']} € par personne. Il comprend la mise en bouche, l'entrée, un plat au choix, "
         "le dessert et une coupe de champagne."),
        ("À quelle heure commence la soirée du 31 décembre ?",
         "Nous vous accueillons dès 19h et nous restons ouverts jusqu'à 1h du matin, pour passer minuit à table et trinquer à 2027."),
        ("Y a-t-il un plat sans viande ni poisson au menu du réveillon ?",
         "Oui, le risotto aux petits pois et à la menthe, avec parmesan, oignons croustillants et œuf mollet. "
         f"Pour une allergie ou un régime particulier, appelez-nous au {data.TEL} avant de réserver."),
        ("Peut-on réserver pour un groupe le soir du Nouvel An ?",
         f"Pour une tablée de plus de {MAXPAX} personnes, appelez-nous au {data.TEL} : nous regardons ensemble ce qui est possible."),
        ("Slurp est-il ouvert en journée le 31 décembre ?",
         "Oui, Slurp ouvre à 8h30 le jeudi 31 décembre 2026. Le menu du Réveillon est servi le soir, dès 19h."),
    ]
    faq_html = '\n'.join(
        f'<details class="faq__item" open><summary class="faq__q">{q}</summary><p class="faq__a">{a}</p></details>' for q, a in N_FAQ)
    rows = ''.join(
        f'<li class="nye-menu__row"><h3 class="nye-menu__label">{t}</h3><div>'
        + '<p class="nye-menu__or">ou</p>'.join(f'<p class="nye-menu__dish">{p}</p>' for p in plats) + '</div></li>'
        for t, plats in E['menu'])
    fin = f'data-event data-event-fin="{JOUR}"'
    hours = hours_card().replace('data-hours>', 'data-hours><li class="hours__special"><span>Jeudi 31 décembre</span><span>08h30 – 01h00</span></li>')
    nye_main = f"""  <section class="nye" aria-labelledby="page-title">
    <div class="nye__menu">
      <h1 class="nye__title" id="page-title">Nouvel An à Versailles&nbsp;: <em>réservez votre réveillon</em></h1>
      <p class="nye__meta"><span>Jeudi 31 décembre <span class="nye__year">2026</span></span> <span>Dès 19h</span> <strong>{E['prix']}&nbsp;€ par personne</strong></p>
      <h2 class="sr-only">Menu du Réveillon</h2>
      <ol class="nye-menu">{rows}</ol>
    </div>
    <div class="nye__book" id="reserver">
      <h2 class="sr-only">Réservez votre table</h2>
      <p class="nye__past" data-event-apres="{JOUR}" hidden>Le réveillon du 31 décembre 2026 est passé. Merci à toutes et à tous&nbsp;! Vous pouvez réserver ici pour un brunch ou une soirée chez Slurp.</p>
      <iframe class="nye__frame" src="{ZC_JOUR}" data-src-apres="{ZC}" {fin} title="Réserver une table chez Slurp pour le réveillon du 31 décembre"></iframe>
      <p class="nye__help">Le module ne s'affiche pas&nbsp;? <a class="link-underline" href="{data.ZENCHEF.replace('&', '&amp;')}&amp;day={JOUR}&amp;shxpid={E['zenchef_offre']}" target="_blank" rel="noopener">Ouvrir la réservation</a> ou <a class="link-underline" href="{data.TEL_HREF}">{data.TEL}</a></p>
    </div>
  </section>

  <section class="section sub-section" id="soiree" aria-labelledby="soiree-title">
    <div class="container sub-split">
      <div>
        {crumbs('Nouvel An à Versailles')}
        <p class="eyebrow">La soirée du 31 décembre</p>
        <h2 class="title-lg" id="soiree-title">Un réveillon du Nouvel An <em>au cœur de Versailles</em></h2>
      </div>
      <div class="sub-prose">
        <p>Vous cherchez un <strong>restaurant pour le Nouvel An à Versailles</strong>&nbsp;? Le jeudi 31 décembre 2026, Slurp dresse ses tables pour le dîner de la Saint-Sylvestre. Au 31 rue Royale, dans le quartier Saint-Louis, on s'installe dès 19h et on reste jusqu'à 1h du matin&nbsp;: le temps de dîner tranquillement, de passer minuit ensemble et de lever son verre à 2027.</p>
        <p>Le reste de l'année, Slurp est un coffee shop, une table de brunch et un <strong>bar à vins naturels</strong>. Pour le réveillon, le lieu garde ce qui fait son caractère&nbsp;: une salle à taille humaine, du bois, des céramiques terracotta, des banquettes vertes et une cuisine de saison.</p>
        <p>Dîner en amoureux, soirée entre amis ou réveillon en famille&nbsp;: réservez votre table en ligne, le menu est le même pour tous, à {E['prix']}&nbsp;€ par personne.</p>
      </div>
    </div>
  </section>

  <section class="section sub-section sub-section--sand" id="menu-reveillon" aria-labelledby="menu-title">
    <div class="container sub-split">
      <div>
        <p class="eyebrow">Le dîner</p>
        <h2 class="title-lg" id="menu-title">Le menu du Nouvel An, <em>de la truffe au champagne</em></h2>
      </div>
      <div class="sub-prose">
        <p>Le <strong>menu du réveillon du 31 décembre</strong> s'ouvre sur une profiterole au comté et sa crème délicate à la truffe. L'entrée joue la fraîcheur, avec une crème de basilic, un tartare de haricots rouges et tomates, de la feta et du sésame torréfié.</p>
        <p>Vient ensuite le plat, à choisir entre deux assiettes&nbsp;: un <strong>risotto aux petits pois et à la menthe</strong>, avec parmesan, oignons croustillants et œuf mollet, ou un <strong>pavé de saumon sauce champagne</strong>, servi avec des légumes fondants et un écrasé de pommes de terre.</p>
        <p>En dessert, la poire se décline confite et pochée sur un sablé cacao, avec une chantilly à la fève tonka. Et pour fêter la nouvelle année, une <strong>coupe de champagne</strong> est comprise dans le menu.</p>
        <ul class="values">
          <li class="value"><span class="value__num">01</span><h3>Menu à {E['prix']}&nbsp;€</h3><p>Mise en bouche, entrée, plat au choix, dessert et coupe de champagne.</p></li>
          <li class="value"><span class="value__num">02</span><h3>Sans viande ni poisson</h3><p>Avec le risotto, tout le dîner peut se faire sans viande ni poisson.</p></li>
          <li class="value"><span class="value__num">03</span><h3>Minuit à table</h3><p>Ouvert jusqu'à 1h du matin, exceptionnellement pour le 31 décembre.</p></li>
        </ul>
      </div>
    </div>
  </section>

  <section class="section sub-section" id="lieu" aria-labelledby="lieu-title">
    <div class="container sub-split sub-split--media">
      <figure class="sub-media">
        {picture('slurp-salon-bar', [640, 960, 1400], "Le salon et le bar de Slurp, restaurant du quartier Saint-Louis à Versailles", 960, 1280, '(max-width: 900px) 92vw, 40vw', fallback='/assets/img/slurp-salon-bar-960.jpg')}
      </figure>
      <div>
        <p class="eyebrow">Le lieu</p>
        <h2 class="title-lg" id="lieu-title">Dîner le 31 décembre <em>près du Château</em></h2>
        <div class="sub-prose">
          <p>Slurp se trouve <strong>rue Royale, à quelques minutes à pied du château de Versailles</strong>, dans le quartier Saint-Louis. On peut commencer la soirée par une promenade autour du Château, puis venir dîner sans reprendre la voiture.</p>
          <p>En transports, descendez à la gare Versailles Château Rive Gauche (RER&nbsp;C), à quelques minutes à pied du restaurant. Pour le retour après minuit, pensez à vérifier les horaires de la nuit du 31 décembre.</p>
        </div>
        <p class="nye__link"><a class="link-arrow" href="{data.MAPS.replace('&', '&amp;')}" target="_blank" rel="noopener">Voir l'itinéraire {ARROW}</a></p>
      </div>
    </div>
  </section>

  <section class="section infos sub-section" id="infos" aria-labelledby="infos-title">
    <div class="container">
      <p class="eyebrow">Infos pratiques</p>
      <h2 class="title-lg" id="infos-title">Votre soirée du Nouvel An <em>en pratique</em></h2>
      <p class="sub-key" {fin}>Réveillon&nbsp;: jeudi 31 décembre 2026, de 19h à 1h du matin.</p>
      <div class="infos__grid sub-infos">
          {hours}
          {address_card()}
          {contact_card()}
      </div>
    </div>
  </section>

  <section class="section sub-section" id="faq" aria-labelledby="faq-title">
    <div class="container faq__grid">
      <div class="faq__intro">
        <p class="eyebrow">Questions fréquentes</p>
        <h2 class="title-lg" id="faq-title">Réserver son réveillon <em>à Versailles</em></h2>
      </div>
      <div class="faq__list">
{faq_html}
      </div>
    </div>
  </section>

  <section class="sub-cta" {fin} aria-labelledby="cta-title">
    <div class="sub-cta__drops drops" data-drops="bg" aria-hidden="true"></div>
    <div class="container sub-cta__inner">
      <h2 class="title-xl" id="cta-title">On trinque <em>à 2027&nbsp;?</em></h2>
      <p>Réservez votre table pour le réveillon du Nouvel An à Versailles, en ligne ou par téléphone au <a class="link-underline" href="{data.TEL_HREF}">{data.TEL}</a>.</p>
      <div class="subhero__ctas">
        <a class="btn btn--light" href="#reserver"><span class="btn__label">Réserver pour le 31</span><span class="btn__icon" aria-hidden="true">{ARROW}</span></a>
        <a class="link-underline" href="/carte">Voir la carte habituelle</a>
      </div>
    </div>
  </section>"""

    n_menu = {'@type': 'Menu', '@id': f'{N_URL}#menu', 'name': "Menu du Réveillon du Nouvel An", 'url': N_URL, 'inLanguage': 'fr',
              'offers': {'@type': 'Offer', 'price': E['prix'], 'priceCurrency': 'EUR'},
              'hasMenuSection': [{'@type': 'MenuSection', 'name': t, 'hasMenuItem': [{'@type': 'MenuItem', 'name': p} for p in plats]}
                                 for t, plats in E['menu']]}
    page(E['page'], E['page'].strip('/') + '/index.html', N_TITLE, N_DESC, '/assets/img/og-slurp.jpg',
         data.jsonld(evenement.jsonld(SITE, data.RID), n_menu, data.restaurant(PHOTOS_JSONLD),
                     data.breadcrumb([('Accueil', f'{SITE}/'), ('Nouvel An à Versailles', N_URL)]),
                     data.faq(N_FAQ)),
         nye_main, E['page'], lang_page=True,
         preload='\n  <link rel="preload" as="font" type="font/woff2" href="/assets/fonts/caprasimo-latin-fb781f.woff2" crossorigin>'
                 '\n  <link rel="preconnect" href="https://bookings.zenchef.com">')
    # Les boutons « Réserver » de l'en-tête et du menu mobile mènent au module de cette page
    f = S + E['page'].strip('/') + '/index.html'
    t = open(f, encoding='utf-8').read().replace('href="/#reserver"', 'href="#reserver"')
    open(f, 'w', encoding='utf-8').write(t)

print('pages seo ok')
