"""Summarize the two independent re-reads using saved results only."""
import json,csv
from pathlib import Path
from urllib.parse import urlsplit
from collections import Counter
from verify import verify_capture,read
def reread(name):
    return {(x['representation'],x['url']):x for x in map(json.loads,Path('archive/'+name+'.jsonl').read_text().splitlines())}
total=verify_capture()
db={}
for group,rep in [('resources','GET'),('aliases','GET'),('flight','RSC'),('negotiated','Chrome')]:
    for r in read('archive/'+group+'.json'):
        db.setdefault((rep,r['url']),r)
next_reads=[reread(n) for n in ['recheck','confirmation']]
assert len(db)==total
counts=Counter()
with open('verification/live.csv','w',encoding='utf-8',newline='') as f:
    out=csv.writer(f)
    out.writerow(['representation','url','type','language','path','status','original_sha256','second_sha256','third_sha256','second_changes','third_changes','second_time','third_time'])
    for key,r in sorted(db.items()):
        a,b=[rows[key] for rows in next_reads]
        out.writerow([*key,r['kind'],r.get('language',''),r['path'],r['status'],r['sha256'],a['sha256'],b['sha256'],','.join(a['changes']),','.join(b['changes']),a['retrieved'],b['retrieved']])
        counts['total']+=1
        if not a['changes'] and not b['changes']:counts['exact']+=1
        if a['sha256']==b['sha256']==r['sha256']:counts['body_match']+=1
        if a['status']==b['status']==r['status']:counts['status_match']+=1
        if urlsplit(key[1]).hostname in ('dronecleaning.ca','www.dronecleaning.ca'):
            assert not a['changes'] and not b['changes'],key
            counts['first_party_all_fields_match']+=1
print(counts)
