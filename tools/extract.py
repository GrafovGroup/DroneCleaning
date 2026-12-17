#!/usr/bin/env python3
"""Rebuild or byte-check the DroneCleaning.ca public editorial and SEO extracts.
Reads files in archive/ only. Never evaluates archived code or visits live URLs.
Python >=3.9 with lxml and Pillow. Run from the repository root.
"""

import argparse
import csv
import hashlib
import io
import json
import re
import xml.etree.ElementTree as ET
from collections import Counter, defaultdict, deque
from functools import lru_cache
from html import escape
from pathlib import Path
from urllib.parse import unquote, urldefrag, urljoin, urlsplit

import lxml.html
from PIL import Image

HOST = "dronecleaning.ca"
ORIGIN = "https://" + HOST
ORIGINAL = Path("archive/original") / HOST
LANGS = ["en", "fr"]
TEMPLATES = {
    "services": "service",
    "cities": "city",
    "villes": "city",
    "industries": "industry",
    "blog": "article",
    "blogue": "article",
}
INTENT = {
    "home": "National network and quote entry",
    "directory": "Browse by service, industry, city or article",
    "service": "Compare benefits, rates and service details",
    "industry": "Evaluate a cleaning solution for this property type",
    "city": "Find local coverage and services",
    "local-service": "Request this service in the named city",
    "article": "Research a question or case study",
    "quote": "Request a price for a property",
    "calculator": "Compare costs by method, floor count and area",
    "technology": "Understand equipment and procedure",
    "compliance": "Review safety and certification claims",
    "operators": "Find an operator by city",
    "recruitment": "Apply to join the network",
    "legal": "Review privacy or terms",
}


def topic(path):
    words = path.strip("/").split("/")
    if words[0] == "fr":
        words = words[1:]
    if not words or not words[0]:
        return "home"
    if words[0] in TEMPLATES:
        if len(words) == 1:
            return "directory"
        return "local-service" if len(words) == 3 else TEMPLATES[words[0]]
    return {
        "get-a-quote": "quote",
        "soumission": "quote",
        "technology": "technology",
        "technologie": "technology",
        "cost-comparison": "calculator",
        "comparaison-couts": "calculator",
        "compliance": "compliance",
        "conformite": "compliance",
        "operators": "operators",
        "operateurs": "operators",
        "for-operators": "recruitment",
        "pour-operateurs": "recruitment",
        "privacy": "legal",
        "terms": "legal",
        "confidentialite": "legal",
        "conditions": "legal",
    }[words[0]]


def digest(b):
    return hashlib.sha256(b).hexdigest()


def compact(obj):
    return json.dumps(obj, ensure_ascii=False, separators=(",", ":"))


class Output:
    def __init__(self, root, check):
        self.root, self.check = root, check
        self.manifest = {}

    def write(self, path, text):
        assert (
            path.startswith(("content/", "seo/"))
            and ".." not in Path(path).parts
            and path not in self.manifest
        )
        target = self.root / path
        b = text.encode("utf-8")
        if self.check:
            if target.read_bytes() != b:
                raise ValueError(f"Extract differs from {target}")
        else:
            target.parent.mkdir(exist_ok=True, parents=True)
            target.write_bytes(b)
        self.manifest[path] = {"bytes": len(b), "sha256": digest(b)}

    def json(self, path, obj):
        self.write(path, json.dumps(obj, ensure_ascii=False, indent=2) + "\n")

    def csv(self, path, rows, fields=None):
        rows = list(rows)
        fp = io.StringIO(newline="")
        w = csv.DictWriter(fp, fieldnames=fields or list(rows[0]), lineterminator="\n")
        w.writeheader()
        for row in rows:
            w.writerow({k: compact(v) if isinstance(v, (list, dict)) else v for k, v in row.items()})
        fp.seek(0)
        assert len(list(csv.DictReader(fp))) == len(rows)
        self.write(path, fp.getvalue())


class Literal:
    """Tiny data-only decoder for this build's minified arrays and objects.
    Bare icon components remain identifiers. Only explicitly mapped constants expand.
    Unknown syntax fails closed and cannot execute.
    """

    number = re.compile(r"-?(?:\d+\.?\d*|\.\d+)(?:[eE][+-]?\d+)?")
    name = re.compile(r"[a-zA-Z_$][\w$]*(?:\.[\w$]+)*")
    decoder = json.JSONDecoder()

    def __init__(self, source, offset, constants=None):
        self.s, self.i = source, offset
        self.constants = constants or {}

    def read(self, *, key=False):
        s = self.s
        c = s[self.i]
        if c == '"':
            value, self.i = self.decoder.raw_decode(s, self.i)
            return value
        if c in "[{":
            data = [] if c == "[" else {}
            self.i += 1
            while s[self.i] != ("]" if c == "[" else "}"):
                if c == "[":
                    data.append(self.read())
                else:
                    k = self.read(key=True)
                    assert s[self.i] == ":" and k not in data, s[self.i : self.i + 50]
                    self.i += 1
                    data[k] = self.read()
                if s[self.i] == ",":
                    self.i += 1
                elif s[self.i] not in "]}":
                    raise ValueError(f"Unexpected literal separator {s[self.i : self.i + 80]}")
            self.i += 1
            return data
        if s.startswith(("!0", "!1"), self.i):
            self.i += 2
            return s[self.i - 1] == "0"
        m = self.number.match(s, self.i)
        if m:
            self.i = m.end()
            return float(m[0]) if re.search("[.eE]", m[0]) else int(m[0])
        m = self.name.match(s, self.i)
        if m:
            self.i = m.end()
            token = m[0]
            if key:
                return token
            if token in self.constants:
                return self.constants[token]
            return {"reference": token}
        raise ValueError(f"Unexpected input {s[self.i : self.i + 80]}")


def browser_data(root, sources):
    records = {}
    origins = defaultdict(list)

    def add(name, start, constants=None):
        reader = Literal(source, start, constants)
        values = reader.read()
        if name in records:
            assert records[name] == values, (file, name)
        records[name] = values
        origins[name].append(
            {
                "source": ORIGIN + "/" + file.relative_to(root).as_posix(),
                "startCharacter": start,
                "endCharacterExclusive": reader.i,
                "literalSHA256": digest(source[start : reader.i].encode()),
            }
        )
        return values

    for file in sorted((root / "_next/static/chunks").glob("*.js")):
        source = file.read_text(encoding="utf8")
        urls = sources.get(file.name, set())
        lang = "fr" if urls and all(u.startswith("/fr") for u in urls) else "en"
        refs = {}
        for m in re.finditer(
            r'let (\w+)=(?=\[\{name:"[^"]+",href:"/(?:fr/)?services/[^"]+/[^"]+"\})', source
        ):
            reader = Literal(source, m.end())
            refs[m[1]] = reader.read()
        for m in re.finditer(r'\.s\(\["(services|cities|industries|blogPosts)(Fr)?",0,', source):
            locale = "fr" if m[2] else "en"
            kind = "articles" if m[1] == "blogPosts" else m[1]
            add(locale + "/" + kind, m.end(), refs)
        for m in re.finditer(r'=(?=\[\{href:"/(?:fr/)?services",label:)', source):
            locale = "fr" if source.startswith('[{href:"/fr/', m.end()) else "en"
            add(locale + "/navigation", m.end())
        for name, pattern in [
            ("quote-widget", r"\{en:\{quotePath:"),
            (lang + "/faq", r'\[\{q:"[^"]+",a:'),
            (lang + "/technology", r'\[\{title:"[^"]+",Icon:[\w.]+,desc:'),
            (lang + "/specifications", r'\[\{label:"[^"]+",value:"[^"]+",Icon:'),
            (lang + "/operators", r'\[\{name:"[^"]+",city:"[^"]+",rating:'),
            (lang + "/methods", r'\[\{name:"[^"]+",costMultiplier:'),
            (lang + "/before-after", r'\[\{title:"[^"]+",subtitle:"[^"]+",before:'),
            (lang + "/cost-examples", r'\[\{method:"[^"]+",cost:'),
            (lang + "/stats", r'\[\{num:"[^"]+",label:'),
            (lang + "/process", r'\[\{step:"01",title:'),
        ]:
            for m in re.finditer(pattern, source):
                add(name, m.start())
    return records, origins


# Keep punctuation across inline emphasis, React comment boundaries, and spans.
BLOCKS = set(
    "h1 h2 h3 h4 h5 h6 p li dt dd th td option summary blockquote figcaption label button a".split()
)
SEPARATE = BLOCKS | set(
    "div section header footer aside article nav br tr details ul ol form select".split()
)


def norm(s):
    return " ".join(s.split())


def chars(s):
    return "".join(s.split())


def text(el):
    def pieces(e):
        if isinstance(e.tag, str):
            yield e.text or ""
            for c in e:
                if c.tag in SEPARATE:
                    yield " "
                yield from pieces(c)
                if c.tag in SEPARATE:
                    yield " "
                yield c.tail or ""

    return norm("".join(pieces(el)))


def blocks(node):
    if not isinstance(node.tag, str):
        return
    children = list(node.iterdescendants())
    if (node.tag in BLOCKS and not any(k.tag in BLOCKS for k in children)) or not any(
        isinstance(c.tag, str) and c.tag not in ("svg", "path", "br", "line", "polyline")
        for c in children
    ):
        if text(node):
            yield {"kind": node.tag, "text": text(node)}
        return
    if norm(node.text or ""):
        yield {"kind": node.tag, "text": norm(node.text)}
    for c in node:
        yield from blocks(c)
        if norm(c.tail or ""):
            yield {"kind": node.tag, "text": norm(c.tail)}


def zone(el):
    for e in [el, *el.iterancestors()]:
        if e.tag in ("main", "header", "footer"):
            return e.tag
        if e.tag == "div" and e.getparent() is not None and e.getparent().tag == "body":
            return "network"
    return "skip"


def csv_id(rec):
    return {"url": rec["url"], "lang": rec["lang"]}


def address(url):
    # Treat bare https://dronecleaning.ca and its root slash as equivalent.
    u = urlsplit(url)
    return u.geturl() if u.path else u._replace(path="/").geturl()


def records(doc):
    return [json.loads(t.text) for t in doc.xpath('//script[@type="application/ld+json"]')]


def flatten(scripts):
    return [obj for data in scripts for obj in (data if isinstance(data, list) else [data])]


@lru_cache(None)
def dimensions(src):
    if urlsplit(src).netloc != HOST:
        return ""
    path = ORIGINAL / unquote(urlsplit(src).path).lstrip("/")
    if not path.is_file() or ".." in path.parts:
        return ""
    with Image.open(path) as image:
        image.load()
        return f"{image.width}x{image.height}"


def read_page(r):
    src = Path(r["path"]).read_bytes()
    assert digest(src) == r["sha256"]
    doc = lxml.html.fromstring(src.decode("utf8"))
    lang = r["language"]
    url = r["url"]
    path = urlsplit(url).path
    kind = topic(path)
    scripts = records(doc)
    schema = flatten(scripts)
    metadata = [dict(el.attrib) for el in doc.xpath("//meta")]
    link_tags = [dict(el.attrib) for el in doc.xpath("//link")]
    md = {e.get("name", e.get("property")): e["content"] for e in metadata if "content" in e}
    assert len(md) == len([e for e in metadata if "content" in e])
    canonical = [t["href"] for t in link_tags if t.get("rel") == "canonical"]
    hreflang = {t["hreflang"]: t["href"] for t in link_tags if t.get("hreflang")}
    allscripts = [t.get("src") for t in doc.xpath("//script[@src]")]
    headings = [
        {"level": int(t.tag[1]), "text": text(t), "zone": zone(t)}
        for t in doc.iter("h1", "h2", "h3", "h4", "h5", "h6")
    ]
    structured = {
        "title": doc.findtext("head/title"),
        "htmlLang": doc.get("lang"),
        "canonical": canonical,
        "hreflang": hreflang,
        "meta": metadata,
        "linkTags": link_tags,
        "scripts": allscripts,
        "xRobotsTag": r["headers"].get("x-robots-tag"),
        "headings": headings,
        "jsonLD": scripts,
    }
    assert not doc.xpath("//*[@itemscope or @itemprop or @typeof or @vocab]")
    for x in doc.xpath("//script|//style"):
        x.drop_tree()
    (body,) = doc.xpath("//body")
    (main,) = doc.xpath("//main")
    anchors = [
        {
            "zone": zone(t),
            "text": text(t),
            "href": t.get("href"),
            "rel": t.get("rel", ""),
            "title": t.get("title", ""),
            "ariaLabel": t.get("aria-label", ""),
        }
        for t in doc.xpath("//a[@href]")
    ]
    rendered = Path("archive/rendered") / Path(r["path"]).relative_to(ORIGINAL)
    browser = lxml.html.fromstring(rendered.read_text(encoding="utf8"))
    for t in browser.xpath("//script|//style"):
        t.drop_tree()
    assert chars(body.text_content()) == chars(browser.find("body").text_content())
    browser_links = browser.xpath("//a[@href]")
    assert len(anchors) == len(browser_links)
    for a, b in zip(anchors, browser_links):
        assert a["text"] == text(b)
        a["renderedHref"] = b.get("href")
        if a["zone"] == "header" and a["text"] in ("EN", "FR"):
            assert a["renderedHref"] == (urlsplit(hreflang[a["text"].lower() + "-CA"]).path or "/")
        else:
            assert a["renderedHref"] == a["href"], (path, a)
    media = [dict(t.attrib) for t in doc.xpath("//img|//video|//audio|//source|//iframe|//object")]
    controls = [
        {
            "kind": t.tag,
            "text": text(t),
            "attrs": {k: v for k, v in t.attrib.items() if k not in ("class", "style")},
        }
        for t in doc.xpath("//input|//textarea|//option|//button|//label|//form|//select")
    ]
    sections = []
    for t in main.iterchildren():
        if not isinstance(t.tag, str):
            continue
        sections.append({"tag": t.tag, "id": t.get("id"), "blocks": list(blocks(t))})
    allcopy = [block["text"] for section in sections for block in section["blocks"]]
    assert chars("".join(allcopy)) == chars(main.text_content()), path
    shell = []
    for t in body.iterchildren():
        if t.tag != "main" and isinstance(t.tag, str) and text(t):
            shell.append({"zone": zone(t), "blocks": list(blocks(t))})
    assert chars("".join(x["text"] for group in shell for x in group["blocks"])) == chars(
        "".join(
            t.text_content() for t in body.iterchildren() if isinstance(t.tag, str) and t.tag != "main"
        )
    )
    tables = [
        [[text(c) for c in row.xpath("./td|./th")] for row in t.xpath(".//tr")]
        for t in main.xpath(".//table")
    ]
    faq = []
    for t in main.xpath(".//details"):
        (summary,) = t.xpath("./summary")
        q = text(summary).rstrip("+").strip()
        a = " ".join(text(child) for child in t if child.tag != "summary")
        faq.append({"question": q, "answer": a})
    page_data = {
        "url": url,
        "lang": lang,
        "path": path,
        "template": kind,
        "original": r["path"],
        "originalSHA256": r["sha256"],
        "seo": structured,
        "sections": sections,
        "sharedCopy": shell,
        "anchors": anchors,
        "media": media,
        "controls": controls,
        "tables": tables,
        "questions": faq,
    }
    business = {}
    if kind == "operators":
        cards = []
        for d in main.xpath("./section[2]/div/div[2]/div[.//h3]"):
            cards.append(
                {
                    "name": text(d.find(".//h3")),
                    "city": text(d.find(".//p")),
                    "badge": text(d[0].find("./span")),
                    "rating": text(d[1][0]),
                    "jobs": text(d[1][-1]),
                    "specialties": [text(i) for i in d[2]],
                    "quote": d.find("./a").get("href"),
                }
            )
        assert len(cards) == 6
        business["operators"] = cards
    if kind == "technology":
        specs = main.xpath("./section[4]/div/div/div")
        business["equipment"] = [{"label": text(n[2]), "value": text(n[1])} for n in specs]
        assert len(specs) == 8
    if kind == "recruitment":
        earnings = []
        for d in main.xpath("./section[3]/div/div/div[1]/div"):
            job, rate, frequency, total = map(text, d.xpath(".//span"))
            earnings.append(dict(job=job, rate=rate, frequency=frequency, monthly=total))
        assert len(earnings) == 4
        business["earnings"] = earnings
    if kind == "compliance":
        business["compliance"] = [
            {"requirement": text(h), "claim": text(h.getnext())} for h in main.xpath(".//h3")
        ]
    if kind in ("quote", "recruitment"):
        business["contact"] = {
            "source": url,
            "links": [a for a in anchors if a["zone"] == "main"],
            "forms": controls,
            "copy": allcopy,
        }
    page_data.update(business)
    h1 = [h["text"] for h in headings if h["level"] == 1]
    row = dict(
        url=url,
        lang=lang,
        path=path,
        template=kind,
        title=structured["title"],
        h1=" | ".join(h1),
        h1Count=len(h1),
        description=md.get("description", ""),
        robots=md.get("robots", ""),
        googlebot=md.get("googlebot", ""),
        xRobotsTag=structured["xRobotsTag"],
        htmlLang=structured["htmlLang"],
        canonical=canonical[0] if canonical else "",
        enCA=hreflang.get("en-CA", ""),
        frCA=hreflang.get("fr-CA", ""),
        xDefault=hreflang.get("x-default", ""),
        jsonLD=len(scripts),
        types=[s["@type"] for s in schema],
        mainSHA256=digest("\n".join(allcopy).encode()),
        imageCount=len(media),
        anchorCount=len(anchors),
        inferredIntent=INTENT[kind],
        topicFromPage=h1[0] if h1 else structured["title"],
    )
    for el in metadata:
        key = el.get("name", el.get("property", ""))
        if key.startswith(("og:", "twitter:")):
            row[key] = el["content"]
    return page_data, row, doc.xpath("//@id|//a/@name")


def output_name(p):
    path = p["path"]
    slug = path[3:] if p["lang"] == "fr" else path
    assert re.fullmatch(r"[a-z0-9/-]*", slug)
    return "content/" + p["lang"] + "/pages/" + (slug.strip("/") or "home")


def markdown(p):
    lines = [
        "[Source](" + p["url"] + ") · " + p["seo"]["htmlLang"] + " · " + p["template"],
        escape(p["seo"]["title"], quote=False),
        escape(
            next(e["content"] for e in p["seo"]["meta"] if e.get("name") == "description"), quote=False
        ),
    ]
    for section in p["sections"]:
        if not section["blocks"]:
            continue
        lines.append("---")
        for b in section["blocks"]:
            kind, copy = b["kind"], escape(b["text"], quote=False)
            if re.fullmatch("h[1-6]", kind):
                copy = "#" * int(kind[1]) + " " + copy
            elif kind == "li":
                copy = "- " + copy
            elif kind in ("summary", "label"):
                copy = "**" + copy.replace("*", "&#42;") + "**"
            elif copy in ("+", "-", "*"):
                copy = "\\" + copy
            lines.append(copy)
    return "\n\n".join(lines) + "\n"


def distances(edges):
    dist = {ORIGIN + "/": 0, ORIGIN + "/fr": 0}
    queue = deque(dist)
    while queue:
        url = queue.popleft()
        for child in edges[url]:
            if child not in dist:
                dist[child] = dist[url] + 1
                queue.append(child)
    return dist


def links_and_pairs(out, pages, rows, ids, sitemap, resources):
    observed = {
        r["url"]: r["status"] for r in json.loads(Path("archive/outbound-status.json").read_bytes())
    }
    links, external, issues = [], defaultdict(list), []
    edges, incoming, counts = defaultdict(set), defaultdict(set), Counter()
    pairs = []
    for url, p in pages.items():
        row = rows[url]
        row["sitemap"] = url in sitemap
        row["lastmod"] = sitemap.get(url)
        row["selfCanonical"] = address(row["canonical"]) == url and len(p["seo"]["canonical"]) == 1
        opposite = "fr" if p["lang"] == "en" else "en"
        alt = address(row[opposite + "CA"])
        row["counterpart"] = alt
        row["reciprocal"] = (
            address(row[p["lang"] + "CA"]) == url
            and alt in rows
            and all(row[k] == rows[alt][k] for k in ("enCA", "frCA"))
        )
        row["switchHTML"] = next(
            (a["href"] for a in p["anchors"] if a["zone"] == "header" and a["text"] == opposite.upper()),
            "",
        )
        row["switchRendered"] = next(
            (
                a["renderedHref"]
                for a in p["anchors"]
                if a["zone"] == "header" and a["text"] == opposite.upper()
            ),
            "",
        )
        if row["lang"] == "en":
            pairs.append(
                {
                    "english": url,
                    "french": alt,
                    "template": p["template"],
                    "inSitemap": row["sitemap"],
                    "reciprocal": row["reciprocal"],
                    "englishH1": row["h1"],
                    "frenchH1": rows[alt]["h1"],
                    "initialENtoFR": row["switchHTML"],
                    "initialFRtoEN": next(
                        a["href"]
                        for a in pages[alt]["anchors"]
                        if a["zone"] == "header" and a["text"] == "EN"
                    ),
                    "renderedENtoFR": row["switchRendered"],
                    "renderedFRtoEN": next(
                        a["renderedHref"]
                        for a in pages[alt]["anchors"]
                        if a["zone"] == "header" and a["text"] == "EN"
                    ),
                    "source": "head hreflang",
                }
            )
        checks = {
            "canonical": row["selfCanonical"],
            "hreflang": row["reciprocal"],
            "xDefault": row["xDefault"] == row["enCA"],
            "socialURL": row["og:url"] == row["canonical"],
            "locale": row["htmlLang"] == row["lang"] + "-CA" and row["og:locale"] == row["lang"] + "_CA",
            "title-description-h1": bool(
                row["title"] and row["description"] and row["h1"] and row["h1Count"] == 1
            ),
        }
        for k, ok in checks.items():
            if not ok:
                issues.append({"url": url, "issue": k, "value": "see pages.csv"})
        if row["template"] == "local-service":
            for sec in p["sections"]:
                for block in sec["blocks"]:
                    match = re.search(r"(access|accès)\.\w+", block["text"])
                    if match:
                        issues.append(
                            {
                                "url": url,
                                "issue": "missing sentence space in local pricing paragraph",
                                "value": match[0],
                            }
                        )
        for order, a in enumerate(p["anchors"], 1):
            target, fragment = urldefrag(urljoin(url, a["href"]))
            target = address(target)
            if urlsplit(target).hostname not in (HOST, "www." + HOST):
                external[target].append((url, a))
                continue
            res = resources.get(target, {})
            final = res.get("final_url", target)
            target_page = urlsplit(final)._replace(query="").geturl()
            frag_found = ids.get(target_page, []).count(unquote(fragment)) if fragment else None
            status = res.get("final_status")
            link = {
                **csv_id(p),
                "order": order,
                **a,
                "target": target,
                "status": res.get("status"),
                "finalURL": final,
                "finalStatus": status,
                "fragment": fragment,
                "fragmentMatches": frag_found,
            }
            links.append(link)
            if status != 200 or target_page not in pages or (fragment and frag_found != 1):
                issues.append({"url": url, "issue": "anchor", "value": a["href"]})
            if target_page != url:
                incoming[target_page].add(url)
                edges[url].add(target_page)
            counts[(url, "anchors")] += 1
            if fragment:
                counts[(url, "fragments")] += 1
        for prefix in ("og", "twitter"):
            val = prefix + ":image"
            src = row[val]
            actual = dimensions(src)
            row[val + ":actual"] = actual
            declared = row[val + ":width"] + "x" + row[val + ":height"]
            if actual != declared:
                issues.append(
                    {
                        "url": url,
                        "issue": prefix + " image dimensions",
                        "value": f"{src}  {declared} declared, {actual} stored",
                    }
                )
    dist = distances(edges)
    for url, row in rows.items():
        row["incomingPages"] = len(incoming[url])
        row["internalAnchors"] = counts[(url, "anchors")]
        row["fragments"] = counts[(url, "fragments")]
        row["depth"] = dist.get(url)
        if url not in dist:
            issues.append(
                {
                    "url": url,
                    "issue": "unreachable from either home by initial HTML anchors",
                    "value": f"{len(incoming[url])} other pages link here",
                }
            )
        row["json"] = output_name(pages[url]) + ".json"
        row["markdown"] = output_name(pages[url]) + ".md"
    out.csv("seo/links.csv", links)
    out.csv(
        "seo/external.csv",
        (
            {
                "url": t,
                "status": observed[t],
                "occurrences": len(occ),
                "sourcePages": len(set(x[0] for x in occ)),
                "firstSource": occ[0][0],
                "zones": sorted(set(x[1]["zone"] for x in occ)),
                "labels": sorted(set(x[1]["text"] for x in occ)),
            }
            for t, occ in sorted(external.items())
        ),
    )
    out.csv("seo/language-pairs.csv", pairs)
    out.csv("seo/issues.csv", issues, ["url", "issue", "value"])
    assert {p[key] for p in pairs for key in ("english", "french")} == set(rows)
    return {
        "languagePairs": len(pairs),
        "reciprocalPairs": sum(p["reciprocal"] for p in pairs),
        "internalAnchors": len(links),
        "internalDestinationsExcludingFragments": len(set(a["target"] for a in links)),
        "fragmentReferences": sum(bool(a["fragment"]) for a in links),
        "externalAnchors": sum(map(len, external.values())),
        "externalDestinations": len(external),
        "external404": sum(observed[t] == 404 for t in external),
        "languageLinkUpdatedAfterRender": sum(
            r["switchHTML"] != r["switchRendered"] for r in rows.values()
        ),
        "incomingLinksFromNoOtherPage": sum(not r["incomingPages"] for r in rows.values()),
        "depthFromEitherHome": dict(
            Counter(str(r["depth"]) if r["depth"] is not None else "unreachable" for r in rows.values())
        ),
        "issues": dict(Counter(x["issue"] for x in issues)),
    }


def interface_copy(out, pages):
    """Extract conditional response states without invoking a form or its code."""
    tokens = {
        "quote": {
            "en": {
                "missing": "Please fill in all",
                "phone": "Please enter a valid",
                "submitting": "Sending…",
                "error": "Something went wrong sending",
                "success": "Quote Request Received!",
                "detail": "Our team will review your request",
                "return": "Back to Home",
            },
            "fr": {
                "phone": "Veuillez entrer un numéro",
                "submitting": "Envoi…",
                "error": "Une erreur est survenue",
                "success": "Demande de soumission reçue",
                "detail": "Notre équipe examinera",
                "return": "Retour à l'accueil",
            },
        },
        "operators": {"en": {"empty": "No certified operators in this city"}},
    }
    for r in pages.values():
        spec = tokens.get(r["template"], {}).get(r["lang"])
        if not spec:
            continue
        states = {}
        for script in r["seo"]["scripts"]:
            if not script.startswith("/_next/"):
                continue
            source = (ORIGINAL / script[1:]).read_text(encoding="utf8")
            for key, prefix in spec.items():
                pos = source.find('"' + prefix)
                if pos >= 0:
                    states[key] = {
                        "text": json.JSONDecoder().raw_decode(source, pos)[0],
                        "source": ORIGIN + script,
                        "startCharacter": pos,
                    }
        assert set(states) == set(spec)
        r["stateMessages"] = states
    for locale in LANGS:
        out.json(
            "content/" + locale + "/messages.json",
            {
                r["url"]: r["stateMessages"]
                for r in pages.values()
                if r["lang"] == locale and "stateMessages" in r
            },
        )
    network = []
    for f in sorted((ORIGINAL / "_next/static/chunks").glob("*.js")):
        for m in re.finditer(
            r'name:"([^"]+)",tld:"([^"]+)",url:"([^"]+)",tagline:"([^"]+)"', f.read_text(encoding="utf8")
        ):
            network.append(
                {
                    "site": m[1] + m[2],
                    "url": m[3],
                    "tagline": m[4],
                    "displayed": any(a["href"] == m[3] for a in pages[ORIGIN + "/"]["anchors"]),
                    "source": ORIGIN + "/" + f.relative_to(ORIGINAL).as_posix(),
                }
            )
    assert len(network) == 14
    out.json("content/network.json", network)


def business(out, pages, rows):
    sources = defaultdict(set)
    for page in pages.values():
        for js in page["seo"]["scripts"]:
            sources[js.split("/")[-1]].add(page["path"])
    data, origins = browser_data(ORIGINAL, sources)
    for name, literal in sorted(data.items()):
        out.json("content/" + name + ".json", literal)
    out.json("content/literals.json", dict(sorted(origins.items())))
    reports = defaultdict(list)
    for locale in LANGS:
        for category in ("articles", "services", "cities", "industries"):
            root = category
            if category == "articles":
                root = "blog"
            if locale == "fr":
                root = "fr/" + {"articles": "blogue", "cities": "villes"}.get(category, category)
            for obj in data[locale + "/" + category]:
                src = ORIGIN + "/" + root + "/" + obj["slug"]
                page = pages[src]
                row = rows[src]
                assert page["lang"] == locale
                if "slugEn" in obj:
                    assert row["enCA"].split("/")[-1] == obj["slugEn"]
                if "image" in obj:
                    assert (ORIGINAL / obj["image"].lstrip("/")).is_file()
                fields = {"url": src, "lang": locale, "counterpart": row["counterpart"]}
                reports[category].append({**fields, **obj})
                if category == "articles":
                    maintext = chars(
                        "".join(b["text"] for sec in page["sections"] for b in sec["blocks"])
                    )
                    assert all(
                        chars(block[key]) in maintext for block in obj["body"] for key in ("h", "p")
                    )
                    if locale == "fr":
                        page["secondaryArticle"] = obj["content"]
                        assert all(
                            chars(block["title"]) not in maintext for block in obj["content"]["sections"]
                        )
        assert [
            dict(label=s["label"], value=s["value"]) for s in data[locale + "/specifications"]
        ] == pages[ORIGIN + ("/technology" if locale == "en" else "/fr/technologie")]["equipment"]
    media = []
    heading_rows = []
    for url, p in pages.items():
        for name in ("operators", "equipment", "earnings", "compliance"):
            for rec in p.get(name, []):
                reports[name].append({**csv_id(p), **rec})
        if "contact" in p:
            out.json("content/" + p["lang"] + "/" + p["template"] + "-contact.json", p["contact"])
        objects = flatten(p["seo"]["jsonLD"])
        for s in objects:
            reports["schema"].append({**csv_id(p), "type": s["@type"], "object": s})
        faqs = [x for s in objects if s["@type"] == "FAQPage" for x in s["mainEntity"]]
        assert len(faqs) == len(p["questions"])
        for i, (q, html) in enumerate(zip(faqs, p["questions"])):
            js = data[p["lang"] + "/faq"][i]
            reports["questions"].append(
                {
                    **csv_id(p),
                    "number": i + 1,
                    **html,
                    "schemaQuestion": q["name"],
                    "schemaAnswer": q["acceptedAnswer"]["text"],
                    "sameInAllThree": norm(js["q"]) == norm(q["name"]) == html["question"]
                    and norm(js["a"]) == norm(q["acceptedAnswer"]["text"]) == html["answer"],
                }
            )
        for i, h in enumerate(p["seo"]["headings"], 1):
            heading_rows.append({**csv_id(p), "order": i, **h})
        for image in p["media"]:
            src = urljoin(url, image["src"])
            media.append(
                {
                    **csv_id(p),
                    "src": image["src"],
                    "alt": image.get("alt"),
                    "width": image.get("width"),
                    "height": image.get("height"),
                    "actual": dimensions(src),
                    "attr": image,
                }
            )
    for name, recs in reports.items():
        fields = list(dict.fromkeys(k for rec in recs for k in rec))
        out.csv(("seo/" if name == "schema" else "content/") + name + ".csv", recs, fields)
    out.csv("seo/headings.csv", heading_rows)
    out.csv("content/media.csv", media)
    out.csv(
        "seo/targeting.csv",
        (
            {
                "url": url,
                "lang": r["lang"],
                "template": r["template"],
                "title": r["title"],
                "focusFromH1": r["h1"],
                "inferredIntent": r["inferredIntent"],
                "articleTags": next((a["tags"] for a in reports["articles"] if a["url"] == url), []),
                "sectionTopics": [
                    h["text"]
                    for h in pages[url]["seo"]["headings"]
                    if h["level"] == 2 and h["zone"] == "main"
                ],
                "localServiceParent": url.rsplit("/", 1)[0] if r["template"] == "local-service" else "",
                "cityParent": (
                    ORIGIN + ("/fr/villes/" if r["lang"] == "fr" else "/cities/") + url.split("/")[-1]
                )
                if r["template"] == "local-service"
                else "",
            }
            for url, r in rows.items()
        ),
    )
    return {
        "browserDataSets": len(data),
        "jsonLDScripts": sum(len(p["seo"]["jsonLD"]) for p in pages.values()),
        "objectsByType": dict(Counter(row["type"] for row in reports["schema"])),
        "businessRows": {k: len(v) for k, v in reports.items() if k != "schema"},
        "matchingFAQEntries": sum(q["sameInAllThree"] for q in reports["questions"]),
        "htmlTables": sum(len(p["tables"]) for p in pages.values()),
        "headings": len(heading_rows),
        "images": len(media),
        "imagesMissingAlt": sum(not x["alt"] for x in media),
        "imageURLs": len(set(x["src"] for x in media)),
        "missingImageDimensions": sum(not x["actual"] for x in media),
    }


def save_queries(out, resources, pages):
    # Both localized widgets look up the same case-sensitive English slug array.
    service_map = {}
    for url, p in pages.items():
        if p["template"] != "quote":
            continue
        js = [
            (ORIGINAL / src[1:]).read_text(encoding="utf8")
            for src in p["seo"]["scripts"]
            if src.startswith("/_next/")
        ]
        (chunk,) = [j for j in js if "multiple-services" in j and "URLSearchParams" in j]
        start = chunk.index('["window-cleaning"')
        keys = Literal(chunk, start).read()
        labels = [c["attrs"]["value"] for c in p["controls"] if c["attrs"].get("name") == "service"]
        assert len(keys) == len(labels) == 7
        service_map[url] = dict(zip(keys, labels))
    queries = []
    for url, r in resources.items():
        if r["kind"] != "query":
            continue
        base, slug = url.split("?service=")
        label = service_map[base].get(slug)
        queries.append(
            {
                "url": url,
                "canonical": base,
                "lang": pages[base]["lang"],
                "service": slug,
                "clientRecognizes": bool(label),
                "preselectedLabel": label,
                "sameHTMLAsBase": resources[base]["sha256"] == r["sha256"],
            }
        )
    out.csv("seo/quote-queries.csv", queries)
    return {
        "queryResponses": len(queries),
        "queryPreselection": sum(x["clientRecognizes"] for x in queries),
        "sameHTMLAsBase": sum(x["sameHTMLAsBase"] for x in queries),
    }


def migration(out, resources, rows):
    plan = []
    for url, r in sorted(resources.items()):
        u = urlsplit(url)
        if u.hostname not in (HOST, "www." + HOST):
            continue
        apex = u._replace(scheme="https", netloc=HOST).geturl()
        base = u._replace(scheme="https", netloc=HOST, query="").geturl()
        kind = r["kind"]
        status = r["status"]
        target = url
        action = "Retain"
        identical = None
        if kind == "mirror":
            identical = r["sha256"] == resources[apex]["sha256"]
            assert identical
            action = "Retain host alias and canonical. Consider direct 301 after parity review."
        elif kind == "redirect":
            action = "Preserve redirect"
            target = r["redirect"]
        elif kind == "query":
            action = "Preserve parameter and base canonical"
        elif kind == "soft404":
            action = "Return genuine 404 for unrecognized slug"
            status = 404
        elif kind == "error":
            action = "Keep missing unless historical traffic shows a replacement"
        elif kind == "asset" and u.path.startswith("/_next/"):
            action = "Keep inert archive. Retire generated chunks only after old caches expire."
        elif kind == "page" and rows[url]["depth"] is None:
            action = "Preserve and review links into this page"
        plan.append(
            {
                "url": url,
                "kind": kind,
                "observed": r["status"],
                "redirect": r.get("redirect"),
                "proposedStatus": status,
                "target": target,
                "canonical": rows.get(base, {}).get("canonical"),
                "wwwEqualsApexBytes": identical,
                "action": action,
            }
        )
    out.csv("seo/migration.csv", plan)
    return {
        "migrationRows": len(plan),
        "identicalWWW": sum(r["wwwEqualsApexBytes"] is True for r in plan),
        "httpStatusCounts": dict(Counter(x["observed"] for x in plan)),
        "soft404": sum(x["kind"] == "soft404" for x in plan),
    }


def load_archives():
    base = {}
    inventory = []
    for group in ["resources", "aliases", "flight", "negotiated"]:
        path = Path("archive/" + group + ".json")
        for r in json.loads(path.read_text(encoding="utf8")):
            if group in ("resources", "aliases"):
                if r["url"] in base:
                    assert (
                        base[r["url"]]["sha256"] == r["sha256"]
                        and base[r["url"]]["status"] == r["status"]
                    )
                    continue
                base[r["url"]] = r
            inventory.append(
                {
                    "url": r["url"],
                    "group": group,
                    "kind": r["kind"],
                    "status": r["status"],
                    "mime": r["mime"],
                    "file": r["path"],
                    "sha256": r["sha256"],
                    "bytes": r["size"],
                    "redirect": r.get("redirect"),
                }
            )
    return base, inventory


def search(out, rows, pages, inventory):
    listing = []
    for url, row in rows.items():
        p = pages[url]
        copy = "\n".join(b["text"] for s in p["sections"] for b in s["blocks"])
        shared = [block["text"] for arr in p["sharedCopy"] for block in arr["blocks"]]
        aux = []
        if "secondaryArticle" in p:
            aux.append(p["secondaryArticle"]["intro"])
            aux.extend(
                line
                for block in p["secondaryArticle"]["sections"]
                for line in (block["title"], block["content"])
            )
        aux += [v["text"] for v in p.get("stateMessages", {}).values()]
        aux += [i.get("alt", "") for i in p["media"]]
        aux += [c["attrs"].get("placeholder", "") for c in p["controls"]]
        listing.append(
            dict(
                url=url,
                path=p["path"],
                title=row["title"],
                lang=p["lang"],
                template=p["template"],
                h1=row["h1"],
                description=row["description"],
                types=row["types"],
                counterpart=row["counterpart"],
                sitemap=row["sitemap"],
                depth=row["depth"],
                data=row["json"][8:],
                md=row["markdown"][8:],
                text=copy,
                shared="\n".join(shared),
                extra="\n".join(a for a in aux if a),
            )
        )
    values = compact({"pages": listing, "resources": inventory}).replace("<", "\\u003c")
    template = Path(__file__).with_name("catalogue.html").read_text(encoding="utf8")
    out.write("content/index.html", template.replace("%%CATALOGUE%%", values))


def main():
    if not __debug__:
        raise SystemExit("Use Python without -O. Extraction requires assertions.")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--check", action="store_true", help="Re-extract in memory and compare each file byte for byte"
    )
    parser.add_argument(
        "--output", type=Path, default=Path("."), help="Root for content/ and seo/ directories"
    )
    args = parser.parse_args()
    out = Output(args.output, args.check)
    resources, inventory = load_archives()
    pages, rows, ids = {}, {}, {}
    for url, r in sorted(resources.items()):
        if r["kind"] == "page":
            pages[url], rows[url], ids[url] = read_page(r)
    interface_copy(out, pages)
    sitemap = {
        address(t.findtext("{*}loc")): t.findtext("{*}lastmod")
        for t in ET.parse(ORIGINAL / "sitemap.xml").getroot()
    }
    assert set(sitemap) <= pages.keys()
    summary = {
        "pageCount": len(pages),
        "language": dict(Counter(r["lang"] for r in rows.values())),
        "templates": dict(Counter(r["template"] for r in rows.values())),
        "sitemapURLs": len(sitemap),
        "otherURLs": len(pages) - len(sitemap),
        "distinctTitle": len(set(r["title"] for r in rows.values())),
        "distinctDescription": len(set(r["description"] for r in rows.values())),
        "distinctMainCopy": len(set(r["mainSHA256"] for r in rows.values())),
        "resourceSearchRows": len(inventory),
    }
    summary.update(links_and_pairs(out, pages, rows, ids, sitemap, resources))
    summary.update(save_queries(out, resources, pages))
    summary.update(migration(out, resources, rows))
    summary.update(business(out, pages, rows))
    for p in pages.values():
        name = output_name(p)
        out.json(name + ".json", p)
        out.write(name + ".md", markdown(p))
    out.csv("content/pages.csv", rows.values())
    out.json("content/summary.json", summary)
    search(out, rows, pages, inventory)
    out.json("content/files.json", dict(sorted(out.manifest.items())))
    print(
        "Checked" if args.check else "Created",
        len(out.manifest),
        "files across",
        len(pages),
        "pages and",
        len(inventory),
        "responses",
    )


if __name__ == "__main__":
    main()
