import os as _os
HERE = _os.path.dirname(_os.path.abspath(__file__)) + '/'
ROOT = _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))) + '/'
import json, re, sys
sys.path.insert(0, HERE)
import evenement
keys = json.load(open(HERE+'keys.json', encoding='utf-8'))
keys.append({'sec': 'js', 'k': 'Événement professionnel'})
EXTRA = ["Informations légales", "Confidentialité", "CGU", "Gestion des cookies", "Cookies", "Un cookie ?",
 "Avec votre accord, nous mesurons la fréquentation du site (Google Tag Manager) et affichons la carte Google Maps. Ces deux services déposent des cookies. Aucune publicité ici.",
 "En savoir plus", "Refuser", "Accepter", "La carte Google Maps est masquée tant que vous n'avez pas accepté ses cookies.",
 "Afficher la carte", "Cette page est disponible en français uniquement.", "Politique de confidentialité",
 "Conditions générales d'utilisation", "Politique de confidentialité · Slurp Versailles", "Conditions générales d'utilisation · Slurp Versailles",
 "Page introuvable · Slurp Versailles", "Erreur 404", "Oups, cette page <em>s'est évaporée</em>",
 "Comme un bon café, elle a été bue jusqu'à la dernière goutte. Revenez à l'accueil pour découvrir la carte ou réserver une table.",
 "Retour à l'accueil", "Voir la carte", "Slurp, accueil",
 "Réservations bientôt ouvertes",
 "Les réservations en ligne ouvrent le {date}. D'ici là, une question ? Appelez-nous au {tel}.",
 "Ouverture le {date} dès {h}", "Fermé pour le moment",
 "Nous ouvrons le {date} : première journée dès {h}. D'ici là, le lieu est fermé."]
for k in EXTRA: keys.append({'sec': 'extra', 'k': k})
for k in json.load(open(HERE+'keys_seo.json', encoding='utf-8')): keys.append({'sec': 'seo', 'k': k})
SKIP = {1, 3, 4, 7, 114, 134, 145}
NAMES = {'en': 'anglais', 'de': 'allemand', 'es': 'espagnol', 'zh': 'chinois (simplifié)', 'ja': 'japonais'}
SECT = {'seo': 'Pages Brunch et Carte, FAQ', 'extra': 'Cookies, pages légales et page 404', 'page': 'Textes des pages (accueil et mentions légales)', 'carte': 'La carte', 'js': 'Messages affichés par le site (horaires, réservation, e-mails)'}
tagre = re.compile(r'<(/?)(\w+)')
phre = re.compile(r'\{(\w+)\}')
ok = True
for lang in sys.argv[1:]:
    tr = {}
    for line in open(f'{HERE}tr/{lang}.txt', encoding='utf-8'):
        line = line.rstrip('\n')
        if not line.strip(): continue
        n, v = line.split('|', 1)
        n = int(n)
        assert n not in tr, (lang, n)
        tr[n] = v.replace('\\n', '\n')
    out = [f'/* ==========================================================================\n   SLURP — Traduction : {NAMES[lang]}\n'
           '   Chaque ligne : "phrase française": "traduction",\n'
           '   Ne modifiez que le texte de droite. Gardez les balises (<em>, <br>, <span…>)\n'
           '   et les repères entre accolades ({h}, {n}, {date}…), remplacés automatiquement.\n'
           '   Une phrase absente ou supprimée s\'affiche en français.\n'
           '   ========================================================================== */\n',
           'window.SLURP_I18N = window.SLURP_I18N || {};\n', f'window.SLURP_I18N.{lang} = {{\n']
    sec = None
    missing = []
    for i, k in enumerate(keys):
        if i in SKIP: continue
        if i not in tr:
            missing.append(i); continue
        v = tr[i]
        fr = k['k']
        if sorted(phre.findall(fr)) != sorted(phre.findall(v)):
            print(lang, i, 'PLACEHOLDER', fr, '=>', v); ok = False
        if sorted(tagre.findall(fr)) != sorted(tagre.findall(v)):
            print(lang, i, 'TAGS', fr, '=>', v); ok = False
        if k['sec'] != sec:
            sec = k['sec']; out.append(f'\n  /* ---------- {SECT[sec]} ---------- */\n')
        out.append(f'  {json.dumps(fr, ensure_ascii=False)}: {json.dumps(v, ensure_ascii=False)},\n')
    ev = evenement.traductions(lang)
    if ev: out.append('\n  /* ---------- Événement à la une (accueil), voir _build/evenement.py ---------- */\n')
    for fr, v in ev.items():
        if sorted(tagre.findall(fr)) != sorted(tagre.findall(v)):
            print(lang, 'TAGS', fr, '=>', v); ok = False
        out.append(f'  {json.dumps(fr, ensure_ascii=False)}: {json.dumps(v, ensure_ascii=False)},\n')
    out.append('};\n')
    extra = set(tr) - set(range(len(keys)))
    if extra: print(lang, 'EXTRA', extra); ok = False
    print(lang, 'entries', len(tr), 'missing', missing)
    open(f'{ROOT}assets/i18n/{lang}.js', 'w', encoding='utf-8').write(''.join(out))
print('OK' if ok else 'PROBLEMS')
