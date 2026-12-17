"""Verify the shipped inventory and offline export, Python 3.9+, standard library.
Run from the checkout root, e.g. python3 tools/verify.py --export fresh.
"""
from pathlib import Path
import hashlib,json,sys,argparse,re,threading
from collections import Counter
from http.client import HTTPConnection
from urllib.parse import urlsplit
from serve import Preview,ThreadingHTTPServer
def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()
def read(p):
    return json.loads(Path(p).read_text('utf-8'))
def require(ok,detail):
    if not ok:raise ValueError(detail)
def manifest(f):
    data={}
    for line in Path(f).read_text('utf-8').splitlines():
        h,k=line.split('  ',1)
        require(k not in data and not Path(k).is_absolute() and '..' not in Path(k).parts,k)
        data[k]=h
    return data
def verify_capture():
    records={}
    totals=Counter()
    for group,rep in [('resources','GET'),('aliases','GET'),('negotiated','Chrome'),('flight','RSC')]:
        for r in read('archive/'+group+'.json'):
            p=Path(r['path'])
            require(sha(p)==r['sha256'] and p.stat().st_size==r['size'],p)
            key=rep,r['url']
            if key in records:require(r['sha256']==records[key]['sha256'],key)
            records[key]=r
    for (rep,url),r in records.items():
        totals[r['kind']]+=1
        if r['kind']=='mirror':
            require(r['sha256']==records['GET',url.replace('www.','')]['sha256'],url)
    require(totals['page']==298 and totals['flight']==318 and totals['mirror']==386,totals)
    for name in ['recheck','confirmation']:
        seen=set()
        for line in Path('archive/'+name+'.jsonl').read_text('utf-8').splitlines():
            v=json.loads(line)
            k=v['representation'],v['url']
            require(k not in seen,k)
            seen.add(k)
            a=records[k]
            require([c for c in ('status','sha256','redirect','mime') if a.get(c)!=v.get(c)]==v['changes'],k)
            if 'sha256' in v['changes']:require(sha(Path(v['path']))==v['sha256'],v['path'])
        require(seen==records.keys(),name)
    for r in read('reference/screens.json'):
        p=Path('reference') / r['file']
        require(p.stat().st_size==r['bytes'] and sha(p)==r['sha256'],p)
    for r in read('reference/layouts.json'):
        if 'dom' in r:require(sha(Path(r['dom']))==r['domSHA256'],r['dom'])
    for r in read('reference/network.json')+read('reference/calculator-network.json'):
        if 'sha256' in r:require(any(r['sha256']==v['sha256'] and v['url']==r['url'] for v in records.values()),r['url'])
    return len(records)
def verify_export(root):
    expected=manifest('verification/export.sha256')
    files={p.relative_to(root).as_posix():sha(p) for p in root.rglob('*') if p.is_file()}
    require(expected==files, 'export missing, changed or extra files '+str(sorted(set(files.items())^set(expected.items()))[:5]))
    paths=read('project/routes.json')
    saved={urlsplit(r['url']).path:r for r in read('archive/resources.json') if r['kind']=='page'}
    require(paths.keys()==saved.keys(),'page path mismatch')
    with ThreadingHTTPServer(('127.0.0.1',0),Preview) as server:
        server.root=root.resolve()
        server.rules=read('project/redirects.json')
        thread=threading.Thread(target=server.serve_forever,daemon=True);thread.start()
        checks=Counter()
        def check(path,code,h=None,location=None):
            client=HTTPConnection('127.0.0.1',server.server_port,timeout=8)
            client.request('GET',path)
            res=client.getresponse();data=res.read()
            require(res.status==code and res.getheader('Location')==location,(path,res.status,code))
            if h:require(hashlib.sha256(data).hexdigest()==h,path)
            client.close();checks[code]+=1
        for file,h in files.items():
            route='/'+file
            if route.endswith('/index.html'):route=route[:-11] or '/'
            check(route,200,h)
        for r in read('archive/aliases.json'):
            check(urlsplit(r['url']).path,r['status'],location=urlsplit(r['redirect']).path)
        for r in read('archive/resources.json'):
            u=urlsplit(r['url'])
            if r['kind']=='query':
                check(u.path+'?'+u.query,200,files[u.path[1:]+'/index.html'])
            elif r['kind'] in ('soft404','error'):
                check(u.path,404,files['404.html'])
        check('/icon.svg?icon.b6272a47.svg',200,files['icon.svg'])
        server.shutdown();thread.join()
    return {'files':len(files),'pages':len(saved),'loopback_checks':dict(checks)}
def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--export',type=Path,default=Path('site'))
    parser.add_argument('--export-only',action='store_true')
    args=parser.parse_args()
    if not args.export_only:
        sums=manifest('SHA256SUMS')
        for f,h in sums.items():
            p=Path(f)
            require(not p.is_symlink() and sha(p)==h,f)
        print('Verified',len(sums),'listed files and',verify_capture(),'captured responses')
    print(json.dumps(verify_export(args.export),sort_keys=True))
if __name__=='__main__':main()
