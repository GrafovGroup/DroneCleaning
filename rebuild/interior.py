"""Bilingual interior pages. Archived routes and source facts stay separate from new copy."""
import csv
import json
import unicodedata
from datetime import date
from html import escape as e
from pathlib import Path
from urllib.parse import urlencode, urlsplit

from shared import arrow, icon, service_image

HERE = Path(__file__).resolve().parent
SOURCE = HERE.parent / 'content'
with (SOURCE / 'pages.csv').open(encoding='utf-8-sig', newline='') as f:
    ROWS = {r['path']: r for r in csv.DictReader(f)}


def copy_for(key):
    return json.loads((HERE / 'interior_data' / (key + '.json')).read_text(encoding='utf-8'))


def source_for(key):
    def index(lang):
        data = json.loads((SOURCE / lang / (key + '.json')).read_text(encoding='utf-8'))
        return {r.get('slugEn', r['slug']): r for r in data}
    return {lang: index(lang) for lang in ('en', 'fr')}


SERVICES, CITIES, INDUSTRIES, GUIDES, RESOURCES = map(copy_for, ('services', 'cities', 'industries', 'guides', 'resources'))
PHOTOS = copy_for('photos')
for key, entry in SERVICES.items():
    PHOTOS[service_image(key)] = (entry['en']['photo'], entry['fr']['photo'])
PRICES, LOCATIONS, STORIES, SECTORS = map(source_for, ('services', 'cities', 'articles', 'industries'))
INDUSTRY_PHOTOS = {
    'commercial-buildings': '/images/2073623.webp',
    'warehouses': '/images/247763.webp',
}
GUIDE_PHOTOS = {
    'how-drone-cleaning-works': '/media/hero.webp',
    'drone-vs-traditional-cleaning-costs': '/media/windows.webp',
    'solar-panel-cleaning-efficiency': '/media/solar.webp',
}
DIRECTORIES = {
    '/services': [
        ('Drone cleaning services', 'Choose a surface to see the wash method, a sample price range and what to include in a quote request.'),
        ('Services de nettoyage par drone', 'Choisissez une surface pour découvrir la méthode, une fourchette de prix indicative et les renseignements utiles à la soumission.')],
    '/industries': [
        ('Drone cleaning by industry', 'Find the access, scheduling and inspection questions that matter for your property.'),
        ('Nettoyage par drone par secteur', 'Repérez les questions d’accès, de calendrier et d’inspection propres à votre bâtiment.')],
    '/blog': [
        ('The drone cleaning blog', 'Practical guides for Canadian property teams comparing wash methods, planning a budget or reviewing a proposal.'),
        ('Le blogue du nettoyage par drone', 'Des guides pratiques pour les gestionnaires au Canada qui comparent des méthodes, préparent un budget ou évaluent une offre.')],
    '/cities': [
        ('Drone cleaning across Canada', 'Find your city to explore local cleaning options for windows, facades, solar panels, roofs and more.'),
        ('Nettoyage par drone au Canada', 'Trouvez votre ville pour explorer les options de nettoyage des vitres, des façades, des panneaux solaires et des toitures.')],
}
TC = 'transport-canada-drone-regulations-2026'
CONDO = 'case-study-toronto-condo'
SOLAR = 'solar-panel-cleaning-efficiency'
COSTS = 'drone-vs-traditional-cleaning-costs'


def img(src, alt='', feature=False):
    attrs = 'fetchpriority="high"' if feature else 'loading="lazy"'
    if src.startswith('/media/'):
        width, height = (1903, 826) if src == '/media/hero.webp' else (1536, 1024)
        sizes = '(max-width: 820px) 95vw, 46vw' if feature else '(max-width: 630px) 95vw, (max-width: 940px) 45vw, 30vw'
        attrs += f' srcset="{src[:-5]}-sm.webp 820w, {src} {width}w" sizes="{sizes}" width="{width}" height="{height}"'
    return f'<img src="{e(src)}" alt="{e(alt)}" {attrs}>'


def sort_key(v):
    return unicodedata.normalize('NFKD', v).encode('ascii', 'ignore').lower()


def industry_photo(slug):
    return INDUSTRY_PHOTOS.get(slug, SECTORS['en'][slug]['image'])


def guide_photo(slug):
    return GUIDE_PHOTOS.get(slug, STORIES['en'][slug]['image'])


def city_photo(slug):
    # Do not identify uncertain skyline photos as a particular city.
    generic = {'regina': '/media/facade.webp', 'moncton': '/media/windows.webp',
               'charlottetown': '/images/33559338.webp', 'hamilton': '/images/3627486.webp'}
    return generic.get(slug, LOCATIONS['en'][slug]['image'])


def link(url, title, cls='text-link'):
    mark = arrow if 'btn' in cls else icon('right')
    return f'<a class="{cls}" href="{e(url)}">{e(title)} {mark}</a>'


def cards(children):
    return '<div class="in-cards">' + ''.join(children) + '</div>'


def card(href, src, name, text, category='', level=2):
    tag = f'<small>{e(category)}</small>' if category else ''
    return f'''<a class="in-card" href="{e(href)}"><div>{img(src)}</div>{tag}
    <h{level}>{e(name)} {arrow}</h{level}><p>{e(text)}</p></a>'''


class Page:
    def __init__(self, path):
        self.row = ROWS[path]
        self.kind = self.row['template']
        self.lang = self.row['lang']
        self.fr = self.lang == 'fr'
        self.route = urlsplit(self.row['enCA']).path
        parts = self.route.split('/')
        self.slug = parts[-1]
        self.service = parts[2] if self.kind in ('service', 'local-service') else None
        self.city = self.slug if self.kind in ('city', 'local-service') else None
        self.directory = '/' + parts[1]
        self.cities = LOCATIONS[self.lang]
        self.city_name = self.cities[self.city]['name'] if self.city else ''
        self.quote_label = self.t('Get a free quote', 'Soumission gratuite')
        self.calc_label = self.t('Compare costs', 'Comparer les coûts')

    def t(self, en, fr):
        return fr if self.fr else en

    def url(self, route):
        return urlsplit(ROWS[route][self.lang + 'CA']).path

    def quote(self, **kwargs):
        args = {k: v for k, v in kwargs.items() if v}
        return self.url('/get-a-quote') + (('?' + urlencode(args)) if args else '')

    def service_name(self, slug):
        return SERVICES[slug][self.lang]['name']

    def category(self, slug):
        if slug == CONDO:
            return self.t('Budget example', 'Exemple de budget')
        if slug == COSTS:
            return self.t('Pricing', 'Tarifs')
        return STORIES[self.lang][slug]['category']

    def data(self):
        t = self.t
        k, lang, slug = self.kind, self.lang, self.slug
        title = self.row['title']
        h1 = self.row['h1']
        if k == 'directory':
            h1, desc = DIRECTORIES[self.route][self.fr]
            photo = {'/services': service_image('window-cleaning'), '/cities': city_photo('toronto'),
                     '/industries': industry_photo('commercial-buildings'), '/blog': '/media/hero.webp'}[self.route]
        elif k in ('service', 'local-service'):
            s = SERVICES[self.service][lang]
            photo = service_image(self.service)
            h1 = t('Drone ' + s['name'].lower(), s['name'] + ' par drone')
            if self.city:
                h1 += t(' in ', ' à ') + self.city_name
                desc = CITIES[self.city][self.service][lang]
            else:
                desc = s['intro']
        elif k == 'city':
            h1 = t('Drone cleaning in ', 'Nettoyage par drone à ') + self.city_name
            desc = CITIES[slug]['intro'][lang]
            photo = city_photo(slug)
        elif k == 'industry':
            name, desc = INDUSTRIES[slug][lang][:2]
            h1 = t('Drone cleaning for ', 'Nettoyage par drone pour les ') + name.lower()
            if self.fr or slug == 'warehouses':
                title = h1 + ' | DroneCleaning.ca'
            photo = industry_photo(slug)
        elif k == 'article':
            guide = GUIDES[slug][lang]
            h1, desc = guide['title'], guide['intro']
            title = h1
            photo = guide_photo(slug)
        else:
            data = RESOURCES[self.route]
            h1, desc = data[lang][:2]
            photo = data['image']
            if k in ('operators', 'recruitment'):
                title = h1 + ' | DroneCleaning.ca'
        if k in ('local-service','city'):
            # Keep both the place name and the local guidance in search previews.
            # The visible lead keeps the complete pair of sentences.
            first = desc.split('. ', 1)[0].rstrip('.')
            desc = f'{h1}. {first}.'
        meta = dict(title=title, description=desc, image=photo, h1=h1, image_alt=PHOTOS[photo][self.fr])
        if k == 'article':
            meta['datePublished'] = STORIES[lang][slug]['date']
        return meta

    def header(self, tag, action='', action_title='', secondary='', byline=''):
        d = self.data()
        primary = link(action, action_title or self.quote_label, 'btn') if action else ''
        actions = f'<div class="in-actions">{primary}{secondary}</div>' if primary or secondary else ''
        image = img(d['image'], d['image_alt'], True)
        lead = CITIES[self.city][self.service or 'intro'][self.lang] if self.city else d['description']
        focus = ' in-wide' if d['image'] == '/media/hero.webp' else ''
        return f'''<header class="wrap in-hero">
        <div><div class="eyebrow">{tag}</div><h1>{e(d['h1'])}</h1>
        <p class="in-lead">{e(lead)}</p>{byline}{actions}</div>
        <div class="in-headshot{focus}">{image}</div></header>'''

    def preface(self, heading):
        d = self.data()
        return f'''<header class="wrap in-head"><div><div class="eyebrow">{e(heading)}</div>
        <h1>{e(d['h1'])}</h1></div><p class="in-lead">{e(d['description'])}</p></header>'''

    def tail(self, url=None, label='', message=''):
        return f'''<div class="in-tail"><div class="wrap">
        <h2>{e(message or self.t("What would you like cleaned?", "Qu’aimeriez-vous faire nettoyer?"))}</h2>
        {link(url or self.quote(), label or self.quote_label, 'btn light')}</div></div>'''

    def service_cards(self, city=None):
        def item(slug):
            s = SERVICES[slug][self.lang]
            route = '/services/' + slug + (('/' + city) if city else '')
            text = CITIES[city][slug][self.lang] if city else s['intro']
            return card(self.url(route), service_image(slug), s['name'], text, level=3 if city else 2)
        return cards(item(slug) for slug in SERVICES)

    def guide_card(self, slug, level=2):
        g = GUIDES[slug][self.lang]
        return card(self.url('/blog/' + slug), guide_photo(slug), g['title'], g['intro'], self.category(slug), level)

    def industry_card(self, slug, level=2):
        name, intro = INDUSTRIES[slug][self.lang][:2]
        category = self.t('Property type', 'Type de bâtiment') if level == 3 else ''
        return card(self.url('/industries/' + slug), industry_photo(slug), name, intro, category, level)

    def locations(self, operators=False):
        t = self.t
        items = []
        path = '/services/' + self.service if self.service else '/cities'
        for slug, row in sorted(self.cities.items(), key=lambda x: sort_key(x[1]['name'])):
            target = self.quote(city=slug) if operators else self.url(path + '/' + slug)
            code = {'alberta':'AB','british columbia':'BC','manitoba':'MB','new brunswick':'NB',
                    'newfoundland and labrador':'NL','nova scotia':'NS','ontario':'ON',
                    'prince edward island':'PE','quebec':'QC','saskatchewan':'SK'}[LOCATIONS['en'][slug]['province'].lower()]
            search = ' '.join([slug, row['name'], row['province'], code, LOCATIONS['en'][slug]['province'], LOCATIONS['fr'][slug]['province']])
            items.append(f'''<a data-place="{e(search)}" data-province="{code}" href="{e(target)}">
            {icon('pin')}<span>{e(row['name'])}<small>{e(row['province'])}</small></span>{arrow}</a>''')
        header = ''
        if self.service:
            header = f'<h2>{t("Find this service in your city", "Trouver ce service dans votre ville")}</h2>'
        elif operators:
            header = f'<h2>{t("Start a request by city", "Commencer une demande par ville")}</h2>'
        search = t('Search by city or province','Rechercher une ville ou une province')
        return f'''<div id="locations" class="wrap in-block" data-directory>
        {header}<div class="in-search" hidden><div>{icon('search')}
        <input type="search" aria-label="{search}" placeholder="{t('City or province','Ville ou province')}" autocomplete="off" aria-controls="city-list">
        <button type="button" data-reset hidden aria-label="{t('Clear search','Effacer la recherche')}">{icon('close')}</button></div>
        <span data-count aria-live="polite" aria-atomic="true"></span></div>
        <div class="in-places" id="city-list">{''.join(items)}</div>
        <div class="in-else">{t('Elsewhere in Canada?', 'Ailleurs au Canada?')}
        {link(self.quote(service=self.service,city="other"),t("Ask about your location","Vérifier la disponibilité"))}</div></div>'''

    def directory_page(self):
        t = self.t
        if self.route == '/cities':
            return self.preface(t('Service areas', 'Villes')) + self.locations() + self.tail()
        if self.route == '/services':
            head = self.preface(t('Exterior cleaning', 'Nettoyage extérieur'))
            body = self.service_cards()
        elif self.route == '/industries':
            head = self.preface(t('Property types', 'Types de bâtiments'))
            body = cards(self.industry_card(s) for s in INDUSTRIES)
        else:
            head = self.preface(t('Guides and articles', 'Guides et articles'))
            body = cards(self.guide_card(s) for s in GUIDES)
        return head + f'<div class="wrap in-block">{body}</div>' + self.tail()

    def city_page(self):
        t = self.t
        tag = f'''<a href="{self.url('/cities')}">{t("Cities", "Villes")}</a> / {e(self.cities[self.city]["province"])}'''
        quote = self.quote(city=self.city)
        hero = self.header(tag, quote, secondary=link('#local', t('View services', 'Voir les services')))
        return hero + f'''<section class="wrap in-block in-rule" id="local">
        <h2>{t("Cleaning services in ", "Services de nettoyage à ")}{e(self.city_name)}</h2>
        {self.service_cards(self.city)}</section>''' + self.tail(quote)

    def scope(self):
        t, slug = self.t, self.service
        s = SERVICES[slug][self.lang]
        price = PRICES[self.lang][slug]['priceRange'].replace('-', t('–',' à '))
        explainer = t('An illustrative range in Canadian dollars. The actual price depends on the property, access and scope.',
                      'Fourchette indicative en dollars canadiens. Le prix dépend du bâtiment, des accès et des travaux.')
        return f'''<div class="in-tint"><section class="wrap in-block in-scope">
        <div><div class="eyebrow">{t('The work', 'Les travaux')}</div><h2>{e(s['scope'])}</h2>
        <p>{e(s['detail'])}</p><h3>{t('Cleaning method', 'Méthode de nettoyage')}</h3>
        <p>{e(s['method'])}</p><h3>{t('What to check first', 'Points à vérifier')}</h3><p>{e(s['limits'])}</p></div>
        <aside class="in-price"><div class="eyebrow">{t('Budget example', 'Exemple de budget')}</div>
        <strong>{e(price)}</strong><p>{explainer}</p>
        <h3>{icon('ruler')} {t('For your quote', 'Pour votre soumission')}</h3><p>{e(s['request'])}</p>
        {link(self.url('/cost-comparison'),self.calc_label)}</aside></section></div>'''

    def service_page(self):
        t, slug, city = self.t, self.service, self.city
        quote = self.quote(service=slug, city=city)
        tag = f'<a href="{self.url("/services")}">Services</a>'
        if city:
            tag += f' / <a href="{self.url("/cities/" + city)}">{e(self.city_name)}</a>'
        hero = self.header(tag, quote, secondary=link(self.url('/cost-comparison'), self.calc_label))
        if city:
            path = self.url('/cities/' + city)
            label = t('More services in ', 'Autres services à ') + self.city_name
            national = self.url('/services/' + slug) + '#locations'
            names = ''.join(link(self.url('/services/' + k + '/' + city), self.service_name(k)) for k in SERVICES if k != slug)
            extra = f'''<section class="wrap in-block in-related">
            <div><div class="eyebrow">{icon('pin')} {e(self.cities[city]['province'])}</div>
            <h2>{e(label)}</h2><p>{e(CITIES[city]['intro'][self.lang])}</p>
            {link(path, t("View city guide","Voir le guide local"))}
            {link(national,t("Other cities","Autres villes"))}</div><div>{names}</div></section>'''
        else:
            extra = self.locations()
        topic = SERVICES[slug]
        guide, industry = topic['article'], topic['industry']
        related = f'''<section class="wrap in-block in-rule"><h2>{t('Planning resources','Ressources pour votre projet')}</h2>
        <div class="in-pair">{self.guide_card(guide,3)}{self.industry_card(industry,3)}</div></section>'''
        return hero + self.scope() + extra + related + self.tail(quote)

    def steps(self, rows):
        items = ''.join(f'<li><span aria-hidden="true">{i:02}</span><div><h2>{e(h)}</h2><p>{e(p)}</p></div></li>'
                        for i, (h,p) in enumerate(rows, 1))
        return f'<ol class="in-steps">{items}</ol>'

    def industry_page(self):
        t, slug = self.t, self.slug
        d = INDUSTRIES[slug]
        quote = self.quote(property=d['property'])
        tag = f'<a href="{self.url("/industries")}">{t("Industries", "Secteurs")}</a>'
        hero = self.header(tag, quote, secondary=link(self.url('/cost-comparison'), self.calc_label))
        heads = t(('Define the work', 'Plan access', 'Review the result'), ('Définir les travaux', 'Prévoir les accès', 'Vérifier le résultat'))
        steps = self.steps(zip(heads,d[self.lang][2:]))
        service_links = ''.join(link(self.url('/services/'+k), self.service_name(k)) for k in d['services'])
        places = ''
        if slug in ('commercial-buildings','residential-high-rise','warehouses'):
            cities = ''.join(link(self.url('/services/window-cleaning/' + city), self.cities[city]['name']) for city in ('toronto','ottawa','winnipeg','halifax'))
            places = f'<h3>{t("Window cleaning by city", "Lavage de vitres par ville")}</h3>{cities}'
        elif slug == 'solar-farms':
            places = link(self.url('/blog/'+SOLAR), GUIDES[SOLAR][self.lang]['title'])
        return hero + f'''<div class="in-tint"><div class="wrap in-block in-related">{steps}
        <div><h2>{t("Relevant services", "Services associés")}</h2>{service_links}{places}</div>
        </div></div>''' + self.tail(quote)

    def official(self):
        url = self.t('https://tc.canada.ca/en/aviation/drone-safety/learn-rules-you-fly-your-drone/drone-operation-categories-pilot-certificates',
                     'https://tc.canada.ca/fr/aviation/securite-drones/apprenez-regles-avant-piloter-votre-drone/categories-operations-drone-certificats-pilote')
        title = self.t('Transport Canada’s operation categories and pilot certificates', 'Catégories d’opérations et certificats de pilote de Transports Canada')
        return f'<a href="{url}" class="text-link">{title} {arrow}</a>'

    def reading(self, items, legal=False, source=''):
        t = self.t
        title = t('On this page', 'Sur cette page') if legal else t('In this guide', 'Dans ce guide')
        links, sections = [], []
        for i,(heading, body) in enumerate(items,1):
            links.append(f'<a href="#section-{i}"><span>{i:02}</span>{e(heading)}</a>')
            sections.append(f'<section id="section-{i}"><h2>{e(heading)}</h2><p>{e(body)}</p></section>')
        return f'''<div class="wrap in-block in-reading in-rule"><nav aria-label="{title}">
        <div class="eyebrow">{title}</div>{''.join(links)}</nav>
        <div>{''.join(sections)}{source}</div></div>'''

    def article_page(self):
        t, slug, lang = self.t, self.slug, self.lang
        g, source = GUIDES[slug][lang], STORIES[lang][slug]
        pub = date.fromisoformat(source['date'])
        months = t('January February March April May June July August September October November December',
                   'janvier février mars avril mai juin juillet août septembre octobre novembre décembre')
        month = months.split()[pub.month-1]
        label = t(f'{month} {pub.day}, {pub.year}', f'{pub.day} {month} {pub.year}')
        by = f'''<div class="in-by">{e(source['author'])}<time datetime="{pub.isoformat()}">{label}</time></div>'''
        tag = f'''<a href="{self.url('/blog')}">{t("Blog", "Blogue")}</a> / {e(self.category(slug))}'''
        hero = self.header(tag, byline=by)
        article = self.reading(((b['h'], b['p']) for b in g['body']), source=self.official() if slug == TC else '')
        if slug == SOLAR:
            action = self.quote(service='solar-panel-cleaning')
        elif slug == CONDO:
            action = self.quote(service='window-cleaning',property='residential')
        else:
            action = self.quote()
        recommendations = {
            SOLAR: ('/services/solar-panel-cleaning','/industries/solar-farms'),
            CONDO: ('/services/window-cleaning/toronto','/cost-comparison'),
            COSTS: ('/cost-comparison','/services'),
            TC: ('/compliance','/operators'),
        }.get(slug, ('/technology','/services'))
        related = ''.join(link(self.url(p), self.calc_label if p=='/cost-comparison' else Page(self.url(p)).data()['h1']) for p in recommendations)
        other = [s for s in GUIDES if s != slug]
        pos = list(GUIDES).index(slug) % len(other)
        more = cards(self.guide_card(s,3) for s in (other[pos:] + other[:pos])[:3])
        return f'''<article>{hero}{article}</article>
        <div class="in-tint"><div class="wrap in-next">{related}</div></div>
        <section class="wrap in-block"><h2>{t('More guides', 'Autres guides')}</h2>{more}</section>''' + self.tail(action)

    def resource_page(self):
        t, route = self.t, self.route
        items = RESOURCES[route][self.lang][2:]
        if self.kind == 'legal':
            other = '/privacy' if route == '/terms' else '/terms'
            label = RESOURCES[other][self.lang][0]
            return self.preface('DroneCleaning.ca') + self.reading(items, True, link(self.url(other), label))
        compliance = link(self.url('/compliance'), t('Safety and compliance','Sécurité et conformité'))
        if route == '/operators':
            hero = self.header(t('Operator search', 'Recherche de pilotes'), '#locations',
                               t('Choose your city','Choisir ma ville'), link(self.url('/for-operators'), t('For operators', 'Pour les pilotes')))
            return hero + self.locations(True) + f'''<div class="in-tint"><div class="wrap in-block in-related">
            <div><h2>{t('Choosing a crew','Choisir une équipe')}</h2>{compliance}</div>
            {self.steps(items)}</div></div>'''
        quote = self.quote()
        title = self.quote_label
        if route == '/for-operators':
            tag = t('Operator applications','Candidatures de pilotes')
            quote = self.quote(intent='operator')
            title = t('Apply as an operator', 'Poser ma candidature')
            sub = t('Before you apply','Avant de postuler')
            label = t('Tell us about your crew', 'Présentez votre équipe')
            follow = compliance
        elif route == '/compliance':
            tag = t('Site planning','Préparation du site')
            sub = t('Before approving a flight','Avant d’approuver un vol')
            label = t('Planning a wash?', 'Un lavage en vue?')
            follow = link(self.url('/blog/' + TC), GUIDES[TC][self.lang]['title'])
            compliance = self.official()
        else:
            tag = t('Technology','Technologie')
            sub = t('From survey to inspection','Du relevé à l’inspection')
            label = t('What would you like cleaned?', 'Qu’aimeriez-vous faire nettoyer?')
            guide = 'future-of-building-maintenance'
            follow = link(self.url('/blog/' + guide), GUIDES[guide][self.lang]['title'])
        hero = self.header(tag, quote, title)
        body = f'''<div class="in-tint"><div class="wrap in-block in-guide">
        <div><h2>{sub}</h2>{compliance}{follow}</div>{self.steps(items)}</div></div>'''
        return hero + body + self.tail(quote, title, label)

    def body(self):
        renderer = {
            'directory': self.directory_page, 'city': self.city_page, 'service': self.service_page,
            'local-service': self.service_page, 'industry': self.industry_page, 'article': self.article_page
        }.get(self.kind, self.resource_page)
        return f'<div class="inside in-{self.kind}">{renderer()}</div>'


def metadata(path):
    return Page(path).data()


def render(path):
    return Page(path).body()
