"""Unpack WHC zip into an ephemeral local Apache with HTTPS. macOS only.
Nothing leaves loopback. No PHP is loaded and no form is submitted.
"""
import csv
import hashlib
import http.client as http
import json
from pathlib import Path
import socket
import ssl
import subprocess
import tempfile
import time
import zipfile
from urllib.parse import urlsplit
from collections import Counter

ROOT=Path(__file__).resolve().parents[2]
ARCHIVE=ROOT/'DroneCleaning-WHC.zip'
WORK=ROOT/'work'
HOST='dronecleaning.ca'
ALIASES=json.loads((ROOT/'rebuild/aliases.json').read_text())
ROUTES=json.loads((ROOT/'project/routes.json').read_text())
MODULES='mpm_prefork unixd authz_core authz_host dir mime log_config rewrite headers ssl socache_shmcb'
LIB=Path('/usr/libexec/apache2')
def free_port():
    with socket.socket() as s:
        s.bind(('127.0.0.1',0))
        return s.getsockname()[1]

def run(tmp):
    with zipfile.ZipFile(ARCHIVE) as archive:
        assert not archive.testzip()
        assert all((tmp/f.filename).resolve().is_relative_to(tmp) for f in archive.infolist())
        archive.extractall(tmp)
    public=tmp/'dronecleaning.ca'
    hashed=set()
    for row in (tmp/'SHA256SUMS').read_text().splitlines():
        sha,name=row.split('  ',1)
        assert hashlib.sha256((tmp/name).read_bytes()).hexdigest()==sha,name
        hashed.add(name)
    assert hashed=={f.relative_to(tmp).as_posix() for f in tmp.rglob('*') if f.is_file() and f!=tmp/'SHA256SUMS'}
    assert not list(tmp.rglob('config.php')) and not list(public.rglob('*.sqlite'))
    assert not list(tmp.rglob('*.php'))
    assert (public/'assets/quote.js').is_file()
    assert 'https://formspree.io/f/xeaoyvbj' in (public/'.htaccess').read_text()
    assert 'https://formspree.io/f/xeaoyvbj' in ((public/'assets/quote.js').read_text()+(public/'get-a-quote/index.html').read_text())
    for slug in ['get-a-quote','fr/soumission']:
        assert 'data-delivery="configured"' in (public/slug/'index.html').read_text()
    cnf=tmp/'cert.cnf'
    cnf.write_text('[req]\ndistinguished_name=dn\nx509_extensions=extensions\nprompt=no\n[dn]\nCN=127.0.0.1\n[extensions]\nsubjectAltName=IP:127.0.0.1\nbasicConstraints=CA:TRUE\n')
    subprocess.run(['openssl','req','-x509','-newkey','rsa:2048','-config',str(cnf),'-nodes','-days','1','-keyout',str(tmp/'key'),'-out',str(tmp/'cert')],check=True,stderr=subprocess.PIPE)
    ctx=ssl.create_default_context(cafile=str(tmp/'cert'))
    secure,plain=free_port(),free_port()
    mods='\n'.join(f'LoadModule {n}_module {LIB}/mod_{n}.so' for n in MODULES.split())
    conf=tmp/'httpd.conf'
    conf.write_text(f'''ServerRoot "{tmp}"
{mods}
DefaultRuntimeDir "{tmp}"
PidFile "{tmp}/httpd.pid"
ErrorLog "{tmp}/test.log"
TypesConfig "/etc/apache2/mime.types"
ServerName localhost
StartServers 1
MaxRequestWorkers 4
MinSpareServers 1
MaxSpareServers 2
Listen 127.0.0.1:{plain}
Listen 127.0.0.1:{secure} https
DocumentRoot "{public}"
<Directory />
 Require all denied
</Directory>
<Directory "{public}">
 Require all granted
 AllowOverride All
 Options FollowSymLinks
 <FilesMatch "[.]php$">
 Require all denied
 </FilesMatch>
</Directory>
<VirtualHost 127.0.0.1:{secure}>
 ServerName dronecleaning.ca
 ServerAlias www.dronecleaning.ca
 SSLEngine On
 SSLCertificateFile "{tmp}/cert"
 SSLCertificateKeyFile "{tmp}/key"
</VirtualHost>
''')
    subprocess.run(['/usr/sbin/httpd','-t','-f',str(conf)],check=True)
    server=subprocess.Popen(['/usr/sbin/httpd','-DFOREGROUND','-f',str(conf)],start_new_session=True,stderr=subprocess.PIPE)
    counts=Counter()
    try:
        for _ in range(120):
            if server.poll() is not None:raise RuntimeError(server.stderr.read().decode())
            try:
                with socket.create_connection(('127.0.0.1',secure),timeout=1):break
            except OSError: time.sleep(.04)
        https=http.HTTPSConnection('127.0.0.1',secure,context=ctx,timeout=6)
        clear=http.HTTPConnection('127.0.0.1',plain,timeout=6)
        def check(path,status,group,dest=None,conn=https,host=HOST,file=None):
            conn.request('GET',path,headers={'Host':host})
            resp=conn.getresponse()
            body=resp.read()
            assert resp.status==status,(path,host,resp.status,status,resp.getheader('Location'))
            if dest:assert resp.getheader('Location')=='https://'+HOST+dest,(path,resp.getheader('Location'),dest)
            if file:assert body==file.read_bytes(),(path,'byte mismatch')
            if status==404:assert body==(public/'404.html').read_bytes(),path
            assert resp.getheader('Content-Security-Policy'),path
            counts[group]+=1
        for path in ROUTES:
            f=public/path.lstrip('/')/'index.html'
            check(path,200,'page',file=f)
            q='?ref=a%20b&lang=fr'
            if path!='/':check(path+'/'+q,308,'slash',path+q)
            check(path.rstrip('/')+'/index.html'+q,308,'index',path+q)
            check(path+q,301,'http',path+q,clear)
            check(path+q,301,'www',path+q,host='www.'+HOST)
        for old,new in ALIASES.items():
            for suffix in ('','/'):check(old+suffix+'?a=1',308,'alias',new+'?a=1')
        for f in public.rglob('*'):
            if f.is_file() and f.suffix not in ('.html','.php') and not f.name.startswith('.'):
                check('/'+f.relative_to(public).as_posix(),200,'asset',file=f)
        for row in csv.DictReader((ROOT/'seo/migration.csv').open()):
            url=urlsplit(row['url'])
            if row['kind']=='query':
                check(url.path+'?'+url.query,200,'quote',file=public/url.path[1:]/'index.html')
            if row['kind'] in ('error','soft404') and url.path not in ALIASES and url.path not in ('/apple-touch-icon.png','/favicon.ico','/index.html'):
                check(url.path,404,'missing')
        for path in ['/dronecleaning-mail/config.example.php.txt','/SHA256SUMS','/configuration','/private/notes','/does-not-exist']:
            check(path,404,'missing')
        https.close()
        clear.close()
    except Exception:
        if (tmp/'test.log').exists():print((tmp/'test.log').read_text()[-1100:])
        raise
    finally:
        if server.poll() is None:server.terminate()
        server.wait(timeout=5)
    result={'package':hashlib.sha256(ARCHIVE.read_bytes()).hexdigest(),'hashed':len(hashed),'requests':sum(counts.values()),'passed':dict(counts)}
    print(result)
    (WORK/'whc-qa.json').write_text(json.dumps(result,indent=2)+'\n')

if __name__=='__main__':
    with tempfile.TemporaryDirectory() as directory:run(Path(directory).resolve())
