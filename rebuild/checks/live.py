"""Verify the public release using normal DNS, trusted TLS and read-only requests.

Run from the project root with the WHC package in place. No requests to external
form or mail services and no redirects followed.
"""
import argparse
import concurrent.futures
import hashlib
import http.client as http
import json
import ssl
import threading
import time
import zipfile
from pathlib import Path

HOST='dronecleaning.ca'
ROOT=Path(__file__).resolve().parents[2]
OUTPUT=ROOT/'work/release'
TLS=ssl.create_default_context()
thread_state=threading.local()

def origins():
    results={}
    for h in [HOST,'www.'+HOST]:
        for secure in (False,True):
            key=('https://' if secure else 'http://')+h
            conn=http.HTTPSConnection(h,context=TLS,timeout=12) if secure else http.HTTPConnection(h,timeout=12)
            try:
                conn.request('GET','/',headers={'User-Agent':'DroneCleaning.ca deployment verification'})
                res=conn.getresponse()
                body=res.read()
                if secure and h==HOST:
                    assert res.status==200 and b'Exterior cleaning' in body,('homepage',res.status)
                else:
                    assert res.status in (301,308) and res.getheader('Location')=='https://'+HOST+'/',('redirect',res.status)
                results[key]=res.status
            except Exception as ex:
                results[key]=str(ex)
            finally:
                conn.close()
    return results

def routes():
    entries={}
    with zipfile.ZipFile(ROOT/'DroneCleaning-WHC.zip') as z:
        for f in z.namelist():
            if f.startswith(HOST+'/') and not f.endswith('/') and not f.endswith('.htaccess'):
                path=f[len(HOST):]
                if path.endswith('/index.html'):path=path[:-11] or '/'
                entries[path]=hashlib.sha256(z.read(f)).hexdigest()
    pairs=json.loads((ROOT/'rebuild/aliases.json').read_text())
    jobs=[(k,200,None,entries[k]) for k in entries if k!='/404.html']
    for path in ['/get-a-quote?service=window-cleaning','/fr/soumission?service=nettoyage-vitres','/get-a-quote?intent=operator']:
        jobs.append((path,200,None,entries[path.split('?')[0]]))
    for p,t in pairs.items():jobs.append((p+'?ref=test',308,t+'?ref=test',None))
    for p in ['/fr','/services/window-cleaning/toronto','/fr/services/nettoyage-vitres','/get-a-quote','/fr/soumission']:
        jobs.append((p+'/?ref=test',308,p+'?ref=test',None))
    for p in ['/services/window-cleaning/not-a-listed-city','/404']:
        jobs.append((p,404,None,entries['/404.html']))
    return jobs

def check(job):
    path,status,target,digest=job
    for attempt in range(3):
        try:
            if not hasattr(thread_state,'conn'):
                thread_state.conn=http.HTTPSConnection(HOST,context=TLS,timeout=15)
            conn=thread_state.conn
            conn.request('GET',path,headers={'User-Agent':'DroneCleaning.ca deployment verification','Accept-Encoding':'identity'})
            res=conn.getresponse()
            body=res.read()
            assert res.status==status,('HTTP',res.status,res.getheader('Location'))
            if digest:
                assert hashlib.sha256(body).hexdigest()==digest,('body mismatch',len(body))
                if status==200 and path in ('/','/fr','/get-a-quote','/fr/soumission'):
                    assert 'https://formspree.io/f/xeaoyvbj' in res.getheader('Content-Security-Policy','')
                    assert 'noindex' not in res.getheader('X-Robots-Tag','')
            if target:assert res.getheader('Location')=='https://'+HOST+target,res.getheader('Location')
            time.sleep(.10)
            return None
        except Exception as exc:
            if hasattr(thread_state,'conn'):
                thread_state.conn.close()
                del thread_state.conn
            if attempt==2:return [path,str(exc)]
            time.sleep(.5)

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--status',action='store_true',help='Check only the four HTTP and HTTPS roots')
    args=parser.parse_args()
    OUTPUT.mkdir(exist_ok=True,parents=True)
    result={'utc':time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime()),'origins':origins()}
    print(result)
    (OUTPUT/'https.json').write_text(json.dumps(result,indent=2)+'\n')
    if any(isinstance(x,str) for x in result['origins'].values()):raise SystemExit(1)
    if not args.status:
        jobs=routes()
        with concurrent.futures.ThreadPoolExecutor(3) as pool:
            errors=[r for r in pool.map(check,jobs) if r]
        result.update(checks=len(jobs),matches=len(jobs)-len(errors),errors=errors)
        (OUTPUT/'whc-live.json').write_text(json.dumps(result,indent=2)+'\n')
        print(len(jobs),'checks,',len(errors),'failures')
        if errors:raise SystemExit(1)
