"""Lit les réglages du site (assets/js/config.js) et la carte (assets/data/carte.js)
pour les écrire directement dans le HTML généré : horaires, contacts, carte, données structurées.

Ainsi les moteurs de recherche et les IA qui ne lisent pas le JavaScript voient les mêmes
informations que les visiteurs, et il reste une seule source à modifier (config.js et carte.js).
Nécessite Node.js (pour lire les fichiers .js tels quels)."""
import json
import os
import subprocess
from html import escape

HERE = os.path.dirname(os.path.abspath(__file__)) + '/'
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/'
SITE = 'https://www.slurp-versailles.com'

_JS = ("global.window={};require(process.argv[1]);require(process.argv[2]);"
       "process.stdout.write(JSON.stringify({c:window.SLURP_CONFIG,m:window.SLURP_CARTE}))")
_out = subprocess.run(['node', '-e', _JS, ROOT + 'assets/js/config.js', ROOT + 'assets/data/carte.js'],
                      check=True, capture_output=True, text=True).stdout
_d = json.loads(_out)
CFG, CARTE = _d['c'], _d['m']
C = CFG['contact']
TEL = C['telephones'][0]
TEL_HREF = 'tel:+33' + TEL.replace(' ', '')[1:]
TEL_INTL = '+33' + TEL.replace(' ', '')[1:]
EMAIL = C['email']
INSTA = f"https://www.instagram.com/{C['instagram']}/"
MAPS = C['mapsLien']
ZENCHEF = f"https://bookings.zenchef.com/results?rid={CFG['reservation']['zenchefRid']}&lang=fr"
GEO = (48.798586, 2.129387)  # relevé sur Google Maps (fiche Slurp), 8 décembre 2026

JOURS = {'fr': ['dimanche', 'lundi', 'mardi', 'mercredi', 'jeudi', 'vendredi', 'samedi'],
         'en': ['Sunday', 'Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday']}
FERME = {'fr': 'Fermé', 'en': 'Closed'}
SCHEMA_DAYS = ['Sunday', 'Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday']


def fmt_h(hhmm, lang='fr'):
    return hhmm.replace(':', 'h') if lang == 'fr' else hhmm.lstrip('0')


def hour_groups(lang='fr'):
    """Jours consécutifs aux horaires identiques, du lundi au dimanche (comme main.js)."""
    groups = []
    for d in [1, 2, 3, 4, 5, 6, 0]:
        h = CFG['horaires'].get(str(d))
        label = f"{fmt_h(h['ouverture'], lang)} – {fmt_h(h['fermeture'], lang)}" if h else FERME[lang]
        if groups and groups[-1]['l'] == label:
            groups[-1]['days'].append(d)
        else:
            groups.append({'l': label, 'days': [d], 'closed': not h})
    return groups


def hours_li(lang='fr'):
    """<li> des horaires, identiques à ceux que main.js affiche (il les remplace ensuite)."""
    out = []
    for g in hour_groups(lang):
        first, last = JOURS[lang][g['days'][0]], JOURS[lang][g['days'][-1]]
        name = f'{first} → {last}' if len(g['days']) > 1 else first
        cls = ' class="is-closed"' if g['closed'] else ''
        out.append(f'<li{cls}><span>{name[0].upper() + name[1:]}</span><span>{g["l"]}</span></li>')
    return ''.join(out)


def price(p):
    p = str(p)
    return p.replace(' €', '&nbsp;€') if '€' in p else p + '&nbsp;€'


def carte_static(ids=None, tabs=True):
    """Onglets et panneaux de la carte en HTML (même structure que main.js).
    Sans JavaScript, tous les panneaux restent visibles ; main.js les remplace au chargement."""
    cats = [c for c in CARTE if ids is None or c['id'] in ids]
    t = ''.join(
        f'<button class="tab" type="button" id="tab-{c["id"]}" role="tab" aria-controls="panel-{c["id"]}" '
        f'aria-selected="{"true" if i == 0 else "false"}" tabindex="{0 if i == 0 else -1}" data-tab="{c["id"]}">{escape(c["titre"])}</button>'
        for i, c in enumerate(cats)) if tabs else ''
    panels = []
    for c in cats:
        groups = []
        for g in c['groupes']:
            dishes = []
            for p in g['plats']:
                compact = '' if (p.get('desc') or p.get('tags')) else ' dish--compact'
                desc = f'<p class="dish__desc">{escape(p["desc"])}</p>' if p.get('desc') else ''
                tags = (f'<div class="dish__tags">' + ''.join(f'<span class="tag">{escape(x)}</span>' for x in p['tags']) + '</div>') if p.get('tags') else ''
                dishes.append(f'<article class="dish{compact}"><h4 class="dish__name">{escape(p["nom"])}</h4>'
                              f'<span class="dish__price">{price(p["prix"])}</span>{desc}{tags}</article>')
            note = f'<p class="carte__group-note">{escape(g["note"])}</p>' if g.get('note') else ''
            groups.append(f'<div class="carte__group"><h3 class="carte__group-title">{escape(g["titre"])}</h3>{"".join(dishes)}{note}</div>')
        cnote = f'<p class="carte__note">{escape(c["note"])}</p>' if c.get('note') else ''
        panels.append(f'<div class="carte__panel{" carte__panel--compact" if c.get("compact") else ""}" id="panel-{c["id"]}" '
                      f'role="tabpanel" aria-labelledby="tab-{c["id"]}">{cnote}<div class="carte__groups">{"".join(groups)}</div></div>')
    return t, ''.join(panels)


# ---------------------------------------------------------------- Données structurées (schema.org)
RID = f'{SITE}/#restaurant'


def opening_hours():
    spec = {}
    for d, h in CFG['horaires'].items():
        if h:
            spec.setdefault((h['ouverture'], h['fermeture']), []).append(SCHEMA_DAYS[int(d)])
    order = {n: i for i, n in enumerate(['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday'])}
    return [{'@type': 'OpeningHoursSpecification', 'dayOfWeek': sorted(days, key=order.get), 'opens': o, 'closes': f}
            for (o, f), days in sorted(spec.items(), key=lambda kv: min(order[x] for x in kv[1]))]


def restaurant(photos=()):
    return {
        '@type': 'Restaurant', '@id': RID,
        'name': 'Slurp',
        'alternateName': 'Slurp Versailles',
        'description': ("Coffee shop, brunch et bar à vins naturels au 31 rue Royale, dans le quartier Saint-Louis à Versailles : "
                        "brunch maison du mardi au dimanche de 10h à 14h, café de spécialité torréfié par Lomi, "
                        "cuisine de saison majoritairement végétale, vins naturels et tapas le soir."),
        'url': f'{SITE}/',
        'logo': f'{SITE}/assets/img/icon-512.png',
        'image': [f'{SITE}/{p}' for p in photos] or [f'{SITE}/assets/img/og-slurp.jpg'],
        'telephone': TEL_INTL,
        'email': EMAIL,
        'address': {'@type': 'PostalAddress', 'streetAddress': '31 rue Royale', 'postalCode': '78000',
                    'addressLocality': 'Versailles', 'addressRegion': 'Île-de-France', 'addressCountry': 'FR'},
        'geo': {'@type': 'GeoCoordinates', 'latitude': GEO[0], 'longitude': GEO[1]},
        'hasMap': MAPS,
        'openingHoursSpecification': opening_hours(),
        'servesCuisine': ['Brunch', 'Café de spécialité', 'Cuisine de saison', 'Cuisine végétarienne', 'Vins naturels', 'Tapas'],
        'hasMenu': f'{SITE}/carte',
        'acceptsReservations': ZENCHEF,
        'potentialAction': {'@type': 'ReserveAction',
                            'target': {'@type': 'EntryPoint', 'urlTemplate': ZENCHEF,
                                       'actionPlatform': ['http://schema.org/DesktopWebPlatform', 'http://schema.org/MobileWebPlatform']},
                            'result': {'@type': 'FoodEstablishmentReservation', 'name': 'Réserver une table chez Slurp'}},
        'sameAs': [INSTA],
    }


# Événement à la une de l'accueil (bloc au-dessus du titre, dans index.src.html).
# Sert aussi aux données Google (Event). Mettez EVENEMENT = None quand il n'y a plus d'événement.
EVENEMENT = {
    'nom': 'Soirée dégustation de champagne chez Slurp',
    'description': ("Trois champagnes de caractère (Perle Rare de Didier Langry, BD3C et BDM de Bourgeois-Diaz) "
                    "en accords avec des petites bouchées, un verre de votre champagne préféré offert "
                    "et -10 % sur les bouteilles à emporter. Sur réservation uniquement, places limitées."),
    'debut': '2026-12-16T19:00:00+01:00',
    'prix': '30',
    'photo': 'assets/img/slurp-degustation-champagne-1200.jpg',
    'lien': 'https://bookings.zenchef.com/results?rid=rpid_39W1JW80&pid=1001&shxpid=150257',
}


def event():
    e = EVENEMENT
    return {
        '@type': 'Event', '@id': f'{SITE}/#evenement-{e["debut"][:10]}',
        'name': e['nom'], 'description': e['description'],
        'startDate': e['debut'], 'image': f'{SITE}/{e["photo"]}',
        'eventStatus': 'https://schema.org/EventScheduled',
        'eventAttendanceMode': 'https://schema.org/OfflineEventAttendanceMode',
        'location': {'@id': RID}, 'organizer': {'@id': RID},
        'offers': {'@type': 'Offer', 'price': e['prix'], 'priceCurrency': 'EUR', 'url': e['lien'],
                   'availability': 'https://schema.org/LimitedAvailability'},
        'inLanguage': 'fr',
    }


def website():
    return {'@type': 'WebSite', '@id': f'{SITE}/#website', 'url': f'{SITE}/', 'name': 'Slurp Versailles',
            'inLanguage': ['fr', 'en'], 'publisher': {'@id': RID}}


def breadcrumb(items):
    return {'@type': 'BreadcrumbList', 'itemListElement': [
        {'@type': 'ListItem', 'position': i + 1, 'name': n, 'item': u} for i, (n, u) in enumerate(items)]}


def faq(qas):
    return {'@type': 'FAQPage', 'mainEntity': [
        {'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a in qas]}


DIET = {'végétarien': 'https://schema.org/VegetarianDiet', 'vegan': 'https://schema.org/VeganDiet',
        'sans gluten': 'https://schema.org/GlutenFreeDiet'}


def menu():
    def num(p):
        return str(p).replace('€', '').strip().replace(',', '.')
    sections = []
    for c in CARTE:
        subs = []
        for g in c['groupes']:
            items = []
            for p in g['plats']:
                it = {'@type': 'MenuItem', 'name': p['nom'].lstrip('+ ')}
                if p.get('desc'):
                    it['description'] = p['desc']
                parts = [num(x) for x in str(p['prix']).split('/')]
                if all(x.replace('.', '', 1).isdigit() for x in parts):
                    if len(parts) == 2:  # vins : prix au verre / à la bouteille
                        it['offers'] = [{'@type': 'Offer', 'name': n, 'price': v, 'priceCurrency': 'EUR'}
                                        for n, v in zip(['Au verre', 'La bouteille'], parts)]
                    else:
                        it['offers'] = {'@type': 'Offer', 'price': parts[0], 'priceCurrency': 'EUR'}
                diets = [DIET[t] for t in p.get('tags', []) if t in DIET]
                if diets:
                    it['suitableForDiet'] = diets
                items.append(it)
            subs.append({'@type': 'MenuSection', 'name': g['titre'], 'hasMenuItem': items})
        sec = {'@type': 'MenuSection', 'name': c['titre'], 'hasMenuSection': subs}
        if c.get('note'):
            sec['description'] = c['note']
        sections.append(sec)
    return {'@type': 'Menu', '@id': f'{SITE}/carte#menu', 'name': 'La carte de Slurp', 'url': f'{SITE}/carte',
            'inLanguage': 'fr', 'hasMenuSection': sections}


def jsonld(*nodes):
    g = {'@context': 'https://schema.org', '@graph': list(nodes)}
    return ('<script type="application/ld+json">\n' + json.dumps(g, ensure_ascii=False, indent=1)
            .replace('</', '<\\/') + '\n</script>')
