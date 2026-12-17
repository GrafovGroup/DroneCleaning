"""Read-only DroneCleaning.ca preservation, run in an empty capture directory.
Each URL has an immutable response object. Runs can resume interrupted batches.
Install requests and lxml. Do not execute captured files.
"""
import datetime, json, time, threading, concurrent.futures, re, sys, hashlib, html, csv
from collections import defaultdict,Counter
from pathlib import Path
from urllib.parse import urljoin,urlsplit,urlunsplit,urldefrag,parse_qs,unquote
import requests
import lxml.html
ROOT='https://dronecleaning.ca'
HOST='dronecleaning.ca'
BASE=Path('archive')
M=BASE/'resources.json'
UA='Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/142.0.0.0 Safari/537.36'
def load():
    return {row['url']:row for row in json.loads(M.read_text())} if M.exists() else {}
records=load()
sources=defaultdict(set,{u:set(r['sources']) for u,r in records.items()})
external=defaultdict(set)
allowed={HOST,'www.'+HOST,'fonts.googleapis.com','fonts.gstatic.com','app.wtf.ca','uhnwi.ai'}
def canon(url):
    u=urlsplit(url)
    return urlunsplit((u.scheme,u.netloc,u.path or '/',u.query,''))
def discover(url,ref,base=ROOT):
    if not url or url.startswith(('#','javascript:','data:','mailto:','tel:','blob:')): return
    url=canon(urljoin(base,url))
    u=urlsplit(url)
    if u.scheme not in ('http','https') or u.netloc not in allowed or (
        u.netloc=='uhnwi.ai' and u.path!='/xp.js') or (u.netloc=='app.wtf.ca' and u.path not in ('/hm.js','/hm-record.js')):
        external[url].add(ref)
        return
    if re.search(r'(?i)^/(api|admin|login|logout|dashboard|checkout|account)(/|$)',unquote(u.path)):return
    if re.search(r'(?i)token|password|session|secret|(?:^|&)key=',u.query) or '..' in unquote(u.path) or '\\' in u.path: return
    sources[url].add(ref)
def sha(b):
    return hashlib.sha256(b).hexdigest()
def destination(url,kind,packet=False):
    u=urlsplit(url)
    if packet:return BASE/'flight'/u.path[1:]/'index.rsc'
    if kind not in ('error','redirect','query') and u.scheme=='https':
        p=BASE/'original'/u.netloc
        if kind=='page':return p/u.path[1:]/'index.html'
        if u.netloc=='fonts.googleapis.com':return p/'fonts.css'
        if u.query and u.path!='/icon.svg':return p/'by-url'/(sha(url.encode())[:24]+('.woff2' if u.netloc=='fonts.gstatic.com' else Path(u.path).suffix))
        if u.path=='/icon.svg' and u.query:return p/'icon-versioned.svg'
        return p/u.path[1:]
    return BASE/kind/(sha(url.encode())[:24]+('.html' if kind in ('error','query') else '.txt'))
local=threading.local()
def read(url,packet=False,extra=None):
    if not hasattr(local,'session'):local.session=requests.Session()
    h={'User-Agent':UA,'Accept-Language':'en-CA,en;q=0.9,fr;q=0.8','Accept':'*/*'}
    if packet:h['RSC']='1'
    if extra:h.update(extra)
    for i in range(4):
        time.sleep(.22)
        try:
            r=local.session.get(url,headers=h,timeout=(12,45),allow_redirects=False)
            if r.status_code in (429,502,503,504,500) and i<3:
                time.sleep(5*2**i);continue
            b=r.content
            u=urlsplit(url)
            mime=r.headers.get('Content-Type','').split(';')[0]
            kind='asset'
            if r.is_redirect:kind='redirect'
            elif r.status_code!=200:kind='error'
            elif b.startswith(b'wOF2'):kind='asset'
            elif mime=='text/html':kind='query' if u.query else 'page'
            elif u.path in ['/robots.txt','/sitemap.xml','/llms.txt','/llms-full.txt']:kind='discovery'
            elif mime=='text/x-component':kind='flight'
            hd={k.lower():v for k,v in r.headers.items() if k.lower() in ('content-type','content-length','content-encoding','last-modified','vary','cache-control','etag','location','x-robots-tag','link','content-language','date')}
            return dict(url=url,kind=kind,status=r.status_code,headers=hd,mime=mime,size=len(b),sha256=sha(b),retrieved=datetime.datetime.now(datetime.timezone.utc).isoformat(timespec='seconds'),redirect=urljoin(url,hd['location']) if r.is_redirect else None),b
        except requests.RequestException as e:
            if i==3: print(url,type(e).__name__,flush=True);return dict(url=url,kind='unavailable',status=0,reason=type(e).__name__,retrieved=datetime.datetime.now(datetime.timezone.utc).isoformat(timespec='seconds')),None
            time.sleep(2**i)
def save(r,b,packet=False):
    if b is None:return
    p=destination(r['url'],r['kind'],packet)
    assert not p.exists() or p.read_bytes()==b, (r,p)
    p.parent.mkdir(parents=True,exist_ok=True)
    p.write_bytes(b);r['path']=str(p)
    if r['kind']=='page' and b'<h1' not in b and (b'NEXT_HTTP_ERROR_FALLBACK;404' in b or b'NEXT_NOT_FOUND' in b or b'<!--$--><!--/$--></main>' in b):r['kind']='soft404'
    if r['status']==200 and urlsplit(r['url']).hostname=='www.'+HOST:r['kind']='mirror'
    if r['kind'] in ('page','query','flight','soft404') or (r['kind']=='mirror' and r['mime']=='text/html') or r['status']==308:
        r['language']='fr' if re.match('/fr(/|$)',urlsplit(r['url']).path) else 'en'
def scan(r):
    url=r['url']
    if r.get('redirect'):discover(r['redirect'],'redirect '+url)
    if r['kind'] in ('error','unavailable','redirect'):return
    p=Path(r['path'])
    def add(v,source):discover(v,source+' '+url,url)
    if r['kind'] in ('page','query') or (r['kind']=='mirror' and r['mime']=='text/html'):
        doc=lxml.html.fromstring(p.read_bytes().decode('utf-8'))
        for el in doc.xpath('//*[@href or @src or @poster or @srcset or @data-src or @imagesrcset or @data-srcset]'):
            if el.get('rel') in ('preconnect','dns-prefetch'): continue
            for k in ('href','src','poster','data-src'):
                if el.get(k):add(el.get(k),el.get('rel') or el.tag+'@'+k)
            for k in ('srcset','imagesrcset','data-srcset'):
                for s in el.get(k,'').split(','):
                    if s.strip():add(s.strip().split()[0],k)
        for v in doc.xpath('//meta[@property="og:image" or @name="twitter:image" or @property="og:url" or @property="og:video"]/@content'):add(v,'social')
        for v in doc.xpath('//@style|//style/text()'):css(v,add)
        for v in doc.xpath('//script/text()'):
            for x in re.findall(r'https?://(?:www\.)?dronecleaning\.ca(?:/[A-Za-z0-9_.~%/?&=+-]*)?',v):add(x,'script')
            for x in re.findall(r'(?:/images/|/?_next/static/|static/chunks/)[A-Za-z0-9_.~%/+-]+\.(?:js|css|webp|jpg|jpeg|png|svg|woff2|gif|mp4|pdf)',v):add('/_next/'+x if x.startswith('static/') else '/'+x.lstrip('/'),'hydration')
    elif r['mime']=='text/css':css(p.read_text(),add)
    elif url.endswith('/robots.txt'):
        for x in re.findall('(?im)^sitemap: *(.*)$',p.read_text()):add(x.strip(),'robots')
    elif 'xml' in r['mime']:
        for x in re.findall('<loc>(.*?)</loc>',p.read_text()):add(html.unescape(x),'sitemap')
    elif url.endswith('/llms.txt'):
        for x in re.findall(r'https?://[^\s]+',p.read_text()):add(x,'llms')
    elif 'javascript' in r['mime'] and urlsplit(url).netloc==HOST:
        for x in re.findall(r'''["'`](/(?:images/|_next/static/)[A-Za-z0-9_.~%/+-]+\.(?:js|css|webp|jpg|jpeg|png|svg|woff2|gif|mp4|pdf))["'`]''',p.read_text()):add(x,'js')
def css(v,add):
    for x in re.findall(r'''(?:url\(\s*|@import\s+)['"]?([^'"\s)]+)''',v):add(x,'css')
def flush():
    for url,r in records.items():
        r['sources']=sorted(sources[url]);chain=[url]
        while records.get(chain[-1],{}).get('redirect') and len(chain)<10:
            dst=canon(records[chain[-1]]['redirect'])
            chain.append(dst)
            if dst in chain[:-1]:break
        r['final_url']=chain[-1]
        r['final_status']=records.get(chain[-1],{}).get('status')
    tmp=M.with_suffix('.tmp')
    tmp.write_text(json.dumps([records[k] for k in sorted(records)],indent=1,ensure_ascii=False)+'\n')
    tmp.replace(M)
def run():
    while True:
        todo=[u for u in sources if u not in records]
        if not todo:break
        print(len(todo),'to read, sample',todo[:3],flush=True)
        assert len(sources)<3000
        with concurrent.futures.ThreadPoolExecutor(3) as pool:
            for i,(r,b) in enumerate(pool.map(read,todo)):
                save(r,b)
                records[r['url']]=r
                if r['status']!=200:print(r['status'],r['url'],r.get('redirect'),flush=True)
                scan(r)
                if i%20==0:flush()
        flush()
    flush()
    print(Counter((r['kind'],r['status']) for r in records.values()),flush=True)
def main():
    BASE.mkdir(exist_ok=True)
    for r in list(records.values()):
        if r['status']==200 and urlsplit(r['url']).hostname=='www.'+HOST:r['kind']='mirror'
        if r['kind']=='page' and b'<!--$--><!--/$--></main>' in Path(r['path']).read_bytes() and b'<h1' not in Path(r['path']).read_bytes():r['kind']='soft404'
        scan(r)
    if not any('fonts.googleapis.com' in k for k in records):
        for x in ['/robots.txt','/','/sitemap.xml','/llms.txt','/icon.svg','/get-a-quote','/fr','/for-operators','/cost-comparison','/operators']:
            discover(x,'seed')
        run()
    browser_sheet=BASE/'original/fonts.googleapis.com/browser.css'
    if not browser_sheet.exists():
        sheet=next(u for u in records if u.startswith('https://fonts.googleapis.com/'))
        agent=UA.replace('Chrome/142','HeadlessChrome/159')
        r,b=read(sheet,extra={'User-Agent':agent})
        assert r['status']==200 and r['mime']=='text/css'
        browser_sheet.write_bytes(b)
        r.update(agent=agent,sources=['Browser stylesheet variant'],path=str(browser_sheet),final_url=sheet,final_status=200)
        (BASE/'negotiated.json').write_text(json.dumps([r],indent=1)+'\n')
    if browser_sheet.exists():css(browser_sheet.read_text(),lambda u,source:discover(u,'Chrome '+str(browser_sheet)))
    for r in records.values():
        if r['kind'] in ('page','asset','query','discovery') and urlsplit(r['url']).netloc==HOST:
            discover(r['url'].replace(ROOT,'https://www.'+HOST),'mirror parity '+r['url'])
    for x in ['/robots.txt','/','/sitemap.xml','/llms.txt','/icon.svg','/get-a-quote','/fr','/for-operators','/cost-comparison','/operators']:
        discover(x,'seed')
    run()
    paths=[urlsplit(x).path for x in re.findall('<loc>(.*?)</loc>',(BASE/'original'/HOST/'sitemap.xml').read_text())]
    cities=[x.split('/')[-1] for x in paths if x.startswith('/cities/')]
    for service in [x for x in paths if re.fullmatch(r'/(?:fr/)?services/[^/]+',x)]:
        for c in cities:discover(service+'/'+c,'service × city')
        discover(('/fr/soumission' if service.startswith('/fr/') else '/get-a-quote')+'?service='+service.split('/')[-1],'service selector')
    for slug in [x.split('/')[-1] for x in paths if re.fullmatch('/services/[^/]+',x)]+['multiple-services']:
        for form in ['/fr/soumission','/get-a-quote']:discover(form+'?service='+slug,'interactive quote')
    for x in ('http://dronecleaning.ca/','http://www.dronecleaning.ca/','https://www.dronecleaning.ca/','/sitemap_index.xml','/sitemap-index.xml','/llms-full.txt','/manifest.webmanifest','/favicon.ico','/feed.xml','/rss.xml','/en','/fr/','/index.html','/404','/services/window-cleaning/not-a-listed-city','/cities/toronto/window-cleaning','/industries/commercial-buildings/toronto','/fr/industries/immeubles-commerciaux/toronto'):
        discover(x,'discovery check')
    if Path('tools/additional.tsv').exists():
        for line in Path('tools/additional.tsv').read_text().splitlines():
            if line and not line.startswith('#'):discover(*line.split('\t'))
    run()
    for r in records.copy().values():
        if r['kind'] in ('page','asset','query','discovery') and urlsplit(r['url']).netloc==HOST:
            discover(r['url'].replace(ROOT,'https://www.'+HOST),'mirror parity '+r['url'])
    run()
    (BASE/'outbound.json').write_text(json.dumps({k:sorted(v) for k,v in sorted(external.items())},indent=1)+'\n')
if __name__=='__main__':main()
