"""Questions fréquentes : affichées sur l'accueil et la page brunch, en HTML visible.
Pas de balisage FAQPage : Google n'affiche plus de FAQ enrichies (mai 2026) ; seule la qualité des réponses compte. Réponses factuelles uniquement : chaque fait vient
de config.js, carte.js ou d'une information confirmée par Slurp.
Pour traduire une question ou une réponse modifiée, mettez à jour _build/tr/*.txt (voir LISEZMOI)."""
from html import escape

import data


def _h(hhmm):
    h, m = hhmm.split(':')
    return f'{int(h)}h' + (m if m != '00' else '')


def _hours_sentence():
    """« du mardi au vendredi de 8h30 à 23h, le samedi de 9h30 à 23h… », depuis config.js."""
    parts, closed = [], []
    for g in data.hour_groups('fr'):
        days = [data.JOURS['fr'][d] for d in g['days']]
        if g['closed']:
            closed += days
            continue
        h = data.CFG['horaires'][str(g['days'][0])]
        when = f'du {days[0]} au {days[-1]}' if len(days) > 1 else f'le {days[0]}'
        parts.append(f"{when} de {_h(h['ouverture'])} à {_h(h['fermeture'])}")
    s = ', '.join(parts[:-1]) + ' et ' + parts[-1] if len(parts) > 1 else parts[0]
    s = s[0].upper() + s[1:]
    return f"Slurp est ouvert {s[0].lower() + s[1:]}" + (f" ; fermé le {' et le '.join(closed)}." if closed else '.')


TEL = data.TEL

QA = {
    'ou': ("Où prendre un brunch à Versailles ?",
           "Chez Slurp, au 31 rue Royale, dans le quartier Saint-Louis : un brunch fait maison, salé et sucré, "
           "servi du mardi au dimanche de 10h à 14h, avec des cafés de spécialité et des produits de saison."),
    'adresse': ("Où se trouve Slurp ?",
                "Au 31 rue Royale, 78000 Versailles, dans le quartier Saint-Louis, à quelques minutes à pied du château de Versailles."),
    'horaires': ("Quels sont les horaires du brunch ?",
                 "Le brunch est servi de 10h à 14h, du mardi au dimanche. " + _hours_sentence()),
    'manger': ("Que peut-on manger chez Slurp ?",
               "Au brunch, des assiettes faites maison, salées ou sucrées : toast Burratissima, gaufres, pancakes, dahl en velouté, "
               "brioche perdue, granola maison. Toute la journée, des douceurs maison avec votre café. Le soir, du mardi au samedi "
               "de 18h30 à 22h, des tapas à partager : planche Slurp, camembert rôti, trio de dips."),
    'cafe': ("Slurp propose-t-il du café de spécialité ?",
             "Oui. Nos cafés sont torréfiés par Lomi : espresso, filtre, flat white, latte, matcha latte… Lait de vache ou d'avoine "
             "inclus, et tous nos lattes existent en glacé. Le coffee shop sert jusqu'à 17h du mardi au samedi, 15h le dimanche."),
    'reserver': ("Peut-on réserver une table ?",
                 f"Oui, pour le brunch et pour le soir : en ligne sur ce site ou par téléphone au {TEL}. "
                 "Pour un café, passez quand vous voulez, sans réservation."),
    'privatiser': ("Peut-on privatiser Slurp pour un événement ?",
                   "Oui, jusqu'à 25 personnes : anniversaire, fête entre amis ou événement professionnel. Envoyez votre demande "
                   "depuis la rubrique Privatisation : nous répondons sous 48 h avec une proposition sur mesure."),
    'vege': ("Slurp propose-t-il des options végétariennes ?",
             "Oui, la cuisine est majoritairement végétale. Au brunch, le toast Burratissima est végétarien ; le dahl en velouté "
             "et le pudding Chia'o Bella sont vegan et sans gluten. Le lait d'avoine est inclus pour tous les cafés."),
    'dejeuner': ("Peut-on déjeuner chez Slurp ?",
                 "Oui : le midi, c'est l'heure du brunch, servi de 10h à 14h du mardi au dimanche. Côté salé, le toast "
                 "Burratissima, la gaufre des Mer'veilles, les pancakes Cocoricain ou le dahl en velouté ; côté sucré, pancakes, "
                 "gaufres, brioche perdue ou muesli maison."),
    'vins': ("Slurp propose-t-il des vins naturels ?",
             "Oui. La carte propose une sélection de vins naturels au verre et à la bouteille : blancs, rouges, rosé, pétillant "
             "et macération, de domaines comme Brazilier (Loire), Les Cortis (Savoie) ou Chemin de l'Arkose (Auvergne). "
             "La cave compte plus de 50 références à la bouteille. Le soir, du mardi au samedi de 18h30 à 22h, "
             "on les accompagne de tapas à partager."),
    'horaires_slurp': ("Quels sont les horaires de Slurp ?",
                       _hours_sentence() + " Le brunch est servi de 10h à 14h du mardi au dimanche, le coffee shop sert "
                       "jusqu'à 17h du mardi au samedi et 15h le dimanche, et les tapas de 18h30 à 22h du mardi au samedi."),
    'contact': ("Comment contacter Slurp ?",
                f"Par téléphone au {TEL}, par e-mail à {data.EMAIL} ou sur Instagram (@{data.C['instagram']}). "
                "Pour réserver une table, utilisez la réservation en ligne du site ; pour un groupe ou un événement, "
                "la demande de privatisation."),
}
ACCUEIL = ['ou', 'adresse', 'horaires', 'manger', 'cafe', 'reserver', 'privatiser', 'vege']
# Page brunch : les 8 questions demandées par Slurp
BRUNCH = ['ou', 'adresse', 'manger', 'cafe', 'dejeuner', 'vins', 'horaires_slurp', 'contact']


def items(keys):
    return [QA[k] for k in keys]


def html(keys):
    """Accordéons <details> ouverts par défaut (réponses visibles d'emblée) : lisibles sans JavaScript, au clavier et par les robots."""
    return '\n'.join(
        f'<details class="faq__item" open><summary class="faq__q">{escape(q, quote=False)}</summary>'
        f'<p class="faq__a">{escape(a, quote=False)}</p></details>' for q, a in items(keys))
