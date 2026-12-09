import os as _os
HERE = _os.path.dirname(_os.path.abspath(__file__)) + '/'
ROOT = _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))) + '/'
"""Génère les pages légales, la page 404, le sitemap, le robots.txt et le .htaccess."""
import re
import sys

SITE = sys.argv[1] if len(sys.argv) > 1 else "https://www.slurp-versailles.com"
S = ROOT
MAJ = "27 novembre 2026"
index = open(S + "index.html", encoding="utf-8").read()
emblem = re.search(r'<symbol id="sym-emblem" viewBox="([^"]+)">(.*?)</symbol>', index, re.S)


def head(title, desc, file, base="", robots="index, follow", extra=""):
    canon = f"{SITE}/{file}"
    return f"""<!DOCTYPE html>
<html lang="fr">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{title}</title>
  <meta name="description" content="{desc}">
  <meta name="robots" content="{robots}">
  <meta http-equiv="Content-Security-Policy" content="upgrade-insecure-requests">
  {'<link rel="canonical" href="' + canon + '">' if file is not None else ''}
  <meta name="theme-color" content="#f1e7d8">
  <meta property="og:type" content="website">
  <meta property="og:site_name" content="Slurp Versailles">
  <meta property="og:title" content="{title}">
  <meta property="og:description" content="{desc}">
  <meta property="og:image" content="{SITE}/assets/img/og-slurp.jpg">
  <meta name="twitter:card" content="summary_large_image">
  <link rel="icon" href="{base}favicon.ico" sizes="32x32">
  <link rel="icon" href="{base}assets/img/favicon.svg" type="image/svg+xml">
  <link rel="apple-touch-icon" href="{base}assets/img/apple-touch-icon.png">
  <link rel="manifest" href="{base}site.webmanifest">
  <script src="{base}assets/js/i18n.js"></script>
  <link rel="stylesheet" href="{base}assets/css/fonts.css">
  <link rel="stylesheet" href="{base}assets/css/style.css">{extra}
</head>
"""


def legal_nav(current):
    items = [("mentions-legales.html", "Mentions légales"), ("confidentialite.html", "Politique de confidentialité"),
             ("cgu.html", "Conditions générales d'utilisation")]
    links = "".join(
        f'<a class="link-underline" href="{f}"{" aria-current=\"page\"" if f == current else ""}>{t}</a>' for f, t in items)
    return f"""    <nav class="legal__nav" aria-label="Informations légales">
      {links}<button type="button" class="link-underline" data-consent-open>Gestion des cookies</button>
    </nav>"""


def legal_page(file, title, desc, h1, body, french_only=True):
    notice = '\n    <p class="legal__lang">Cette page est disponible en français uniquement.</p>' if french_only else ""
    html = head(f"{title} · Slurp Versailles", desc, file) + f"""<body>
  <main class="legal">
    <a class="link-arrow" href="index.html">← Retour au site</a>{notice}
    <h1>{h1}</h1>
    <p class="legal__date" translate="no">Dernière mise à jour : {MAJ}</p>
{body}
{legal_nav(file)}
  </main>
<script>window.SLURP_I18N && SLURP_I18N.apply && SLURP_I18N.apply();</script>
<script src="assets/js/consent.js"></script>
</body>
</html>
"""
    open(S + file, "w", encoding="utf-8").write(html)


# ---------------------------------------------------------------- Mentions légales
legal_page("mentions-legales.html", "Mentions légales",
           "Mentions légales du site de Slurp, coffee shop, brunch et bar à vins naturels au 31 rue Royale à Versailles.",
           "Mentions légales", """    <h2>Éditeur du site</h2>
    <p>Slurp SARL, société à responsabilité limitée au capital de 5 000 €</p>
    <p>Siège social : 31 rue Royale, 78000 Versailles</p>
    <p>SIRET : 102 220 910 00016 · RCS Versailles 102 220 910</p>
    <p>N° de TVA intracommunautaire : FR55 102 220 910</p>
    <p>Contact : slurp.versailles@gmail.com · 01 80 90 28 66</p>
    <p>Directrice de la publication : Noellie Audoynaud, gérante</p>
    <h2>Hébergement</h2>
    <p>Vercel Inc., 440 N Barranca Avenue #4133, Covina, CA 91723, États-Unis · <a href="https://vercel.com" target="_blank" rel="noopener">vercel.com</a></p>
    <h2>Propriété intellectuelle</h2>
    <p>L'ensemble des contenus de ce site (textes, logo, visuels, charte graphique) est la propriété de Slurp. Toute reproduction sans autorisation est interdite.</p>
    <h2>Données personnelles</h2>
    <p>Les informations transmises lors d'une demande de réservation (nom, téléphone, e-mail) servent uniquement à gérer votre réservation. Elles ne sont ni cédées ni revendues. Conformément au RGPD, vous pouvez demander l'accès, la rectification ou la suppression de vos données en écrivant à slurp.versailles@gmail.com.</p>
    <p>Les réservations en ligne peuvent être gérées par Zenchef, qui traite vos données selon sa propre politique de confidentialité.</p>
    <h2>Alcool</h2>
    <p>L'abus d'alcool est dangereux pour la santé, à consommer avec modération. La vente d'alcool est interdite aux mineurs.</p>
    <p>Pour des raisons liées à notre licence, toute boisson alcoolisée doit être accompagnée d'un plat de notre carte brunch ou tapas.</p>""",
           french_only=False)

# ---------------------------------------------------------------- Confidentialité (RGPD)
legal_page("confidentialite.html", "Politique de confidentialité",
           "Comment Slurp protège vos données personnelles : réservations, demandes de privatisation, cookies et vos droits (RGPD).",
           "Politique de confidentialité", """    <p>Slurp attache une grande importance à la protection de vos données personnelles. Cette page explique quelles données nous recueillons sur ce site, pourquoi, combien de temps nous les gardons et comment exercer vos droits, conformément au Règlement général sur la protection des données (RGPD) et à la loi Informatique et Libertés.</p>

    <h2>Responsable du traitement</h2>
    <p>Slurp SARL, 31 rue Royale, 78000 Versailles, représentée par Noellie Audoynaud, gérante.<br>Contact : <a href="mailto:slurp.versailles@gmail.com">slurp.versailles@gmail.com</a> · 01 80 90 28 66</p>

    <h2>Les données que nous recueillons</h2>
    <p>Nous ne recueillons que les données que vous nous transmettez volontairement :</p>
    <ul>
      <li><strong>Demande de réservation</strong> : nom et prénom, téléphone, e-mail, service, date, heure, nombre de personnes et, si vous le souhaitez, une précision (par exemple une allergie).</li>
      <li><strong>Demande de privatisation</strong> : type d'événement, date, nombre de personnes, moment, nom et prénom, téléphone, e-mail, société (facultatif) et description de votre projet.</li>
    </ul>
    <p>Si vous nous signalez une allergie ou une intolérance, cette information sert uniquement à préparer votre venue en toute sécurité.</p>
    <p>Avec votre accord, le site mesure sa fréquentation (pages vues, durée de visite, type d'appareil, ville approximative) grâce à Google Tag Manager. Il ne contient ni publicité, ni pixel de réseau social.</p>

    <h2>Pourquoi nous les utilisons</h2>
    <ul>
      <li>Traiter et confirmer votre réservation, et vous prévenir en cas d'imprévu : mesures prises à votre demande avant votre venue (article 6.1.b du RGPD).</li>
      <li>Répondre à votre demande de privatisation et vous adresser une proposition : mesures précontractuelles prises à votre demande (article 6.1.b du RGPD).</li>
      <li>Mesurer la fréquentation du site pour l'améliorer, uniquement si vous l'acceptez : votre consentement (article 6.1.a du RGPD), que vous pouvez retirer à tout moment.</li>
    </ul>
    <p>Nous n'utilisons pas vos données à des fins publicitaires et ne vous inscrivons à aucune lettre d'information sans votre accord.</p>

    <h2>Qui y a accès</h2>
    <p>Vos données sont destinées à l'équipe de Slurp uniquement. Elles ne sont jamais vendues ni cédées. Elles peuvent être traitées, pour notre compte, par les prestataires techniques suivants :</p>
    <ul>
      <li>Vercel Inc. (États-Unis), hébergeur du site. Vercel adhère au cadre de protection des données UE-États-Unis (Data Privacy Framework), qui encadre ce transfert ;</li>
      <li>Google (messagerie Gmail), qui reçoit les demandes envoyées par e-mail, et Google Ireland Ltd / Google LLC (États-Unis) pour la mesure de fréquentation si vous l'acceptez. Google adhère au cadre de protection des données UE-États-Unis (Data Privacy Framework) ;</li>
      <li>Zenchef (France), si vous réservez avec le module de réservation en ligne ;</li>
      <li>Formspree (États-Unis), si l'envoi direct des formulaires est activé. Les transferts hors de l'Union européenne sont alors encadrés par les garanties prévues par le RGPD (clauses contractuelles types ou cadre de protection des données UE-États-Unis).</li>
    </ul>

    <h2>Combien de temps nous les gardons</h2>
    <ul>
      <li>Demandes de réservation : jusqu'à 1 an après la date de la réservation.</li>
      <li>Demandes de privatisation : jusqu'à 3 ans après notre dernier échange, puis, en cas de prestation, pendant la durée légale de conservation des documents comptables (10 ans).</li>
    </ul>

    <h2 id="cookies">Cookies et stockage local</h2>
    <p>Le site n'utilise aucun cookie publicitaire. Il enregistre, dans votre navigateur, les informations nécessaires à son fonctionnement, qui ne demandent pas votre accord :</p>
    <ul>
      <li><strong>slurp-lang</strong> : la langue que vous avez choisie, conservée jusqu'à ce que vous en changiez ;</li>
      <li><strong>slurp-consent</strong> : votre choix concernant les cookies, conservé 6 mois ;</li>
      <li><strong>slurp-visited</strong> : évite de rejouer l'animation d'ouverture, supprimé à la fermeture de l'onglet.</li>
    </ul>
    <p>Des services tiers peuvent déposer leurs propres cookies :</p>
    <ul>
      <li><strong>Google Tag Manager et Google Analytics</strong> (mesure de fréquentation) : l'outil est chargé sur chaque page en mode « mesure refusée » (mode de consentement de Google). Tant que vous n'avez pas cliqué sur « Accepter », aucun cookie de mesure n'est déposé ; Google peut seulement recevoir des signaux techniques sans cookie (par exemple le chargement d'une page), qui ne permettent pas de vous suivre d'une visite à l'autre. Avec votre accord, les cookies de mesure (par exemple <em>_ga</em>) sont conservés 13 mois au plus. Si vous retirez votre accord, la mesure s'arrête et ces cookies sont effacés.</li>
      <li><strong>Google Maps</strong> (carte de la section « Nous trouver ») : la carte n'est chargée que si vous l'acceptez dans le bandeau ou en cliquant sur « Afficher la carte ». Sans votre accord, aucune donnée n'est envoyée à Google ; le lien « Itinéraire » reste disponible.</li>
      <li><strong>Zenchef</strong> (module de réservation intégré à la section « Réservation ») : il se charge lorsque vous arrivez sur cette partie de la page, et Zenchef peut alors déposer les cookies nécessaires à son fonctionnement et à votre réservation.</li>
    </ul>
    <p>Vous pouvez modifier votre choix à tout moment avec le lien « Gestion des cookies » en bas de chaque page.</p>

    <h2>Vos droits</h2>
    <p>Vous disposez d'un droit d'accès, de rectification, d'effacement, de limitation, d'opposition et de portabilité de vos données, ainsi que du droit de définir des directives relatives à leur sort après votre décès. Pour les exercer, écrivez-nous à <a href="mailto:slurp.versailles@gmail.com">slurp.versailles@gmail.com</a> ou par courrier au 31 rue Royale, 78000 Versailles. Nous vous répondons dans un délai d'un mois.</p>
    <p>Si vous estimez que vos droits ne sont pas respectés, vous pouvez adresser une réclamation à la CNIL : <a href="https://www.cnil.fr/fr/plaintes" target="_blank" rel="noopener">www.cnil.fr</a>.</p>

    <h2>Sécurité</h2>
    <p>Le site est servi exclusivement en connexion sécurisée (HTTPS). Les demandes que vous nous adressez ne sont accessibles qu'à l'équipe de Slurp.</p>""")

# ---------------------------------------------------------------- CGU
legal_page("cgu.html", "Conditions générales d'utilisation",
           "Conditions générales d'utilisation du site de Slurp, coffee shop, brunch et bar à vins naturels à Versailles.",
           "Conditions générales d'utilisation", """    <h2>1. Objet</h2>
    <p>Les présentes conditions générales d'utilisation (CGU) encadrent l'accès et l'utilisation du site de Slurp, coffee shop, brunch et bar à vins naturels situé au 31 rue Royale, 78000 Versailles, édité par Slurp SARL (voir les <a href="mentions-legales.html">mentions légales</a>). En naviguant sur le site, vous acceptez ces conditions.</p>

    <h2>2. Accès au site</h2>
    <p>Le site est accessible gratuitement, à toute personne disposant d'un accès à internet. Nous faisons notre possible pour qu'il soit disponible en permanence, sans pouvoir le garantir : il peut être interrompu pour maintenance, mise à jour ou en cas de panne, sans que notre responsabilité puisse être engagée.</p>

    <h2>3. Contenu du site</h2>
    <p>La carte, les prix, les horaires et les photos sont donnés à titre indicatif. Notre carte suit les saisons et les arrivages : les plats, les vins et les prix peuvent évoluer sans préavis. Seuls les prix affichés sur place font foi. Les photos signalées comme « photo d'illustration » ne représentent pas nécessairement nos plats ou notre salle.</p>
    <p>Les informations sur les allergènes sont disponibles sur demande auprès de l'équipe.</p>

    <h2>4. Réservations</h2>
    <p>Les formulaires du site permettent de faire une <strong>demande</strong> de réservation. Une table n'est réservée qu'après notre confirmation, par téléphone, par e-mail ou par le module de réservation en ligne. Les réservations sont limitées à 6 personnes ; au-delà, merci de nous appeler ou de faire une demande de privatisation.</p>
    <p>En cas d'empêchement, merci de nous prévenir le plus tôt possible pour libérer la table. En cas de retard important, nous pouvons être amenés à redonner la table.</p>

    <h2>5. Privatisations et événements</h2>
    <p>Une demande de privatisation (jusqu'à 25 personnes) donne lieu à une proposition personnalisée. La privatisation n'est confirmée qu'après l'acceptation écrite de cette proposition, selon les conditions (prix, acompte, annulation) qui y sont précisées.</p>

    <h2>6. Alcool</h2>
    <p>La vente d'alcool est interdite aux mineurs de moins de 18 ans ; une pièce d'identité peut être demandée. Pour des raisons liées à notre licence, toute boisson alcoolisée doit être accompagnée d'un plat de notre carte brunch ou tapas. L'abus d'alcool est dangereux pour la santé, à consommer avec modération.</p>

    <h2>7. Propriété intellectuelle</h2>
    <p>Le nom et le logo Slurp, les textes, la charte graphique, les motifs et les visuels du site sont protégés. Toute reproduction ou utilisation, totale ou partielle, sans notre autorisation écrite est interdite.</p>

    <h2>8. Liens vers d'autres sites</h2>
    <p>Le site contient des liens vers des services tiers (Instagram, Google Maps, Zenchef). Nous ne sommes pas responsables de leur contenu ni de leurs pratiques en matière de données personnelles.</p>

    <h2>9. Responsabilité</h2>
    <p>Nous veillons à l'exactitude des informations publiées, sans pouvoir garantir l'absence d'erreur. Slurp ne peut être tenu responsable d'un dommage résultant de l'utilisation du site, d'une indisponibilité temporaire ou d'une information devenue inexacte.</p>

    <h2>10. Données personnelles</h2>
    <p>Le traitement de vos données et l'utilisation des cookies sont décrits dans notre <a href="confidentialite.html">politique de confidentialité</a>.</p>

    <h2>11. Modification des CGU</h2>
    <p>Nous pouvons modifier ces conditions à tout moment. La version applicable est celle en ligne lors de votre visite.</p>

    <h2>12. Droit applicable</h2>
    <p>Les présentes CGU sont soumises au droit français. En cas de litige, et à défaut d'accord amiable, les tribunaux compétents sont ceux du ressort de Versailles, sous réserve des règles protectrices applicables aux consommateurs.</p>

    <h2>Contact</h2>
    <p>Pour toute question : <a href="mailto:slurp.versailles@gmail.com">slurp.versailles@gmail.com</a> · 01 80 90 28 66.</p>""")

# ---------------------------------------------------------------- 404
vb, paths = emblem.group(1), emblem.group(2)
page404 = head("Page introuvable · Slurp Versailles", "Cette page n'existe pas ou plus. Retrouvez la carte et la réservation de Slurp à Versailles.",
               None, base="/", robots="noindex") + f"""<body class="page-404">
  <main class="e404">
    <div class="e404__drops drops" data-drops-404 aria-hidden="true"></div>
    <div class="e404__inner">
      <a class="e404__logo" href="/" aria-label="Slurp, accueil"><svg viewBox="{vb}" aria-hidden="true">{paths}</svg></a>
      <p class="eyebrow">Erreur 404</p>
      <h1 class="title-xl">Oups, cette page <em>s'est évaporée</em></h1>
      <p class="e404__text">Comme un bon café, elle a été bue jusqu'à la dernière goutte. Revenez à l'accueil pour découvrir la carte ou réserver une table.</p>
      <div class="e404__ctas">
        <a class="btn btn--primary" href="/"><span class="btn__label">Retour à l'accueil</span></a>
        <a class="btn btn--ghost" href="/#carte"><span class="btn__label">Voir la carte</span></a>
        <a class="link-arrow" href="/#reserver">Réserver une table <svg viewBox="0 0 24 24"><path d="M5 12h14M13 6l6 6-6 6"/></svg></a>
      </div>
    </div>
  </main>
<script src="/assets/js/gouttes.js"></script>
<script>
  (function () {{
    var G = window.SLURP_GOUTTES, box = document.querySelector("[data-drops-404]");
    if (G && box) box.innerHTML = '<svg viewBox="0 0 ' + G.w + ' ' + G.h + '" preserveAspectRatio="xMidYMid slice">' +
      G.paths.map(function (d) {{ return '<path d="' + d + '"/>'; }}).join("") + "</svg>";
    window.SLURP_I18N && SLURP_I18N.apply && SLURP_I18N.apply();
  }})();
</script>
<script src="/assets/js/consent.js"></script>
</body>
</html>
"""
open(S + "404.html", "w", encoding="utf-8").write(page404)

# ---------------------------------------------------------------- sitemap & robots
# Accueil : version française « / » et version anglaise « /en » (pages distinctes, liées par hreflang).
# Les autres langues (?lang=de…) sont une traduction affichée au visiteur, pas des pages à indexer.
MAJ_SITEMAP = "2026-12-09"
HOME = [("fr", ""), ("en", "en")]
alts = "".join(f'\n    <xhtml:link rel="alternate" hreflang="{h}" href="{SITE}/{q}"/>' for h, q in HOME)
alts += f'\n    <xhtml:link rel="alternate" hreflang="x-default" href="{SITE}/"/>'
urls = "".join(f"""
  <url>
    <loc>{SITE}/{q}</loc>
    <lastmod>{MAJ_SITEMAP}</lastmod>
    <changefreq>monthly</changefreq>
    <priority>{'1.0' if not q else '0.8'}</priority>{alts}
  </url>""" for h, q in HOME)
for f in ("brunch-versailles", "coffee-shop-versailles", "bar-a-vins-naturels-versailles", "carte", "infos-pratiques"):
    urls += f"""
  <url>
    <loc>{SITE}/{f}</loc>
    <lastmod>{MAJ_SITEMAP}</lastmod>
    <changefreq>monthly</changefreq>
    <priority>0.9</priority>
  </url>"""
for f in ("mentions-legales.html", "confidentialite.html", "cgu.html"):
    urls += f"""
  <url>
    <loc>{SITE}/{f}</loc>
    <lastmod>2026-11-27</lastmod>
    <changefreq>yearly</changefreq>
    <priority>0.2</priority>
  </url>"""
open(S + "sitemap.xml", "w", encoding="utf-8").write(
    f"""<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">{urls}
</urlset>
""")
# robots.txt : tous les robots sont autorisés (choix validé par Slurp, décembre 2026).
# Chaque robot connu est nommé pour documenter son rôle ; « Allow: / » ne change rien au comportement par défaut.
# Pour bloquer un robot plus tard, remplacer « Allow: / » par « Disallow: / » sous son nom.
BOTS = [
    ("Moteurs de recherche", [("Googlebot", "Google Search, y compris AI Overviews et AI Mode"),
                              ("Bingbot", "Bing, utilisé aussi par Microsoft Copilot")]),
    ("Recherche dans les assistants IA", [("OAI-SearchBot", "recherche dans ChatGPT"),
                                          ("ChatGPT-User", "page consultée à la demande d'un utilisateur de ChatGPT"),
                                          ("PerplexityBot", "recherche dans Perplexity"),
                                          ("Perplexity-User", "page consultée à la demande d'un utilisateur de Perplexity"),
                                          ("Claude-SearchBot", "recherche dans Claude"),
                                          ("Claude-User", "page consultée à la demande d'un utilisateur de Claude")]),
    ("Entraînement des modèles d'IA (autorisé : aide les IA à connaître Slurp)",
     [("GPTBot", "OpenAI"), ("ClaudeBot", "Anthropic"),
      ("Google-Extended", "Gemini ; sans effet sur Google Search ni AI Overviews")]),
]
rules = ""
for title, bots in BOTS:
    rules += f"\n# ---- {title}\n"
    for name, why in bots:
        rules += f"# {name} : {why}\nUser-agent: {name}\nAllow: /\n\n"
open(S + "robots.txt", "w", encoding="utf-8").write(f"""# Slurp Versailles · https://www.slurp-versailles.com
# Tous les robots peuvent explorer le site (sauf les fichiers de travail ci-dessous).
{rules}
# ---- Tous les autres robots
User-agent: *
Allow: /
Disallow: /index.src.html
Disallow: /LISEZMOI.md

Sitemap: {SITE}/sitemap.xml
""")
print("pages ok")
