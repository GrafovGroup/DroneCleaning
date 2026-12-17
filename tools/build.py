#!/usr/bin/env python3
"""Build the static website from project/ alone. No network or pip packages."""

import argparse
import html
import json
import re
import shutil
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[1]
PROJECT = ROOT / 'project'
SLOT = re.compile(r'{{(\w+)}}')


def read(file):
    return file.read_text(encoding='utf-8').rstrip()


def data(file):
    return json.loads(read(file))


def fill(template, fields):
    missing = set(SLOT.findall(template)) - fields.keys()
    extra = fields.keys() - set(SLOT.findall(template))
    if missing or extra:
        raise ValueError(f'Check placeholders. Missing {sorted(missing)}, unused {sorted(extra)}')
    return SLOT.sub(lambda m: fields[m[1]], template)


def page(route, page, routes):
    stem = page['source']
    lang = stem.split('/')[0]
    source = PROJECT / 'pages'
    templates = PROJECT / 'templates'
    head = read(source / (stem + '.head.html'))
    switches = {}
    for key, value in re.findall(r'hrefLang="(en|fr)-CA" href="([^"]+)"', head, re.I):
        target = urlsplit(html.unescape(value)).path or '/'
        if target not in routes:
            raise ValueError(f'Unknown translation {target} for {route}')
        switches[key.upper()] = html.escape(target)
    if switches.get(lang.upper()) != route:
        raise ValueError(f'Check translation metadata for {route}')
    header = fill(read(templates / f'header-{lang}.html'), switches)
    values = {}
    if page['layout'] == 'page':
        body = read(source / (stem + '.html'))
    else:
        name = page['layout'] + '-' + lang
        body = read(templates / (name + '.html'))
        values = {k: html.escape(v) for k, v in data(source / (stem + '.json')).items()}
    for n, schema in enumerate(data(source / (stem + '.schema.json')), start=1):
        raw = json.dumps(schema, ensure_ascii=False, separators=(',', ':')).replace('<', r'\u003c')
        values[f'schema{n}'] = f'<script type="application/ld+json">{raw}</script>'
    return fill(read(PROJECT / 'layout.html'), dict(
        LANG=lang, HEAD=head, HEADER=header, BODY=fill(body, values),
        FOOTER=read(templates / f'footer-{lang}.html'), NETWORK=read(templates / 'network.html')
    )) + '\n'


def scripts(output):
    # Only hand-written controls and reviewed, inert template strings go into the preview.
    ui = PROJECT / 'ui'
    shutil.copyfile(ui / 'local.css', output / 'local.css')
    for lang in ('en', 'fr'):
        fragments = {}
        for name in ('dropdown', 'drawer', 'close', 'mobile-network', 'success'):
            suffix = '' if name in ('close', 'mobile-network') else '-' + lang
            value = read(ui / (name + suffix + '.html'))
            if re.search(r'(?i)<script|\son\w+\s*=|javascript:', value):
                raise ValueError(f'Executable markup in {name}')
            fragments[name] = value
        fragments['prices'] = data(ui / f'prices-{lang}.json')
        script = "(() => {\n'use strict';\nconst ui = " + json.dumps(fragments, ensure_ascii=False, indent=2)
        script += ';\n' + read(ui / 'interface.js') + '\n})();\n'
        (output / f'interface-{lang}.js').write_text(script, encoding='utf-8')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output', type=Path, nargs='?', default=ROOT / 'site')
    args = parser.parse_args()
    output = args.output.resolve()
    if output in (ROOT, PROJECT) or PROJECT in output.parents:
        parser.error('Use a separate export directory')
    if output.exists() and any(output.iterdir()) and output != ROOT / 'site':
        parser.error('Custom destination must be empty')
    output.mkdir(parents=True, exist_ok=True)
    shutil.copytree(PROJECT / 'assets', output, dirs_exist_ok=True)
    scripts(output)
    routes = data(PROJECT / 'routes.json')
    for path, entry in routes.items():
        if not re.fullmatch(r'/|(?:/[a-z0-9-]+)+', path):
            raise ValueError(path)
        target = output / path[1:] / 'index.html'
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(page(path, entry, routes), encoding='utf-8')
    print(f'Built {len(routes)} pages at {output}')


if __name__ == '__main__':
    main()
