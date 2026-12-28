"""Événement à la une de l'accueil : encart au-dessus du titre, section détaillée sous le bandeau
défilant, données Google (Event) et traductions. Tout est dans ce fichier.

- Le tout disparaît seul le lendemain de la date (renderEvent dans assets/js/main.js).
- Pour le retirer des pages : EVENEMENT = None, puis
  python3 _build/mk_i18n.py en de es zh ja && python3 _build/build.py
"""
from html import escape

EVENEMENT = {
    'date': '2026-12-31T19:00:00+01:00',
    'fin': '2027-01-01T01:00:00+01:00',
    'horaire': "Dès 19h · ouvert jusqu'à 1h00",
    'nom': 'Menu du Réveillon chez Slurp',
    'page': '/nouvel-an-versailles-reservation',  # page dédiée (textes dans _build/seo_pages.py)
    'zenchef_offre': 151719,  # offre « 31 Décembre » créée dans Zenchef (paramètre shxpid)
    'lien': 'Nouvel An à Versailles',  # texte du lien vers cette page, dans le pied de page
    'prix': '59',
    'titre': 'Menu du <em>Réveillon</em>',
    'surtitre': '31 décembre 2026 · Soirée du Nouvel An',
    'resume': 'Dès 19h · menu et coupe de champagne<br>59&nbsp;€ par personne',
    'menu': [
        ('Mise en bouche', ['Profiterole au comté, crème délicate à la truffe']),
        ('Entrée', ['Crème de basilic, tartare de haricots rouges et tomates, feta et sésame torréfié']),
        ('Plats au choix', ['Risotto aux petits pois et à la menthe, parmesan, oignons croustillants et œuf mollet',
                            'Pavé de saumon, sauce champagne, légumes fondants et écrasé de pommes de terre']),
        ('Dessert', ['Sablé cacao, poires confites, chantilly à la fève tonka et poire pochée']),
        ('Pour célébrer la nouvelle année', ['Une coupe de champagne pour accueillir 2027']),
    ],
}

# Phrase française : (anglais, allemand, espagnol, chinois, japonais)
LANGUES = ('en', 'de', 'es', 'zh', 'ja')
TRADUCTIONS = {
    'Menu du <em>Réveillon</em>': (
        "New Year's Eve <em>menu</em>", '<em>Silvestermenü</em>', 'Menú de <em>Nochevieja</em>', '<em>跨年夜</em>套餐', '<em>大晦日</em>メニュー'),
    '31 décembre 2026 · Soirée du Nouvel An': (
        "31 December 2026 · New Year's Eve", '31. Dezember 2026 · Silvesterabend', '31 de diciembre de 2026 · Nochevieja',
        '2026年12月31日 · 跨年夜', '2026年12月31日 · 年越しの夜'),
    'Dès 19h · menu et coupe de champagne<br>59&nbsp;€ par personne': (
        'From 7pm · menu and a glass of champagne<br>€59 per person', 'Ab 19 Uhr · Menü und ein Glas Champagner<br>59&nbsp;€ pro Person',
        'Desde las 19:00 · menú y copa de champán<br>59&nbsp;€ por persona', '19:00 起 · 套餐含一杯香槟<br>每位 59 欧元', '19時から · シャンパン1杯付きのコース<br>お一人様59ユーロ'),
    "Dès 19h · ouvert jusqu'à 1h00": (
        'From 7pm · open until 1am', 'Ab 19 Uhr · bis 1 Uhr geöffnet', 'Desde las 19:00 · abierto hasta la 1:00',
        '19:00 起 · 营业至次日 1:00', '19時から · 翌1時まで営業'),
    'Voir le menu': ('See the menu', 'Menü ansehen', 'Ver el menú', '查看菜单', 'メニューを見る'),
    'Menu': ('Menu', 'Menü', 'Menú', '菜单', 'メニュー'),
    'par personne': ('per person', 'pro Person', 'por persona', '每位', 'お一人様'),
    'Réserver pour le 31': ('Book for the 31st', 'Für den 31. reservieren', 'Reservar para el 31', '预订31日晚餐', '31日の席を予約'),
    'ou': ('or', 'oder', 'o', '或', 'または'),
    'Mise en bouche': ('Amuse-bouche', 'Amuse-Bouche', 'Aperitivo', '餐前小点', 'アミューズ'),
    'Entrée': ('Starter', 'Vorspeise', 'Entrante', '前菜', '前菜'),
    'Plats au choix': ('Choice of main course', 'Hauptgang nach Wahl', 'Plato principal a elegir', '主菜（任选其一）', 'メイン（1品お選びください）'),
    'Dessert': ('Dessert', 'Dessert', 'Postre', '甜点', 'デザート'),
    'Pour célébrer la nouvelle année': (
        'To celebrate the New Year', 'Zum Anstoßen auf das neue Jahr', 'Para celebrar el Año Nuevo', '欢庆新年', '新年を祝って'),
    'Profiterole au comté, crème délicate à la truffe': (
        'Comté cheese profiterole, delicate truffle cream', 'Windbeutel mit Comté, feine Trüffelcreme',
        'Profiterol de queso comté, delicada crema de trufa', '孔泰奶酪泡芙，细腻松露奶油', 'コンテチーズのプロフィトロール、トリュフの繊細なクリーム'),
    'Crème de basilic, tartare de haricots rouges et tomates, feta et sésame torréfié': (
        'Basil cream, red kidney bean and tomato tartare, feta and toasted sesame',
        'Basilikumcreme, Tatar von Kidneybohnen und Tomaten, Feta und gerösteter Sesam',
        'Crema de albahaca, tartar de alubias rojas y tomate, feta y sésamo tostado',
        '罗勒奶油，红腰豆番茄塔塔，菲达奶酪与烤芝麻', 'バジルクリーム、赤いんげん豆とトマトのタルタル、フェタチーズと煎りごま'),
    'Risotto aux petits pois et à la menthe, parmesan, oignons croustillants et œuf mollet': (
        'Pea and mint risotto, parmesan, crispy onions and soft-boiled egg',
        'Risotto mit Erbsen und Minze, Parmesan, Röstzwiebeln und wachsweichem Ei',
        'Risotto de guisantes y menta, parmesano, cebolla crujiente y huevo mollet',
        '豌豆薄荷烩饭，帕玛森奶酪，香脆洋葱与溏心蛋', 'グリーンピースとミントのリゾット、パルメザン、フライドオニオンと半熟卵'),
    'Pavé de saumon, sauce champagne, légumes fondants et écrasé de pommes de terre': (
        'Salmon fillet, champagne sauce, meltingly tender vegetables and crushed potatoes',
        'Lachsfilet, Champagnersauce, zart geschmortes Gemüse und Kartoffelstampf',
        'Lomo de salmón, salsa de champán, verduras melosas y patatas machacadas',
        '三文鱼排，香槟酱汁，软嫩时蔬与碾压土豆', 'サーモンのパヴェ、シャンパンソース、柔らかく煮た野菜とつぶしじゃがいも'),
    'Sablé cacao, poires confites, chantilly à la fève tonka et poire pochée': (
        'Cocoa shortbread, candied pears, tonka bean whipped cream and poached pear',
        'Kakao-Sablé, kandierte Birnen, Tonkabohnen-Schlagsahne und pochierte Birne',
        'Sablé de cacao, peras confitadas, chantilly de haba tonka y pera escalfada',
        '可可沙布列酥饼，糖渍梨，零陵香豆香缇奶油与水煮梨', 'カカオのサブレ、洋梨のコンフィ、トンカ豆のシャンティイと洋梨のポシェ'),
    'Une coupe de champagne pour accueillir 2027': (
        'A glass of champagne to welcome 2027', 'Ein Glas Champagner zur Begrüßung von 2027',
        'Una copa de champán para dar la bienvenida a 2027', '一杯香槟，喜迎2027年', '2027年を迎えるシャンパンを1杯'),
}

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
        <p class="reveillon__more only-fr"><a class="link-underline" href="{e['page']}">Nouvel An à Versailles&nbsp;: menu, réservation et infos pratiques</a></p>
      </div>
      <ol class="reveillon__card" data-reveal>
        {''.join(services)}
      </ol>
    </div>
  </section>'''


def lien_pied():
    """Lien vers la page dédiée, dans le pied de page (page en français uniquement)."""
    if not EVENEMENT: return ''
    return f'<a class="link-underline only-fr" {_fin()} href="{EVENEMENT["page"]}">{EVENEMENT["lien"]}</a>'


def jsonld(site, restaurant_id):
    e = EVENEMENT
    plats = ' '.join(f"{t} : {' ou '.join(p)}." for t, p in e['menu'])
    return {
        '@type': 'Event', '@id': f'{site}/#evenement-{e["date"][:10]}',
        'name': e['nom'], 'description': plats, 'url': site + e['page'], 'startDate': e['date'], 'endDate': e['fin'],
        'image': f'{site}/assets/img/og-slurp.jpg',
        'eventStatus': 'https://schema.org/EventScheduled',
        'eventAttendanceMode': 'https://schema.org/OfflineEventAttendanceMode',
        'location': {'@id': restaurant_id}, 'organizer': {'@id': restaurant_id},
        'offers': {'@type': 'Offer', 'price': e['prix'], 'priceCurrency': 'EUR', 'url': site + e['page']},
        'inLanguage': 'fr',
    }


def traductions(lang):
    if not EVENEMENT: return {}
    i = LANGUES.index(lang)
    return {fr: t[i] for fr, t in TRADUCTIONS.items()}
