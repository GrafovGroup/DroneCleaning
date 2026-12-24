#!/usr/bin/env python3
"""Loopback only. Restrict the preview to static files in the new export."""
from http.server import SimpleHTTPRequestHandler,ThreadingHTTPServer
from urllib.parse import urlsplit,unquote
import re
from build import WORK,CSP,ALIASES

PUBLIC=(WORK/'public').resolve()
class Preview(SimpleHTTPRequestHandler):
    def log_message(self,*args):
        pass
    def end_headers(self):
        self.send_header('Content-Security-Policy',CSP)
        self.send_header('Cache-Control','no-store')
        self.send_header('X-Robots-Tag','noindex, nofollow')
        self.send_header('X-Content-Type-Options','nosniff')
        self.send_header('Referrer-Policy','no-referrer')
        super().end_headers()
    def send_head(self):
        req=urlsplit(self.path)
        path=unquote(req.path)
        if re.fullmatch('/[a-zA-Z0-9_/.-]*',path) and '/.' not in path and '//' not in path:
            if path.endswith('/index.html'):path=path[:-10]
            clean=path.rstrip('/') or '/'
            clean=ALIASES.get(clean,clean)
            candidate=(PUBLIC/clean[1:]).resolve()
            if candidate==PUBLIC or PUBLIC in candidate.parents:
                if (candidate/'index.html').is_file():
                    if req.path!=clean:
                        self.send_response(308)
                        self.send_header('Location',clean+('?' + req.query if req.query else ''))
                        self.send_header('Content-Length','0')
                        self.end_headers()
                        return
                    self.path=clean.rstrip('/')+'/index.html'
                    return super().send_head()
                if candidate.is_file() and req.path==clean and candidate.suffix not in ('.php','.html'):
                    return super().send_head()
        file=PUBLIC/'404.html'
        self.send_response(404)
        self.send_header('Content-type','text/html; charset=utf-8')
        self.send_header('Content-Length',str(file.stat().st_size))
        self.end_headers()
        return file.open('rb')
    def __init__(self,*args,**kwargs):
        super().__init__(*args,directory=str(PUBLIC),**kwargs)

if __name__=='__main__':
    if not (PUBLIC/'index.html').exists():raise SystemExit('Run python3 rebuild/build.py first.')
    print('Previewing http://127.0.0.1:8173/',flush=True)
    ThreadingHTTPServer.request_queue_size=128
    ThreadingHTTPServer(('127.0.0.1',8173),Preview).serve_forever()
