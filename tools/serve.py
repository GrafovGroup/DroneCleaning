#!/usr/bin/env python3
"""Read-only loopback server for the preserved static export. No backend."""
import argparse
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import mimetypes
from pathlib import Path
import re
import shutil
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parents[1]
TYPES = {'.webp': 'image/webp', '.woff2': 'font/woff2', '.js': 'application/javascript',
         '.svg': 'image/svg+xml', '.xml': 'application/xml'}


class Preview(BaseHTTPRequestHandler):
    def log_message(self, *args):
        # Don't log query strings.
        pass

    def do_HEAD(self):
        self.do_GET()

    def do_GET(self):
        try:
            url = urlsplit(self.path)
            path = unquote(url.path)
        except ValueError:
            return self.send_error(400)
        root = self.server.root
        rules = self.server.rules
        target = None
        # Explicit /index.html was a 404 on the public site. Resolve directory
        # indexes internally only, preserving the original extensionless URLs.
        if (re.fullmatch(r'/[a-zA-Z0-9_/.-]*', path) and '..' not in path
                and '//' not in path and not path.endswith('/index.html')):
            f = root / path.lstrip('/')
            if f.is_dir():
                f = f / 'index.html'
            if f.is_file() and root in f.resolve().parents and (not path.endswith('/') or f.name == 'index.html'):
                target = f
        redirect = rules['paths'].get(path)
        if target and path != '/' and path.endswith('/') and rules.get('trailingSlash'):
            redirect = [rules['trailingSlash'], path.rstrip('/')]
        if redirect:
            code, dest = redirect
            self.send_response(code)
            self.send_header('Location', dest + (('?' + url.query) if url.query else ''))
            self.send_header('Content-Length', '0')
            self.end_headers()
            return
        file = target or root / '404.html'
        mime = TYPES.get(file.suffix) or mimetypes.guess_type(str(file))[0] or 'application/octet-stream'
        if mime.startswith('text/') or mime in ('application/javascript', 'application/xml'):
            mime += '; charset=utf-8'
        self.send_response(200 if target else 404)
        self.send_header('Content-Type', mime)
        self.send_header('Content-Length', str(file.stat().st_size))
        self.send_header('X-Content-Type-Options', 'nosniff')
        self.send_header('Cache-Control', 'no-store')
        self.end_headers()
        if self.command != 'HEAD':
            try:
                with file.open('rb') as f:
                    shutil.copyfileobj(f, self.wfile)
            except ConnectionError:
                pass


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('directory', nargs='?', type=Path, default=ROOT / 'site')
    parser.add_argument('--port', type=int, default=8000)
    args = parser.parse_args()
    if not all((args.directory / name).is_file() for name in ('404.html', 'index.html', 'interface-en.js')):
        parser.error('Build the site first with python3 tools/build.py')
    ThreadingHTTPServer.request_queue_size = 128
    with ThreadingHTTPServer(('127.0.0.1', args.port), Preview) as server:
        server.root = args.directory.resolve()
        server.rules = json.loads((ROOT / 'project/redirects.json').read_text('utf-8'))
        print(f'Local preview at http://127.0.0.1:{server.server_port}/', flush=True)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass


if __name__ == '__main__':
    main()
