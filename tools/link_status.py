"""Check only the outbound landing pages themselves. Do not expand external sites."""
import requests, json, time, datetime
from urllib.parse import urlsplit,urljoin
from pathlib import Path
from capture import UA
results=[]
for url in sorted(list(json.loads(Path('archive/outbound.json').read_text()))+['https://dronecleaning-ca.vercel.app/']):
    assert urlsplit(url).path=='/' and url.startswith('https://')
    row={'url':url,'in_page':not url.startswith('https://dronecleaning-'),'when':datetime.datetime.now(datetime.timezone.utc).isoformat(timespec='seconds')}
    try:
        with requests.get(url,headers={'User-Agent':UA},allow_redirects=False,stream=True,timeout=12) as r:
            row['status']=r.status_code
            if r.is_redirect:row['location']=urljoin(url,r.headers['location']).split('?')[0]
            if b'DEPLOYMENT_NOT_FOUND' in next(r.iter_content(512),b''):row['result']='deployment missing'
    except requests.RequestException as e:row['result']=type(e).__name__
    results.append(row)
    print(row);time.sleep(.5)
Path('archive/outbound-status.json').write_text(json.dumps(results,indent=1)+'\n')
