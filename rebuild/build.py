#!/usr/bin/env python3
"""Build the bilingual static preview or package the WHC addon site."""
import argparse
import hashlib
import json
from html import escape
from pathlib import Path
import shutil
import tempfile
import zipfile
import re
from layout import header, footer, translate, loc, HOST, PAIRS, BACK, CITIES, SERVICES
from shared import ROOT
import home
import cost
import quote

HERE=Path(__file__).resolve().parent
WORK=ROOT/'work'
ORIGINAL=ROOT/'project/assets'
ROUTES=json.loads((ROOT/'project/routes.json').read_text())
assert set(ROUTES)==set(PAIRS)|set(BACK) and len(ROUTES)==298 and len(BACK)==149
ALIASES=json.loads((HERE/'aliases.json').read_text())
assert set(ALIASES).isdisjoint(ROUTES) and set(ALIASES.values())<=set(ROUTES)
LOCALES=['en-CA','fr-CA']
CSP="default-src 'self'; img-src 'self' data:; object-src 'none'; frame-ancestors 'none'; base-uri 'none'; form-action 'self'; connect-src 'self'; script-src 'self'; style-src 'self' 'unsafe-inline'"

def meta(path):
    fr=path in BACK
    t=translate(fr)
    en=BACK.get(path,path)
    if en=='/':
        title=t('Drone Cleaning Canada | Windows, Facades & Solar Panels','Nettoyage par drone au Canada | Vitres, façades et panneaux')
        desc=t('Explore drone cleaning for high-rise windows, building facades, roofs and solar panels in Canada. Compare access methods and request a quote for your property.',
               'Découvrez le nettoyage par drone au Canada pour les vitres en hauteur, les façades, les toitures et les panneaux solaires. Comparez les coûts et demandez une soumission.')
        return dict(title=title,description=desc,image='/media/hero.webp',h1=t('Exterior cleaning by drone','Nettoyage extérieur par drone'))
    if en=='/get-a-quote':
        return dict(title=t('Request a Drone Cleaning Quote in Canada','Demande de soumission pour un nettoyage par drone'),
            description=t('Choose a cleaning service, describe your building and review your quote request. Include location, surface and access details so an operator can assess the site.',
                          'Choisissez un service et décrivez votre immeuble. Précisez la ville, les surfaces et les accès, puis vérifiez votre demande avant de l’envoyer.'),
            image='/media/pilot.webp',h1=t('Request a quote','Demander une soumission'))
    if en=='/cost-comparison':
        return dict(title=t('Drone Cleaning Cost Calculator | Compare Four Methods','Comparateur de coûts du nettoyage par drone'),
            description=t('Compare estimated drone cleaning costs and time with scaffolding, a swing stage and rope access. Model a building by storeys and area in square feet.',
                          'Estimez en dollars canadiens le prix et la durée d’un nettoyage par drone, sur corde, sur échafaudage ou en nacelle selon la hauteur et la superficie.'),
            image='/media/windows.webp',h1=t('Compare cleaning costs','Comparaison des coûts de nettoyage'))
    import interior
    return interior.metadata(path)

def schema(path, metadata):
    info=metadata[path]
    en=BACK.get(path,path)
    fr=path in BACK
    title=info.get('h1',info['title'])
    org=HOST+'/#organization'
    site=HOST+'/#website'
    image=HOST+info['image']
    url=HOST+path
    lang=LOCALES[fr]
    provider={'@id':org}
    graph=[{'@type':'Organization','@id':org,'url':HOST+'/','name':'DroneCleaning.ca','logo':HOST+'/icon.svg'},
           {'@type':'WebSite','@id':site,'url':HOST+'/','name':'DroneCleaning.ca','inLanguage':LOCALES,'publisher':provider}]
    kind='ContactPage' if en=='/get-a-quote' else 'CollectionPage' if en in ['/cities','/blog','/industries','/services','/operators'] else 'WebPage'
    page={'@type':kind,'@id':url+'#page','name':title,'description':info['description'],'url':url,'isPartOf':{'@id':site},'inLanguage':lang,'image':image}
    graph.append(page)
    if en=='/':
        page['@type']='FAQPage'
        page['mainEntity']=[{'@type':'Question','name':q['q'],'acceptedAnswer':{'@type':'Answer','text':q['a']}} for q in home.questions(fr)]
    else:
        crumbs=['/']
        for segment in en[1:].split('/'):
            crumbs.append(crumbs[-1].rstrip('/')+'/'+segment)
        items=[]
        for i,crumb in enumerate(crumbs):
            route=loc(crumb,fr)
            parent=metadata[route]
            label=parent.get('h1',parent['title']) if i else ('Accueil' if fr else 'Home')
            items.append({'@type':'ListItem','position':i+1,'item':HOST+route,'name':label})
        page['breadcrumb']={'@type':'BreadcrumbList','itemListElement':items}
    if en.startswith('/blog/'):
        page['mainEntity']={'@type':'BlogPosting','headline':title,'image':image,'url':url,'inLanguage':lang,'author':provider,'publisher':provider,'description':info['description']}
        if info.get('datePublished'):page['mainEntity']['datePublished']=info['datePublished']
    if en.startswith(('/services/','/cities/','/industries/')):
        city=next((c['name'] for c in CITIES[fr] if c['slug']==path.split('/')[-1]),None)
        area={'@type':'City','name':city} if city else {'@type':'Country','name':'Canada'}
        service=next((s['name'] for s in SERVICES[fr] if s['slug'] in path.split('/')),title)
        page['mainEntity']={'@type':'Service','name':title,'serviceType':service,'url':url,'areaServed':area,'provider':provider,'image':image,'description':info['description']}
    return json.dumps({'@context':'https://schema.org','@graph':graph},ensure_ascii=False,separators=(',',':')).replace('<','\\u003c')

def pixels(file):
    data=file.read_bytes()[:32]
    if data[8:12]==b'WEBP':
        num=lambda pos,n=2:int.from_bytes(data[pos:pos+n],'little')
        if data[12:16]==b'VP8 ':return (num(26)&0x3fff,num(28)&0x3fff)
        if data[12:16]==b'VP8X':return (1+num(24,3),1+num(27,3))
        if data[12:16]==b'VP8L':return (1+(num(21)&0x3fff),1+((num(22,3)>>6)&0x3fff))
    raise ValueError('Missing image dimensions '+str(file))

def html(path,metadata,public,delivery):
    fr=path in BACK
    en=BACK.get(path,path)
    lang=LOCALES[fr]
    if en=='/':
        kind,body='home',home.home(fr)
    elif en=='/get-a-quote':
        kind,body='quote',quote.render(fr,delivery)
    elif en=='/cost-comparison':
        kind,body='cost',cost.render(fr)
    else:
        import interior
        kind,body='interior',interior.render(path)
    top,bottom=header(path,fr),footer(fr)
    if kind=='interior':
        page=interior.Page(path)
        project=dict(service=page.service,city=page.city)
        if page.kind=='industry':project['property']=interior.INDUSTRIES[page.slug]['property']
        quoteURL=page.quote(**project)
        query=quoteURL[len(page.quote()):]
        if query:
            for dest in (page.quote(),loc('/cost-comparison',fr)):
                def carry(fragment):
                    return fragment.replace('href="'+dest+'"','href="'+dest+escape(query)+'"')
                body,top,bottom=map(carry,(body,top,bottom))
    info=metadata[path]
    title=info['title']
    if 'dronecleaning.ca' not in title.lower():title+=' | DroneCleaning.ca'
    desc=info['description']
    image=info['image']
    w,h=pixels(public/image.lstrip('/'))
    alt=info.get('image_alt') or info.get('h1') or title.split('|')[0]
    fields={'og:url':HOST+path,'og:title':title,'og:site_name':'DroneCleaning.ca','og:description':desc,
        'og:locale':lang.replace('-','_'),'og:locale:alternate':LOCALES[not fr].replace('-','_'),
        'og:type':'article' if en.startswith('/blog/') else 'website','og:image':HOST+image,
        'og:image:width':str(w),'og:image:height':str(h),'og:image:type':'image/webp','og:image:alt':alt,
        'twitter:card':'summary_large_image','twitter:image':HOST+image,'twitter:image:alt':alt,
        'twitter:title':title,'twitter:description':desc}
    social='\n'.join(f'<meta {"property" if key.startswith("og:") else "name"}="{key}" content="{escape(value)}">' for key,value in fields.items())
    return f'''<!doctype html>
<html lang="{lang}"><head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{escape(title)}</title>
<meta name="description" content="{escape(desc)}">
<meta name="theme-color" content="#071e38">
<meta name="robots" content="index,follow,max-image-preview:large">
<link rel="canonical" href="{HOST+path}">
<link rel="alternate" hreflang="en-CA" href="{HOST+en}">
<link rel="alternate" hreflang="fr-CA" href="{HOST+PAIRS[en]}">
<link rel="alternate" hreflang="x-default" href="{HOST+en}">
{social}
<link rel="icon" type="image/svg+xml" href="/icon.svg">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
<link rel="preload" as="font" href="/fonts/b7d69bafd0704aab5f420a56.woff2" type="font/woff2" crossorigin>
<link rel="stylesheet" href="/assets/base.css">
<link rel="stylesheet" href="/assets/{kind}.css">
<noscript><style>@media(max-width:1080px){{.bar{{flex-wrap:wrap;padding-top:12px}}#primary{{position:static;display:block;order:3;width:100%;max-height:none;box-shadow:none}}.nav-toggle{{display:none}}}}.slide-panel,.plan-out,#reset-example{{display:none}}.adjust input{{display:none}}</style></noscript>
<script type="application/ld+json">{schema(path,metadata)}</script>
<script defer src="/assets/base.js"></script>
<script defer src="/assets/{kind}.js"></script>
</head><body>
{top}
<main id="main" tabindex="-1">{body}</main>
{bottom}
</body></html>
'''

def assets(public):
    public.mkdir(parents=True)
    for name,folder in [('media',HERE),('images',ORIGINAL)]:
        shutil.copytree(folder/name,public/name,ignore=shutil.ignore_patterns('.DS_Store'))
    files=public/'assets'
    files.mkdir()
    (public/'fonts').mkdir()
    # The captured font binaries are variable. A single face per subset allows intermediate weights.
    fonts=(ORIGINAL/'fonts.css').read_text().split('/* latin-ext */')[1].split('/* cyrillic-ext */')[0].replace('font-weight: 300;','font-weight: 300 900;')
    for name in re.findall(r'/fonts/([\w.]+)',fonts)+['inter-OFL.txt']:
        shutil.copyfile(ORIGINAL/'fonts'/name,public/'fonts'/name)
    (files/'base.css').write_text(fonts+(HERE/'base.css').read_text())
    for name in ['icon.svg','favicon.ico','apple-touch-icon.png']:
        shutil.copyfile(HERE/name,public/name)
    for name in ['base','home','cost','quote']+['interior']:
        for ext in (['js'] if name=='base' else ['css','js']):
            file=name+'.'+ext
            shutil.copyfile((HERE/'quote' if name=='quote' else HERE)/file,files/file)
    (public/'404.html').write_text('''<!doctype html><html lang="en-CA"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex"><title>Page not found | Page introuvable</title><link rel="stylesheet" href="/assets/base.css"><link rel="icon" href="/icon.svg"></head><body><main class="wrap" style="padding:12vh 0"><img width="85" height="74" src="/icon.svg" alt=""><br><div class="eyebrow">DroneCleaning.ca · 404</div><h1>Page not found <span lang="fr-CA">· Page introuvable</span></h1><p style="margin:30px 0"><a class="btn" href="/">Home</a> <a lang="fr-CA" class="btn" href="/fr">Accueil</a></p><img alt="" src="/media/hero.webp" style="border-radius:18px"></main></body></html>''')

def build(root,delivery=False):
    public=root/'public_html'
    assets(public)
    routes=list(ROUTES)
    metadata={path:meta(path) for path in routes}
    for path in routes:
        file=public/path.lstrip('/')/'index.html'
        file.parent.mkdir(parents=True,exist_ok=True)
        file.write_text(html(path,metadata,public,delivery))
    lines=[f'  <url><loc>{HOST+path}</loc></url>' for path in routes]
    (public/'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'+'\n'.join(lines)+'\n</urlset>\n')
    (public/'robots.txt').write_text('User-agent: *\nAllow: /\nDisallow: /api/\n\nSitemap: '+HOST+'/sitemap.xml\n')
    guide=['# DroneCleaning.ca','','> Exterior cleaning by drone in Canada. Prices are examples. Project scope and local availability require confirmation.','','> Nettoyage extérieur par drone au Canada. Les prix sont indicatifs. Les travaux et la disponibilité locale restent à confirmer.']
    for fr in (False,True):
        guide+=['','## '+LOCALES[fr],'']
        for path in routes:
            if (path in BACK)==fr:guide.append(f'- [{metadata[path]["title"]}]({HOST+path})')
    (public/'llms.txt').write_text('\n'.join(guide)+'\n')
    if delivery:
        # Only the deployment build may connect to the reviewed Formspree action.
        production_policy=CSP.replace("connect-src 'self'","connect-src 'self' https://formspree.io/f/xeaoyvbj")
        production_policy=production_policy.replace("form-action 'self'", "form-action 'self' https://formspree.io/f/xeaoyvbj")
        rules='\n'.join('RewriteRule ^'+src.lstrip('/')+'/?$ '+HOST+dst+' [R=308,L]' for src,dst in ALIASES.items())
        (public/'.htaccess').write_text((HERE/'whc.htaccess').read_text().replace('%%CSP%%',production_policy).replace('%%ALIASES%%',rules))
        public.rename(root/'dronecleaning.ca')
    return len(routes)

def bundle(root,destination):
    files=sorted(f for f in root.rglob('*') if f.is_file())
    checksums=''.join(hashlib.sha256(f.read_bytes()).hexdigest()+'  '+f.relative_to(root).as_posix()+'\n' for f in files)
    (root/'SHA256SUMS').write_text(checksums)
    with zipfile.ZipFile(destination,'w',compression=zipfile.ZIP_DEFLATED) as archive:
        for f in sorted(root.rglob('*')):
            directory=f.is_dir()
            item=zipfile.ZipInfo(f.relative_to(root).as_posix()+('/' if directory else ''))
            flags=0o40755 if directory else 0o100644
            item.external_attr=(flags<<16) | (16 if directory else 0)
            archive.writestr(item,b'' if directory else f.read_bytes(),compress_type=zipfile.ZIP_DEFLATED)
    return hashlib.sha256(destination.read_bytes()).hexdigest()

def main():
    args=argparse.ArgumentParser()
    args.add_argument('--whc',action='store_true',help='Create a WHC deployment ZIP with Formspree enabled for the live domain')
    params=args.parse_args()
    WORK.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(dir=WORK) as tmp:
        root=Path(tmp)
        n=build(root,params.whc)
        if params.whc:
            dest=ROOT/'DroneCleaning-WHC.zip'
            digest=bundle(root,dest)
            (WORK/'DroneCleaning-WHC.sha256').write_text(digest+'  '+dest.name+'\n')
            print(n,'routes, Formspree enabled at canonical HTTPS origin only,',dest.name,digest)
        else:
            output=WORK/'public'
            if output.exists():
                if not (output/'assets/base.js').is_file():raise RuntimeError('Unrecognized preview directory')
                output.rename(root/'previous')
            (root/'public_html').rename(output)
            print(n,'routes in',output)

if __name__=='__main__':main()
