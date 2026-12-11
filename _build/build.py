import os as _os
HERE = _os.path.dirname(_os.path.abspath(__file__)) + '/'
ROOT = _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))) + '/'
import re,sys
S=ROOT
logo=open(HERE+'logo.svg').read()
paths=re.findall(r'<path[^>]*d="([^"]*)"',logo)
def sym(id,idx,vb):
    return f'<symbol id="{id}" viewBox="{vb}">'+''.join(f'<path d="{paths[i]}"/>' for i in idx)+'</symbol>'
drop='<symbol id="sym-drop" viewBox="80 258 168 308"><path d="'+open(HERE+'drop59.txt').read()+'"/></symbol>'
sprite=('<svg xmlns="http://www.w3.org/2000/svg" width="0" height="0" style="position:absolute" aria-hidden="true">'
  + sym('sym-wordmark',range(5),"234 480 364 130") + sym('sym-emblem',range(5,10),"308 170 216 330") + drop + '</svg>')
SITE='https://www.slurp-versailles.com'
s=open(S+'index.src.html').read().replace('{{SPRITE}}',sprite).replace('{{SITE}}',SITE)
# Contenu lisible sans JavaScript (moteurs de recherche, IA) : horaires, contacts, carte, FAQ, données structurées
sys.path.insert(0, HERE)
import data, faq
_tabs, _panels = data.carte_static()
# Événement à la une : sans EVENEMENT, le bloc est retiré de la page
if data.EVENEMENT:
    for k, v in {'{{EVENT_FIN}}': data.EVENEMENT['debut'][:10], '{{EVENT_ISO}}': data.EVENEMENT['debut'][:16],
                 '{{EVENT_URL}}': data.EVENEMENT['lien'].replace('&', '&amp;')}.items():
        s = s.replace(k, v)
else:
    s = re.sub(r'\s*<!-- ÉVÉNEMENT À LA UNE.*?</aside>', '', s, flags=re.S)
for k, v in {'{{HOURS}}': data.hours_li(), '{{CARTE_TABS}}': _tabs, '{{CARTE_PANELS}}': _panels,
             '{{FAQ}}': faq.html(faq.ACCUEIL), '{{MAPS}}': data.MAPS.replace('&', '&amp;'), '{{TEL}}': data.TEL,
             '{{TEL_HREF}}': data.TEL_HREF, '{{EMAIL}}': data.EMAIL, '{{INSTA}}': data.INSTA,
             '{{INSTA_ID}}': data.C['instagram'], '{{MAXPAX}}': str(data.CFG['reservation']['couvertsMax']),
             '{{JSONLD}}': data.jsonld(data.restaurant(['assets/img/slurp-salon-bar-960.jpg', 'assets/img/slurp-pancakes-cocoricain-960.jpg',
                                                         'assets/img/slurp-latte-douceur-960.jpg', 'assets/img/slurp-facade-rue-royale-700.jpg']),
                                       data.website(), data.faq(faq.items(faq.ACCUEIL)),
                                       *([data.event()] if data.EVENEMENT else []))}.items():
    s = s.replace(k, v)
assert '{{' not in s, re.findall(r'\{\{\w+\}\}', s)
# strip viewBox on outer svgs whose only child is a <use> of a symbol
s=re.sub(r'<svg([^>]*?) viewBox="[^"]*"([^>]*)>(<use href="#sym-)',r'<svg\1\2>\3',s)
open(S+'index.html','w').write(s)
# favicon
emb=''.join(f'<path d="{paths[i]}"/>' for i in range(5,10))
def icon(shape, h):
    # emblème crème centré, hauteur h sur 64, dans un rond (favicon) ou un carré plein (icônes d'appli)
    w=h*216/330
    bg='<circle cx="32" cy="32" r="32" fill="#ba6f46"/>' if shape=='circle' else '<rect width="64" height="64" fill="#ba6f46"/>'
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64">{bg}'
            f'<svg x="{(64-w)/2:.2f}" y="{(64-h)/2:.2f}" width="{w:.2f}" height="{h:.2f}" viewBox="308 170 216 330">'
            f'<g fill="#f1e7d8">{emb}</g></svg></svg>')
open(S+'assets/img/favicon.svg','w').write(icon('circle',50))
open(HERE+'icon-square.svg','w').write(icon('square',38))
print('ok', len(s))

import subprocess
subprocess.run(['python3',HERE+'pages.py',SITE],check=True)
subprocess.run(['python3',HERE+'seo_pages.py'],check=True)

# Google Tag Manager : en haut du <head> de chaque page, « refusé par défaut » tant que
# le visiteur n'a pas cliqué sur « Accepter » (choix lu dans localStorage, comme consent.js).
PAGES = ['index.html','mentions-legales.html','confidentialite.html','cgu.html','404.html',
         'brunch-versailles/index.html','carte/index.html']
GTM_IDS = ["GTM-57KJL8MS", "GTM-WJB7L4QG"]
GTM_HEAD = (
  '\n<!-- Google Tag Manager (Consent Mode v2 : mesure refusée par défaut) -->\n'
  '<script>window.dataLayer=window.dataLayer||[];function gtag(){dataLayer.push(arguments);}'
  '(function(){var ok=false;try{var c=JSON.parse(localStorage.getItem("slurp-consent")||"null");'
  'ok=!!(c&&c.v===2&&Date.now()-c.date<182*864e5&&c.stats);}catch(e){}'
  'gtag("consent","default",{analytics_storage:ok?"granted":"denied",ad_storage:"denied",ad_user_data:"denied",ad_personalization:"denied"});})();'
  'dataLayer.push({"gtm.start":new Date().getTime(),event:"gtm.js"});</script>\n'
  + ''.join(f'<script async src="https://www.googletagmanager.com/gtm.js?id={i}"></script>\n' for i in GTM_IDS)
  + '<!-- Fin Google Tag Manager -->'
)
for page in PAGES:
    t=open(S+page).read()
    assert t.count('<head>')==1 and 'googletagmanager' not in t, page
    m='<meta charset="utf-8">'
    t=t.replace(m,m+GTM_HEAD,1) if m in t else t.replace('<head>','<head>'+GTM_HEAD,1)
    open(S+page,'w').write(t)
print('gtm ok')

# Numéros de version (?v=) sur les CSS/JS du site, pour que chaque mise en ligne soit prise tout de suite
import hashlib, glob, os
def ver(rel):
    files=[S+rel]+(sorted(glob.glob(S+'assets/i18n/*.js')) if rel.endswith('i18n.js') else [])
    h=hashlib.md5()
    for f in files: h.update(open(f,'rb').read())
    return h.hexdigest()[:8]
pat=re.compile(r'((?:src|href)="[^"]*?)(assets/(?:js|css|data)/[\w.-]+\.(?:js|css))"')
for page in PAGES:
    t=open(S+page).read()
    t=pat.sub(lambda m: f'{m.group(1)}{m.group(2)}?v={ver(m.group(2))}"', t)
    open(S+page,'w').write(t)
print('versions ok')

# Page anglaise /en : l'accueil traduit, écrit dans le HTML (voir mk_en.mjs)
import subprocess
r = subprocess.run(['node', HERE + 'mk_en.mjs', data.SITE, data.hours_li('en')], capture_output=True, text=True)
if r.returncode == 0: print(r.stdout.strip())
else: print('ATTENTION : page anglaise en/index.html non régénérée (Node + Playwright requis).', r.stderr.strip()[-300:])
