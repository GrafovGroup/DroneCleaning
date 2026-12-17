#!/usr/bin/env python3
"""Optional re-import of the archived December 2026 HTML into a *new* project.

This strips application scripts without executing them. Reuse the reviewed UI
fragments, local controls and shared shell from project/. Normal builds never
run this program or read from the archive. Python 3.9+, standard library only.
"""
import argparse
import collections
import hashlib
import html
import json
from pathlib import Path
import re
import shutil

ROOT = Path(__file__).resolve().parents[1]
ORIGINAL = ROOT / "archive/original"
SOURCE = ORIGINAL / "dronecleaning.ca"
SCHEMA = re.compile(r'<script type="application/ld\+json">(.*?)</script>', re.S)
SCRIPT = re.compile(r'<script\b[^>]*>.*?</script>', re.S)
SWITCH = re.compile(r'href="[^"]+"( class="px-2 py-1 rounded-full transition-colors [^"]+">)(EN|FR)</a>')


def put(file, value):
    file.parent.mkdir(parents=True, exist_ok=True)
    if not isinstance(value, str):
        value = json.dumps(value, ensure_ascii=False, indent=2)
    with file.open("x", encoding="utf-8") as f:
        f.write(value.rstrip() + "\n")


def lines(value):
    # Insert newlines only at block boundaries. Avoid changing inline whitespace.
    return re.sub(r'(?<=>)(?=<(?:/?(?:article|section|header|footer|nav|ul|ol|table|tbody|thead|tr|form)|h[1-6]|li|p|div)\b)', '\n', value)


def extract(source, lang):
    schemas = []
    def retain_schema(match):
        schemas.append(json.loads(match.group(1)))
        return '{{schema' + str(len(schemas)) + '}}'
    source = SCRIPT.sub('', SCHEMA.sub(retain_schema, source))
    source = re.sub(r'<!--.*?-->', '', source, flags=re.S)
    head, rest = source.split('</head>')
    head = head.split('<head>')[1]
    head = re.sub(r'<meta (?:charSet|name="viewport")[^>]*>|<link [^>]*(?:as="script"|rel="stylesheet"|fonts\.|rel="preconnect")[^>]*>', '', head)
    head = head.replace('><', '>\n<')
    assert 'fonts.' not in head and '<script' not in head
    if 'lang="' + lang + '-CA"' not in source:
        raise ValueError("unexpected language")
    rest = rest.split('id="main" class="pt-16">')
    assert len(rest) == 2
    header = rest[0][rest[0].index('<a href="#main"'):].split('<main')[0]
    header, replaced = SWITCH.subn(lambda m: 'href="{{' + m[2] + '}}"' + m[1] + m[2] + '</a>', header)
    assert replaced == 2
    main, bottom = rest[1].split('</main>')
    assert main.count('{{schema') == len(schemas) and schemas
    assert bottom.startswith('<footer') and bottom.endswith('</body></html>')
    footer, network = bottom[:-len('</body></html>')].split('</footer>')
    main = main.replace('<form ', '<form method="dialog" ')
    # Offer optional breaks at slashes without changing text or field values.
    main = re.sub(r'(<input type="radio"[^>]+>)([^<>/]+)/([^<>/]+)</label>',
                  r'\1<span>\2/<wbr>\3</span></label>', main)
    return head, main, schemas, header, footer + '</footer>', network


def template_family(route):
    for prefix, name in [(r'/services/[^/]+/[^/]+', 'service-city'),
                         (r'/(?:villes|cities)/[^/]+', 'city'),
                         (r'/(?:blog|blogue)/[^/]+', 'article')]:
        if re.fullmatch(r'(?:/fr)?' + prefix, route):
            return name


def fields(body):
    """Isolate editable copy and URLs in recurring layouts, leaving styling intact."""
    counts = collections.Counter()
    data = {}
    def slot(m):
        key = m[1]
        text = m[2]
        if not key:
            key = re.findall(r'<([a-z0-9]+)\b', body[:m.start()])[-1]
            if key == 'path':
                key = 'icon_label'
            text = m[3]
        counts[key] += 1
        name = key + '_' + str(counts[key])
        data[name] = html.unescape(text)
        tag = '{{' + name + '}}'
        return (key + '="' + tag + '"') if m[1] else tag
    return re.sub(r'(href|src|alt)="([^"]*)"|(?<=>)([^<>]+)(?=<)', slot, body), data


def pages(output, records):
    shared = {}
    routes = {}
    # Use the reviewed canonical page set, excluding www mirrors, soft 404s and queries.
    for record in sorted(records.values(), key=lambda r: r['url']):
        if record['kind'] != 'page':
            continue
        path = ROOT / record['path']
        route = '/' + path.relative_to(SOURCE).as_posix()[:-len('index.html')].rstrip('/')
        if record['url'] != 'https://dronecleaning.ca' + route:
            raise ValueError(f"Unexpected page path {path}")
        raw = path.read_text('utf-8')
        lang = 'fr' if route.split('/')[1] == 'fr' else 'en'
        stem = lang + '/' + ((route[3:] if lang == 'fr' else route).lstrip('/') or 'home')
        dest = output / 'pages'
        head, body, schema, header, footer, network = extract(raw, lang)
        for name, content in [(f'header-{lang}', header), (f'footer-{lang}', footer), ('network', network)]:
            if shared.setdefault(name, content) != content:
                raise ValueError(f"Unexpected template variation in {route}, {name}")
        family = template_family(route)
        if family:
            name = family + '-' + lang
            template, data = fields(body)
            if shared.setdefault(name, template) != template:
                raise ValueError(f"Unexpected template variation in {route}, {name}")
            put(dest / (stem + '.json'), data)
        else:
            put(dest / (stem + '.html'), lines(body))
        put(dest / (stem + '.head.html'), head)
        put(dest / (stem + '.schema.json'), schema)
        routes[route] = {'source': stem, 'layout': family or 'page'}
    for name, content in shared.items():
        put(output / 'templates' / (name + '.html'), lines(content))
    put(output / 'routes.json', dict(sorted(routes.items())))


def assets(output, records):
    target = output / 'assets'
    target.mkdir()
    shutil.copytree(SOURCE / 'images', target / 'images')
    for name in ['robots.txt', 'llms.txt', 'sitemap.xml', 'icon.svg']:
        shutil.copyfile(SOURCE / name, target / name)
    assert (SOURCE / 'icon.svg').read_bytes() == (SOURCE / 'icon-versioned.svg').read_bytes()
    error = (ROOT / records['https://dronecleaning.ca/404']['path']).read_text('utf-8')
    error = re.sub(r'<link [^>]*as="script"[^>]*>|<!--.*?-->', '', SCRIPT.sub('', error))
    put(target / '404.html', error)
    style, = (SOURCE / '_next/static/chunks').glob('*.css')
    shutil.copyfile(style, target / 'original.css')
    fonts = (ORIGINAL / 'fonts.googleapis.com/browser.css').read_text('utf-8')
    shutil.copytree(ROOT / 'docs/licenses', target / 'fonts')
    for remote in sorted(set(re.findall(r'https://fonts\.gstatic\.com/[^)]+', fonts))):
        asset = records[remote]
        payload = (ROOT / asset['path']).read_bytes()
        assert payload.startswith(b'wOF2') and hashlib.sha256(payload).hexdigest() == asset['sha256']
        name = 'fonts/' + asset['sha256'][:24] + '.woff2'
        (target / name).write_bytes(payload)
        fonts = fonts.replace(remote, '/' + name)
    assert 'https://' not in fonts
    put(target / 'fonts.css', fonts)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output', type=Path, help='New directory for a fresh import')
    output = parser.parse_args().output.resolve()
    output.mkdir(parents=True)
    records = {a['url']: a for a in json.loads((ROOT / 'archive/resources.json').read_text('utf-8'))}
    pages(output, records)
    assets(output, records)
    shutil.copytree(ROOT / 'project/ui', output / 'ui')
    for name in ('layout.html', 'redirects.json'):
        shutil.copyfile(ROOT / 'project' / name, output / name)


if __name__ == '__main__':
    main()
