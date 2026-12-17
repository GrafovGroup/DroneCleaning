"""Fresh HTTP client, cache bypass, independent reads of every public capture.
Run in a scratch checkout. Never overwrites any original. No delivery requests.
"""
from capture import UA,allowed,sha,BASE
import json, sys, time, datetime, threading, re, concurrent.futures
from pathlib import Path
from urllib.parse import urlsplit,urljoin
from collections import Counter
import requests

def inventory():
    todo={}
    for name in ('resources','aliases','negotiated','flight'):
        rows=json.loads((BASE/(name+'.json')).read_text())
        if name=='flight':assert len(rows)==318
        for r in rows:
            rep={'negotiated':'Chrome','flight':'RSC'}.get(name,'GET')
            todo.setdefault((rep,r['url']),r)
    return todo

def fetch(item):
    (rep,url),orig=item
    u=urlsplit(url)
    assert u.netloc in allowed and u.scheme in ('http','https') and not u.path.startswith('/api/')
    if not hasattr(local,'client'):local.client=requests.Session()
    h={'User-Agent':orig.get('agent',UA),'Cache-Control':'no-cache','Accept-Encoding':'identity','Accept-Language':'en-CA,en;q=0.9,fr;q=0.8'}
    if rep=='RSC':h['RSC']='1'
    for i in range(4):
        time.sleep(.22)
        try:
            resp=local.client.get(url,headers=h,allow_redirects=False,timeout=(10,35))
            if resp.status_code in [429,500,502,503,504] and i<3:
                time.sleep(5*(2**i));continue
            break
        except requests.RequestException:
            if i==3:raise
            time.sleep(2**i)
    b=resp.content
    row=dict(url=url,representation=rep,status=resp.status_code,sha256=sha(b),size=len(b),
             redirect=urljoin(url,resp.headers['Location']) if resp.is_redirect else None,
             mime=resp.headers.get('Content-Type','').split(';')[0],
             retrieved=datetime.datetime.now(datetime.timezone.utc).isoformat(timespec='seconds'))
    row['changes']=[k for k in ('status','sha256','redirect','mime') if orig.get(k)!=row[k]]
    if row['sha256']!=orig['sha256']:
        file=BASE/'variants'/row['sha256']
        file.parent.mkdir(exist_ok=True)
        file.write_bytes(b)
        row['path']=str(file)
    return row

local=threading.local()
def run(name,reverse):
    db=inventory()
    result=BASE/(name+'.jsonl')
    existing={}
    if result.exists():
        for line in result.read_text().splitlines():
            r=json.loads(line);existing[r['representation'],r['url']]=r
    jobs=[(k,db[k]) for k in sorted(db,reverse=reverse) if k not in existing]
    with concurrent.futures.ThreadPoolExecutor(3) as pool, result.open('a') as output:
        for i,r in enumerate(pool.map(fetch,jobs)):
            existing[r['representation'],r['url']]=r
            output.write(json.dumps(r,ensure_ascii=False)+'\n')
            if i%50==0:
                output.flush()
                print(name,i,len(jobs),Counter(tuple(r['changes']) for r in existing.values()),flush=True)
    print(name,len(existing),Counter(tuple(r['changes']) for r in existing.values()),flush=True)

if __name__=='__main__':
    for i,name in enumerate(sys.argv[1:] or ('recheck','confirmation')):
        assert name.isidentifier()
        local=threading.local()
        run(name,bool(i%2))
