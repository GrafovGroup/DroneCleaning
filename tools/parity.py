#!/usr/bin/env python3
"""Independently compare all archived HTML pages against a freshly built export.
Python 3.9+ and lxml. No execution of captured JavaScript or network requests.
"""
import argparse
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
from urllib.parse import urlsplit

from lxml import html

ROOT = Path(__file__).resolve().parents[1]
LINKS = ('//head/link[@rel="alternate" or @rel="canonical" or @rel="icon" or '
         '(@rel="preload" and @as="image")]')
LANG = '//header//a[normalize-space(.)="EN" or normalize-space(.)="FR"]'


def load(path):
    return html.fromstring(path.read_text(encoding='utf-8'))


def attrs(doc, selector):
    return [dict(n.attrib) for n in doc.xpath(selector)]


def ld_json(doc):
    return [json.loads(n.text) for n in doc.xpath('//script[@type="application/ld+json"]')]


def meaningful(s):
    # Keep inline spaces verbatim. Ignore indentation-only lines added to the templates.
    if s is None or ('\n' in s and not s.strip()):
        return ''
    return s


def body_text(doc):
    return ''.join(meaningful(x) for x in doc.xpath('//body//text()[not(ancestor::script)]'))


def tree(n):
    return (n.tag, dict(n.attrib), meaningful(n.text), [tree(c) for c in n], meaningful(n.tail))


def compare(row, folder):
    path = urlsplit(row['url']).path
    original = ROOT / row['path']
    rebuilt = folder / path.lstrip('/') / 'index.html'
    old, new = load(original), load(rebuilt)
    issues = []
    def check(label, ok):
        if not ok:
            issues.append(label)

    check('archive hash', sha256(original.read_bytes()).hexdigest() == row['sha256'])
    check('language', old.get('lang') == new.get('lang'))
    check('title', old.xpath('//title/text()') == new.xpath('//title/text()'))
    check('meta', attrs(old, '//meta') == attrs(new, '//meta[not(@http-equiv="Content-Security-Policy")]'))
    check('canonical, alternates, icon and image hints', attrs(old, LINKS) == attrs(new, LINKS))
    schema = ld_json(old)
    check('JSON-LD', schema == ld_json(new))
    original_text = body_text(old)
    check('body text', original_text == body_text(new))
    check('offline CSP', len(new.xpath('//meta[@http-equiv="Content-Security-Policy" '
          'and contains(@content,"connect-src \'none\'") and contains(@content,"form-action \'none\'")]')) == 1)
    client = new.xpath('//script[not(@type="application/ld+json")]')
    check('only local preview JS', len(client) == 1 and client[0].get('src') == '/interface-' + row['language'] + '.js')

    # The production header replaces one placeholder after hydration. Compute the
    # expected destination from the *original* metadata using the observed rule.
    desired = {el.get('hreflang')[:2].upper(): urlsplit(el.get('href')).path or '/'
               for el in old.xpath('//head/link[@hreflang and @hreflang!="x-default"]')}
    changes = []
    for a in old.xpath(LANG):
        target = desired[a.text_content().strip()]
        if a.get('href') != target:
            changes.append({'from': a.get('href'), 'to': target})
            a.set('href', target)
    check('two language links', len(old.xpath(LANG)) == len(new.xpath(LANG)) == 2)
    check('header and navigation', attrs(old, '//a') == attrs(new, '//a'))

    # Compare all body elements, nesting, attributes and text with a narrow
    # allowance for deliberate differences, after checking JSON-LD above.
    for doc in (old, new):
        for item in doc.xpath('//body//script|//body//comment()'):
            item.drop_tree()
    for placeholder in old.xpath('//body/div[@hidden and not(*) and not(normalize-space(.))]'):
        placeholder.drop_tree()
    for form in old.xpath('//form'):
        form.set('method', 'dialog')
    for node in new.xpath('//label/span[wbr]'):
        for br in node.xpath('./wbr'):
            br.drop_tag()
        node.drop_tag()
    check('body tree', tree(old.body) == tree(new.body))

    counts = dict(meta=len(old.xpath('//meta')), headings=len(old.xpath('//h1|//h2|//h3|//h4|//h5|//h6')),
                  links=len(old.xpath('//a')), images=len(old.xpath('//img')), svg=len(old.xpath('//svg')),
                  controls=len(old.xpath('//input|//button|//select|//textarea')), forms=len(old.xpath('//form')),
                  details=len(old.xpath('//details')), languageLinkChanges=len(changes), schemaBlocks=len(schema))
    return dict(path=path, lang=old.get('lang'), bodyTextSHA256=sha256(original_text.encode()).hexdigest(),
                counts=counts, languageLinkChanges=changes, issues=issues)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('export', nargs='?', type=Path, default=ROOT / 'site')
    parser.add_argument('report', nargs='?', type=Path, default=ROOT / 'verification/parity.json')
    args = parser.parse_args()
    records = json.loads((ROOT / 'archive/resources.json').read_text(encoding='utf-8'))
    records = sorted((r for r in records if r['kind'] == 'page'), key=lambda r: r['url'])
    expected = {urlsplit(r['url']).path for r in records}
    actual = {'/' + p.parent.relative_to(args.export).as_posix().removesuffix('.')
              for p in args.export.rglob('index.html')}
    if not expected or expected != actual:
        raise SystemExit(f'Page set mismatch. Missing {sorted(expected - actual)}, extra {sorted(actual - expected)}')
    results = [compare(row, args.export) for row in records]
    errors = {r['path']: r['issues'] for r in results if r['issues']}
    counts = Counter()
    for r in results:
        counts.update(r['counts'])
    report = dict(
        pages=len(results), matched=len(results) - len(errors), errors=errors,
        languages=Counter(r['lang'] for r in results), occurrences=counts,
        comparison='Original byte hashes, title, metadata, discovery and social tags, JSON-LD values, complete body tree and text.',
        exceptions=[
            'Ignore whitespace-only lines used for formatting and non-rendering comments.',
            'Omit runtime scripts and the empty framework container. Require offline CSP and local controls.',
            'Apply the published language-switch rule from hreflang before comparing every anchor.',
            'Allow only the dialog method and optional slash breaks on the two quote forms.',
            'Compare JSON-LD separately as parsed JSON. Runtime head scripts and remote style hints are not replayed.'
        ], results=results)
    args.report.parent.mkdir(exist_ok=True, parents=True)
    args.report.write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(json.dumps({k: v for k, v in report.items() if k in ('pages', 'matched', 'languages', 'occurrences')}))
    if errors:
        raise SystemExit(str(list(errors.items())[:5]))


if __name__ == '__main__':
    main()
