"""Templates for the main visitor journeys."""
import json
from html import escape
from shared import ROOT, icon, arrow, service_image
from layout import translate, loc, SERVICES, CITIES, quote_link

LEAF='<svg width="21" height="21" viewBox="0 0 32 32" fill="currentColor" aria-hidden="true"><path d="M16 1l3.2 6 3.4-1.8-1.9 10.2 5-5.3 1.1 2.7 4.7-.9-1.6 5.2 2 1-8.3 6.4 1 2.7-7.9-1.1.4 5.3h-2.2l.4-5.3-7.9 1.1 1-2.7L.1 18l2-1-1.6-5.2 4.7.9 1.1-2.7 5 5.3L9.4 5.2l3.4 1.8z"/></svg>'

def questions(fr):
    return json.loads((ROOT/'rebuild/questions.json').read_text())['fr' if fr else 'en']

def hero(fr):
    t=translate(fr)
    images=['hero','solar','facade']
    captions=t(['Window cleaning','Solar panel cleaning','Facade cleaning'],['Lavage de vitres','Panneaux solaires','Nettoyage de façades'])
    alts=t(['A drone sprays a glass tower high above the Toronto skyline','A cleaning drone rinses rows of solar panels','A drone sprays the pale facade of a modern building'],
    ['Un drone lave les vitres d’une tour au-dessus de Toronto','Un drone rince des rangées de panneaux solaires','Un drone lave la façade claire d’un immeuble moderne'])
    slides=''.join(f'''<img class="slide{' show' if not i else ''}" {'fetchpriority="high"' if not i else 'fetchpriority="low" aria-hidden="true"'}
        src="/media/{name}.webp" srcset="/media/{name}-sm.webp 820w, /media/{name}.webp {1903 if not i else 1536}w" sizes="(min-width:761px) 110vw, 150vw"
        alt="{alts[i]}" data-caption="{captions[i]}" data-target="{loc('/services/'+SERVICES[0][i]['slug'],fr)}">''' for i,name in enumerate(images))
    return f'''<section class="hero" aria-labelledby="hero-title">
<div class="hero-photo">{slides}</div>
<div class="wrap hero-inner">
<div class="intro">
<div class="kicker">{LEAF} {t('Drone cleaning across Canada','Nettoyage par drone au Canada')}</div>
<h1 id="hero-title">{t('Exterior cleaning','Nettoyage extérieur')} <em>{t('by drone.','par drone.')}</em></h1>
<p>{t('Clean windows, facades and solar panels at height with less disruption on the ground.', 'Des vitres, des façades et des panneaux solaires propres, avec moins de perturbations au sol.')}</p>
<div class="hero-ctas"><a class="btn" href="{quote_link(fr)}">{t('Get a free quote','Soumission gratuite')} {arrow}</a>
<a class="how" href="#process"><span>{icon('right')}</span>{t('How it works','Les étapes')}</a></div>
</div>
<div class="slide-panel" aria-label="{t('Featured services','Services en vedette')}" role="group">
<div class="meter"><b id="position">01</b><span><i></i></span>03</div>
<div class="controls"><a class="caption" href="{loc('/services/window-cleaning',fr)}" aria-live="polite"><span>{captions[0]}</span> {arrow}</a>
<button aria-label="{t('Previous photo','Photo précédente')}" data-slide="-1">{icon('right')}</button>
<button aria-label="{t('Next photo','Photo suivante')}" data-slide="1">{icon('right')}</button></div>
</div>
</div></section>'''

def home(fr):
    t=translate(fr)
    labels=t(['Window cleaning','Solar panel cleaning','Facade cleaning','Pressure washing','Roof cleaning','Gutter cleaning'],['Lavage de vitres','Panneaux solaires','Nettoyage de façades','Lavage à pression','Toitures','Gouttières'])
    def card(i):
        slug=SERVICES[0][i]['slug']
        img=service_image(slug)
        return f'''<a class="surface" href="{loc('/services/'+slug,fr)}"><img src="{img}" srcset="{img[:-5]}-sm.webp 820w, {img} 1536w" sizes="(max-width:620px) 94vw, (max-width:920px) 45vw, 30vw" width="1536" height="1024" alt="" loading="lazy">
        <div><h3>{labels[i]}</h3><span>{arrow}</span></div></a>'''
    steps=t([('Identify the surfaces','Choose a service and share the location, height and approximate area of your property.'),
             ('Check access and pricing','Review a proposed cleaning method, site restrictions, water access and costs before scheduling.'),
             ('Plan the wash','The pilot checks the weather and sets up a work zone. A ground crew supplies water as the drone washes each section.')],
            [('Décrivez les surfaces','Choisissez un service. Indiquez la ville, la hauteur et la superficie approximative à nettoyer.'),
             ('Vérifiez les accès et le prix','Examinez la méthode proposée, les contraintes du site, l’accès à l’eau et les coûts avant de fixer une date.'),
             ('Planifiez le lavage','Le pilote vérifie la météo et délimite la zone de travail. L’équipe au sol fournit l’eau au drone pendant le lavage.')])
    items=''.join(f'<li><b>0{i+1}</b><div><h3>{title}</h3><p>{body}</p></div></li>' for i,(title,body) in enumerate(steps))
    faqs=''.join(f'<details><summary>{escape(r["q"])} {icon("chevron")}</summary><p>{escape(r["a"])}</p></details>' for r in questions(fr))
    options=''.join(f'''<option value="{s['slug']}" data-price="{SERVICES[fr][i]['priceRange'].replace('-','–')}" data-path="{loc('/services/'+s['slug'],fr)}">{labels[i]}</option>''' for i,s in enumerate(SERVICES[0]))
    cities=''.join(f'<option value="{c["slug"]}">{c["name"]}</option>' for c in sorted(CITIES[fr],key=lambda c:c['name']))
    return hero(fr)+f'''
<section id="services" class="wrap band">
<div class="section-head"><div><div class="eyebrow">{t('Our services','Nos services')}</div>
<h2>{t('What we clean','Surfaces à nettoyer')}</h2></div>
<a class="text-link" href="{loc('/services',fr)}">{t('View all services','Tous les services')} {icon('right')}</a></div>
<div class="services-grid">{''.join(card(i) for i in [0,2,1,3,4,5])}</div></section>
<section class="wash" id="process"><div class="wrap band split">
<div class="operator"><img src="/media/pilot.webp" srcset="/media/pilot-sm.webp 820w, /media/pilot.webp 1536w" sizes="(max-width:800px) 100vw, 47vw" width="1536" height="1024" loading="lazy" alt="{t('Pilot controlling a cleaning drone from the ground','Pilote qui dirige un drone de nettoyage depuis le sol')}"></div>
<div><div class="eyebrow">{t('The process','Les étapes')}</div><h2>{t('How it works','Comment ça marche')}</h2>
<ol class="steps">{items}</ol>
<a class="text-link" href="{loc('/technology',fr)}">{t('Explore the technology','Découvrir la technologie')} {icon('right')}</a></div></div></section>
<section class="plan"><div class="wrap band split"><div>
<div class="eyebrow">{t('Plan your project','Votre projet')}</div>
<h2>{t('What might it cost?','Quel budget prévoir?')}</h2>
<p>{t('Choose a surface for a rough price range in Canadian dollars. Access, height, local availability and the condition of the surface affect your quote.','Sélectionnez une surface pour voir un ordre de grandeur en dollars canadiens. Le prix dépend de l’accès, de la hauteur, de la disponibilité locale et de l’état de la surface.')}</p>
<a class="text-link" href="{loc('/cost-comparison',fr)}">{t('Compare access methods','Comparer les méthodes d’accès')} {icon('right')}</a></div>
<form id="planner" action="{quote_link(fr)}" method="get">
<label>Service<select name="service">{options}</select></label>
<label>{t('Location','Ville')}<select name="city"><option value="">{t('Select a city','Choisir une ville')}</option>{cities}<option value="other">{t('Other','Autre')}</option></select></label>
<div class="plan-out"><output aria-live="polite"></output><a class="text-link" href="{loc('/services/window-cleaning',fr)}">{t('Service details','Voir le service')} {arrow}</a></div>
<button class="btn">{t('Continue to quote','Demander une soumission')} {icon('right')}</button></form></div></section>
<section class="wrap band faq"><div><div class="eyebrow">FAQ</div>
<h2>{t('Common questions','Questions fréquentes')}</h2><a class="text-link" href="{quote_link(fr)}">{t('Ask about your property','Parler de votre immeuble')} {arrow}</a>
</div><div>{faqs}</div></section>'''
