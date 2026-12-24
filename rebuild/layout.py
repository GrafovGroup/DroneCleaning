from shared import ROOT, data, icon, arrow
import csv
from html import escape as esc
from urllib.parse import urlsplit

HOST='https://dronecleaning.ca'
with (ROOT/'seo/language-pairs.csv').open() as f:
    PAIRS={urlsplit(r['english']).path:urlsplit(r['french']).path for r in csv.DictReader(f)}
BACK={v:k for k,v in PAIRS.items()}
SERVICES=[data('services',lang) for lang in [False,True]]
INDUSTRIES=[data('industries',lang) for lang in [False,True]]
CITIES=[data('cities',lang) for lang in [False,True]]

def translate(fr):
    return lambda en,french: french if fr else en

def loc(path,fr):
    return PAIRS[path] if fr else path

def brand(fr):
    return f'<a class="brand" href="{loc("/",fr)}"><img alt="" width="44" height="40" src="/icon.svg"><span>DroneCleaning<b>.ca</b></span></a>'

def quote_link(fr):
    return loc('/get-a-quote',fr)

def cta(fr):
    return 'Soumission' if fr else 'Get a quote'

def header(path,fr):
    t=translate(fr)
    language=t('fr','en')
    def link(route,title):
        active=' aria-current="page"' if route==path else ''
        return f'<a href="{route}"{active}>{esc(title)}</a>'
    def dropdown(title,links):
        return f'<details class="nav-drop"><summary>{title}{icon("chevron")}</summary><div>{links}</div></details>'
    services=dropdown('Services',link(loc('/services',fr),t('All services','Tous les services'))+''.join(link(loc('/services',fr)+'/'+r['slug'],r['name']) for r in SERVICES[fr]))
    industries=dropdown(t('Industries','Secteurs'),link(loc('/industries',fr),t('All industries','Tous les secteurs'))+''.join(link(loc('/industries',fr)+'/'+r['slug'],r['name']) for r in INDUSTRIES[fr]))
    other=dropdown(t('Resources','Ressources'),''.join(link(loc(k,fr),title) for k,title in [
        ('/technology',t('How it works','Fonctionnement')),('/blog',t('Guides & articles','Guides et articles')),('/compliance',t('Safety & compliance','Sécurité et conformité')),('/operators',t('Find an operator','Trouver un pilote')),('/for-operators',t('For operators','Pour les pilotes'))]))
    paired=BACK[path] if fr else PAIRS[path]
    return f'''<a href="#main" class="skip">{t('Skip to content','Aller au contenu')}</a>
<header class="mast"><div class="wrap bar">
{brand(fr)}
<nav id="primary" aria-label="{t('Main','Navigation principale')}">{services}{industries}
{link(loc('/cities',fr),t('Locations','Villes'))}{link(loc('/cost-comparison',fr),t('Pricing','Tarifs'))}{other}
<a class="btn drawer-cta" href="{quote_link(fr)}">{cta(fr)} {arrow}</a></nav>
<div class="actions"><a data-language class="language" lang="{language}-CA" aria-label="{t('Français','English')}" href="{paired}">{icon('globe')}{language.upper()}</a>
<a class="btn top-cta" href="{quote_link(fr)}">{cta(fr)} {arrow}</a>
<button class="nav-toggle" aria-controls="primary" aria-expanded="false" aria-label="Menu">{icon('menu')}{icon('close')}</button></div></div></header>'''

def footer(fr):
    t=translate(fr)
    def link(path,text):
        return f'<a href="{loc(path,fr)}">{esc(text)}</a>'
    return f'''<footer class="foot"><div class="wrap">
<div class="foot-cols"><div>{brand(fr)}
<p>{t("Exterior cleaning by drone for Canadian properties.", "Nettoyage extérieur par drone pour les immeubles au Canada.")}<br><a href="mailto:info@dronerentals.ca">info@dronerentals.ca</a></p>
<a class="btn" href="{quote_link(fr)}">{cta(fr)} {arrow}</a></div>
<div><strong>{link('/services','Services')}</strong>{''.join(link('/services/'+s['slug'],SERVICES[fr][i]['name']) for i,s in enumerate(SERVICES[0]))}</div>
<div><strong>{link('/industries',t('Industries','Secteurs'))}</strong>{''.join(link('/industries/'+s['slug'],INDUSTRIES[fr][i]['name']) for i,s in enumerate(INDUSTRIES[0]))}</div>
<div><strong>{t('Explore','Explorer')}</strong>
{link('/cities',t('Service areas','Villes'))}{link('/cost-comparison',t('Cost comparison','Comparaison des coûts'))}
{link('/technology',t('Technology','Technologie'))}{link('/compliance',t('Safety & compliance','Sécurité et conformité'))}
{link('/blog',t('Guides & articles','Guides et articles'))}{link('/operators',t('Find an operator','Trouver un pilote'))}
{link('/for-operators',t('For operators','Pour les pilotes'))}</div></div>
<div class="foot-end"><span>© 2026 DroneCleaning.ca</span>
{link('/privacy',t('Privacy','Confidentialité'))}{link('/terms',t('Terms','Conditions'))}</div>
</div></footer>'''
