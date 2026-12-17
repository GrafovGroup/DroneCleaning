"""Collect trailing slash redirects and server component representations.
Run from repository root after capture.py. No API or mutation requests.
"""
from capture import *

def collect(mode):
    packet=mode=='flight'
    file=BASE/(mode+'.json')
    old={x['url']:x for x in json.loads(file.read_text())} if file.exists() else {}
    rows=[]
    for url,r in sorted(records.items()):
        if not url.startswith(ROOT+'/') or r['kind'] not in (('page','query') if packet else ('page',)):continue
        if url==ROOT+'/' and not packet:continue
        if 'not-a-listed' in url:continue
        rows.append(url if packet else url+'/')
    def fetch(u):
        if u in old:return old[u]
        r,b=read(u,packet)
        r['sources']=['RSC: 1' if packet else 'slash alternate '+u[:-1]]
        r['final_url']=r['redirect'] or u
        r['final_status']=records.get(r['final_url'],r)['status']
        r['language']='fr' if urlsplit(u).path.startswith('/fr/') else 'en'
        if packet and '?' in u:
            p=BASE/'flight-query'/(sha(u.encode())[:24]+'.rsc')
            p.parent.mkdir(exist_ok=True)
            assert not p.exists() or p.read_bytes()==b
            p.write_bytes(b);r['path']=str(p)
        else:save(r,b,packet)
        return r
    with concurrent.futures.ThreadPoolExecutor(3) as pool:
        for i,r in enumerate(pool.map(fetch,rows)):
            old[r['url']]=r
            if i%75==0:
                print(mode,i,len(rows),flush=True)
                file.write_text(json.dumps(list(old.values()),indent=1)+'\n')
    file.write_text(json.dumps([old[k] for k in sorted(old)],indent=1)+'\n')
    print(mode,Counter((x['kind'],x['status'],x['mime']) for x in old.values()),flush=True)
if __name__=='__main__':
    for mode in sys.argv[1:] or ['aliases','flight']:collect(mode)
