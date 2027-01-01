"""Événement à la une de l'accueil : encart au-dessus du titre, section détaillée sous le bandeau
défilant, données Google (Event) et traductions. Tout est dans ce fichier.

- Le tout disparaît seul le lendemain de la date (renderEvent dans assets/js/main.js).
- Pour le retirer des pages : EVENEMENT = None, puis
  python3 _build/mk_i18n.py en de es zh ja && python3 _build/build.py
"""
from html import escape

# Aucun événement en ce moment. Dernier exemple complet (réveillon 2026, avec ses traductions) :
# git show 1609874:_build/evenement.py
EVENEMENT = None

# Phrase française : (anglais, allemand, espagnol, chinois, japonais)
LANGUES = ('en', 'de', 'es', 'zh', 'ja')
TRADUCTIONS = {}

FLECHE = '<span class="btn__icon" aria-hidden="true"><svg viewBox="0 0 24 24"><path d="M5 12h14M13 6l6 6-6 6"/></svg></span>'


def _bouton(texte, href, classes, attrs):
    return (f'<a class="btn btn--primary magnetic {classes}" href="{href}" {attrs}>'
            f'<span class="btn__label roll"><span data-text="{texte}">{texte}</span></span>{FLECHE}</a>')


def _fin():
    return f'data-event data-event-fin="{EVENEMENT["date"][:10]}"'


def encart():
    """Encart au-dessus du titre de l'accueil."""
    if not EVENEMENT: return ''
    e = EVENEMENT
    return f'''<aside class="hero-event" {_fin()} aria-labelledby="hero-event-title" data-hero-fade>
        <span class="hero-event__media" aria-hidden="true"><svg viewBox="308 170 216 330"><use href="#sym-emblem"/></svg></span>
        <div class="hero-event__body">
          <p class="hero-event__tag">{e['surtitre']}</p>
          <h2 class="hero-event__title" id="hero-event-title">{e['titre']}</h2>
          <p class="hero-event__meta">{e['resume']}</p>
        </div>
        {_bouton('Voir le menu', '#reveillon', 'btn--sm hero-event__cta', 'data-cursor="Menu"')}
      </aside>'''


def section():
    """Menu complet, sous le bandeau défilant."""
    if not EVENEMENT: return ''
    e = EVENEMENT
    services = []
    for titre, plats in e['menu']:
        lignes = '<p class="reveillon__or">ou</p>'.join(f'<p class="reveillon__dish">{escape(p)}</p>' for p in plats)
        services.append(f'<li class="reveillon__course"><h3 class="reveillon__course-title">{titre}</h3>{lignes}</li>')
    return f'''<!-- ============ Événement à la une (voir _build/evenement.py) ============ -->
  <section class="reveillon section" id="reveillon" {_fin()} aria-labelledby="reveillon-title">
    <div class="container reveillon__grid">
      <div class="reveillon__intro">
        <p class="eyebrow" data-reveal>{e['surtitre']}</p>
        <h2 class="title-xl" id="reveillon-title" data-split>{e['titre']}</h2>
        <p class="reveillon__price" data-reveal><strong>{e['prix']}&nbsp;€</strong> <span class="reveillon__per">par personne</span></p>
        <p class="reveillon__when" data-reveal>{e['horaire']}</p>
        <div data-reveal>{_bouton('Réserver pour le 31', '#reserver', 'btn--lg', 'data-book="soir" data-cursor="Réserver"')}</div>
      </div>
      <ol class="reveillon__card" data-reveal>
        {''.join(services)}
      </ol>
    </div>
  </section>'''


def jsonld(site, restaurant_id):
    e = EVENEMENT
    plats = ' '.join(f"{t} : {' ou '.join(p)}." for t, p in e['menu'])
    return {
        '@type': 'Event', '@id': f'{site}/#evenement-{e["date"][:10]}',
        'name': e['nom'], 'description': plats, 'startDate': e['date'], 'endDate': e['fin'],
        'image': f'{site}/assets/img/og-slurp.jpg',
        'eventStatus': 'https://schema.org/EventScheduled',
        'eventAttendanceMode': 'https://schema.org/OfflineEventAttendanceMode',
        'location': {'@id': restaurant_id}, 'organizer': {'@id': restaurant_id},
        'offers': {'@type': 'Offer', 'price': e['prix'], 'priceCurrency': 'EUR', 'url': f'{site}/#reveillon'},
        'inLanguage': 'fr',
    }


def traductions(lang):
    if not EVENEMENT: return {}
    i = LANGUES.index(lang)
    return {fr: t[i] for fr, t in TRADUCTIONS.items()}
