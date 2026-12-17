"""Validate preserved visual and executable assets without running any site code."""
from pathlib import Path
from collections import Counter,defaultdict
from urllib.parse import urlsplit
from fontTools.ttLib import TTFont
from PIL import Image
import xml.etree.ElementTree as ET
import json,re,csv,hashlib
from verify import read,sha,require

rows=read('archive/resources.json')
idx={r['url']:r for r in rows}
apex='https://dronecleaning.ca'
assets=[r for r in rows if r['kind']=='asset']+read('archive/negotiated.json')
local={sha(p):str(p) for p in Path('site').rglob('*') if p.is_file()}
inventory=[]; svgs=Counter(); inline=0
icon_dir=Path('archive/inline-svg');icon_dir.mkdir(exist_ok=True)
origins={}
def font(p):
    with TTFont(p) as f:
        for t in f.keys():
            if t!='GlyphOrder':f[t]
        return f['name'].getDebugName(1),len(f.getBestCmap())
for r in assets:
    p=Path(r['path']);u=r['url'];h=sha(p);require(h==r['sha256'],p)
    kind=r['mime']
    x=dict(url=u,file=str(p),sha256=h,size=p.stat().st_size,reported_mime=kind,export=local.get(h,''),sources=len(r['sources']))
    if p.suffix=='.woff2':
        family,count=font(p)
        x.update(type='woff2',detail=family,glyphMappings=count)
    elif p.suffix=='.webp':
        with Image.open(p) as im:
            im.load();require(im.format=='WEBP',u)
            x.update(type='webp',width=im.width,height=im.height,detail=im.mode)
        require(x['export'],u)
    elif p.suffix=='.svg':
        xml=ET.parse(p).getroot()
        require(xml.tag.endswith('svg') and x['export'],u)
        x.update(type='svg',detail=xml.get('viewBox'))
    elif p.suffix=='.css':
        links=re.findall(r'url\(([^)]+)\)',p.read_text())
        for link in links:require(link.strip('"\'') in idx,link)
        x.update(type='css',detail=f'{len(links)} url references')
    elif p.suffix=='.js':
        p.read_text('utf-8');x.update(type='javascript')
    else:raise ValueError(p)
    inventory.append(x)
for name in ('original.css','robots.txt','sitemap.xml','llms.txt','icon.svg'):
    expected=next(r for r in assets if r['url'].startswith(apex) and r['mime']=='text/css') if name=='original.css' else idx[apex+'/'+name]
    require(sha(Path('site')/name)==expected['sha256'],name)
browser=Path('archive/original/fonts.googleapis.com/browser.css').read_text()
for u in set(re.findall(r'url\((https:[^)]+)\)',browser)):
    r=idx[u]
    require(r['sha256'] in local,u)
    browser=browser.replace(u,'/'+local[r['sha256']].split('/',1)[1])
require(browser.strip()==Path('site/fonts.css').read_text().strip(),'Chrome font mapping')
raw_media=Counter()
uncovered=set()
for r in rows+read('archive/flight.json'):
    if r['kind'] not in ('page','query','flight'):continue
    s=Path(r['path']).read_text()
    if r['kind']=='page':
        for m in re.findall(r'<svg\b.*?</svg>',s,re.S):
            fingerprint=hashlib.sha256(m.encode()).hexdigest()
            if fingerprint not in svgs:
                ET.fromstring(m)
                (icon_dir/(fingerprint+'.svg')).write_text(m,encoding='utf-8')
                origins[fingerprint]=r['url']
            svgs[fingerprint]+=1;inline+=1
        raw_media.update({k:len(re.findall(pat,s,re.I)) for k,pat in [('srcset',r'\bsrcset='),('video',r'<video\b'),('source',r'<source\b'),('audio',r'<audio\b'),('download',r'\sdownload[ =>]'),('pdf',r'\.pdf\b')]})
    for path in re.findall(r'/(?:images|_next/static)/[A-Za-z0-9_/.%-]+\.(?:css|js|webp|png|jpg|woff2?|jpeg|gif|svg|pdf|mp4)',s):
        if apex+path not in idx:uncovered.add(path)
require(not uncovered,uncovered)
with (icon_dir/'inventory.csv').open('w',encoding='utf-8',newline='') as f:
    writer=csv.writer(f)
    writer.writerow(['file','occurrences','example_url'])
    for key,count in svgs.most_common():writer.writerow([key+'.svg',count,origins[key]])
for r in read('reference/screens.json'):
    with Image.open(Path('reference')/r['file']) as im:
        require(im.size==(r['width'],r['height']),r['file']);im.verify()
variants=[]
for p in sorted(Path('archive/variants').glob('*')):
    require(sha(p)==p.name,p)
    if p.read_bytes()[:4]==b'wOF2':variants.append([p.name,*font(p)])
    else:require(p.name in {x['sha256'] for x in inventory},p)
with open('archive/assets.csv','w',encoding='utf-8',newline='') as output:
    w=csv.DictWriter(output,fieldnames=['url','type','file','size','sha256','reported_mime','export','width','height','detail','glyphMappings','sources'])
    w.writeheader();w.writerows(inventory)
summary=dict(assets=Counter(r['type'] for r in inventory),distinctBodies=len(set(r['sha256'] for r in inventory)),svgInstances=inline,distinctInlineSVG=len(svgs),html=raw_media,extraFontBodies=variants,unresolvedAssetReferences=sorted(uncovered))
Path('verification/assets.json').write_text(json.dumps(summary,indent=1)+'\n')
print(summary)
