#!/usr/bin/env python3
"""Offline source/metadata audit. No HTTP or build dependencies. Run from the repo root."""
import argparse
import collections
import csv
import hashlib
import json
import re
import struct
import sys
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit, urljoin, unquote, parse_qsl
from xml.etree import ElementTree

ROOT = Path(__file__).resolve().parents[2]
HOST = "https://dronecleaning.ca"


def norm(text):
    return " ".join(text.split())


def csv_rows(name):
    with (ROOT / name).open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def normalized_url(url):
    return url + "/" if url == HOST else url


def path_of(url):
    return unquote(urlsplit(url).path or "/")


def xml_urls(f):
    return [norm(e.text or "") for e in ElementTree.parse(f).iter() if e.tag.split("}")[-1] == "loc"]


def size(path):
    """Read image size from a PNG, WebP or JPEG header."""
    with path.open("rb") as f:
        b = f.read(32)
        if b.startswith(b"\x89PNG\r\n\x1a\n"):
            return struct.unpack_from(">II", b, 16)
        if b[8:12] == b"WEBP":
            if b[12:16] == b"VP8X":
                return tuple(int.from_bytes(b[i:i+3], "little") + 1 for i in (24, 27))
            if b[12:16] == b"VP8 ":
                return tuple(x & 0x3fff for x in struct.unpack_from("<HH", b, 26))
            if b[12:16] == b"VP8L":
                data, = struct.unpack_from("<I", b, 21)
                return ((data & 0x3fff) + 1, ((data >> 14) & 0x3fff) + 1)
        if b.startswith(b"\xff\xd8"):
            f.seek(2)
            while f.read(1) == b"\xff":
                marker = f.read(1)
                while marker == b"\xff":
                    marker = f.read(1)
                if marker in (b"", b"\xda", b"\xd9"):
                    break
                if marker[0] in (0xc0, 0xc1, 0xc2, 0xc3, 0xc5, 0xc6, 0xc7, 0xc9, 0xca, 0xcb, 0xcd, 0xce, 0xcf):
                    h, w = struct.unpack_from(">HH", f.read(7), 3)
                    return w, h
                length, = struct.unpack(">H", f.read(2))
                if length < 2:
                    break
                f.seek(length - 2, 1)
    return None


def css_urls(css):
    return re.findall(r'url\(\s*["\']?([^)"\'\s]+)', re.sub(r'/\*.*?\*/', '', css, flags=re.S), re.I)


class Page(HTMLParser):
    def __init__(self, text):
        super().__init__()
        self.lang = ""
        self.meta = collections.defaultdict(list)
        self.alternates = collections.defaultdict(list)
        self.canonicals, self.ids, self.refs = [], [], []
        self.links, self.assets, self.inline_css = [], [], []
        self.images, self.scripts, self.forms = [], [], []
        self.counts = collections.Counter()
        self.blocks = collections.defaultdict(list)
        self.active = collections.Counter()
        self.hidden = []
        self.feed(text)
        self.close()

    def handle_starttag(self, tag, attrs):
        a = {k: v or "" for k, v in attrs}
        if tag == "title" and self.active["svg"]:
            tag = "svg-title"
        if tag not in ("area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "param", "source", "track", "wbr"):
            if "hidden" in a or self.hidden:
                self.hidden.append(tag)
        self.counts[tag] += 1
        if tag in ("title", "h1", "main", "script", "style", "template", "svg"):
            self.active[tag] += 1
            if tag == "script":
                self.scripts.append([a.get("type", "").lower(), ""])
        if "id" in a:
            self.ids.append(a["id"])
        for k in ("for", "aria-labelledby", "aria-describedby", "aria-controls", "list"):
            if k in a:
                self.refs.extend(a[k].split())
        if tag == "html":
            self.lang = a.get("lang", "")
        elif tag == "meta":
            name = a.get("name", a.get("property", "")).lower()
            if name:
                self.meta[name].append(a.get("content", ""))
        elif tag == "link":
            rel = a.get("rel", "").lower().split()
            url = a.get("href", "")
            if "canonical" in rel:
                self.canonicals.append(normalized_url(url))
            if "alternate" in rel and "hreflang" in a:
                self.alternates[a["hreflang"].lower()].append(normalized_url(url))
            if set(rel) & {"stylesheet", "icon", "apple-touch-icon", "manifest", "preload", "modulepreload", "preconnect", "prefetch"}:
                self.assets.append(url)
        elif tag == "form":
            self.forms.append(a)
        elif tag in ("a", "area") and "href" in a:
            self.links.append(a["href"])
        elif tag == "img":
            self.images.append(a)
        if tag == "use" and "href" in a:
            url = a["href"]
            if url.startswith("#"):
                self.refs.append(url[1:])
            else:
                self.assets.append(url)
        if "style" in a:
            self.inline_css.append(a["style"])
        for key in ("src", "poster"):
            if key in a:
                self.assets.append(a[key])
        for key in ("srcset", "imagesrcset"):
            if key in a and not a[key].startswith("data:"):
                self.assets.extend(f.split()[0] for f in a[key].split(",") if f.strip())

    def handle_endtag(self, tag):
        if tag == "title" and self.active["svg"]:
            tag = "svg-title"
        if self.hidden and self.hidden[-1] == tag:
            self.hidden.pop()
        if self.active[tag]:
            self.active[tag] -= 1

    def handle_data(self, text):
        if self.active["script"]:
            self.scripts[-1][1] += text
        elif self.active["style"]:
            self.inline_css.append(text)
        elif not self.active["template"] and not self.active["svg"] and not self.hidden:
            for k in ("main", "h1", "title"):
                if self.active[k]:
                    self.blocks[k].append(text)

    def text(self, tag):
        return norm(" ".join(self.blocks[tag]))


def schema_items(obj, top=True):
    if isinstance(obj, list):
        for item in obj:
            yield from schema_items(item, top)
    elif isinstance(obj, dict):
        if "@type" in obj or (top and "@graph" not in obj):
            yield obj
        for key, nested in obj.items():
            if key != "@context" and isinstance(nested, (list, dict)):
                yield from schema_items(nested, key == "@graph")
    elif top:
        raise ValueError("Invalid top-level object")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("export", type=Path, nargs="?", default=ROOT / "work/public")
    parser.add_argument("out", type=Path, nargs="?", default=ROOT / "work/qa")
    args = parser.parse_args()
    public = args.export.resolve()
    if not (public / "index.html").is_file():
        parser.error("Build the public directory first")
    args.out.mkdir(parents=True, exist_ok=True)
    originals = {p["path"]: p for p in csv_rows("content/pages.csv")}
    pairs = csv_rows("seo/language-pairs.csv")
    expected = set(json.loads((ROOT / "project/routes.json").read_text()))
    archived = xml_urls(ROOT / "archive/original/dronecleaning.ca/sitemap.xml")
    original_paths = {path_of(url) for url in archived}
    en_fr = {path_of(row["english"]): path_of(row["french"]) for row in pairs}
    counterpart = {**en_fr, **{v: k for k, v in en_fr.items()}}
    assert len(expected) == 298 and set(originals) == expected == set(counterpart)
    assert len(archived) == len(original_paths) == 226 and original_paths <= expected
    assert len(en_fr) == 149
    report = dict(errors=[], warnings=[], pages={}, externalLinks={}, assets={})
    totals = collections.Counter()
    schema_types = collections.Counter()
    duplicate = collections.defaultdict(lambda: collections.defaultdict(list))
    extensions, external = collections.Counter(), collections.Counter()
    edges = collections.defaultdict(set)
    parsed = {}
    cache = {}
    handoffs = collections.defaultdict(set)
    choices = json.loads((ROOT / "rebuild/quote/options.json").read_text())
    french_aliases = {path.split("/")[-1]: en.split("/")[-1] for en, path in en_fr.items() if re.fullmatch("/services/[^/]+", en)}
    presets = {"service": set(choices["service"]) | set(french_aliases), "city": set(choices["city"]),
               "property": set(choices["buildingType"]), "intent": {"operator"}}
    def valid_preset(key, value):
        if key in ("floors", "area"):
            return value.isdigit() and len(value) <= 9 and 0 < int(value) <= (250 if key == "floors" else 100000000)
        if key == "service":
            return all(x in presets[key] for x in value.split(","))
        return value in presets.get(key, set())

    def check(ok, name, detail="", warn=False):
        if not ok:
            report["warnings" if warn else "errors"].append([route, name, detail])
        return ok

    def asset(raw, base):
        if raw.startswith(("data:", "#")):
            return
        url = urlsplit(urljoin(HOST + base, raw))
        if not check(raw and url.netloc == "dronecleaning.ca" and url.scheme == "https", "nonlocal or empty asset", raw):
            return
        file = path_of(url.geturl())
        dest = (public / file.lstrip("/")).resolve()
        totals["assetReferences"] += 1
        if file not in cache:
            if not check(public in dest.parents and dest.is_file(), "missing asset", file):
                return
            check(dest.stat().st_size > 0, "empty asset", file)
            extensions[dest.suffix] += 1
            cache[file] = {"bytes": dest.stat().st_size, "sha256": hashlib.sha256(dest.read_bytes()).hexdigest()}
            if dest.suffix.lower() in {".jpg", ".jpeg", ".webp", ".png"}:
                cache[file]["pixels"] = size(dest)
                check(cache[file]["pixels"], "unreadable image size", file)
        return cache[file]

    route = "export"
    files = {"/" + x.parent.relative_to(public).as_posix().lstrip("."): x for x in public.rglob("index.html")}
    check(set(files) >= expected, "missing routes", sorted(expected - set(files)))
    extra = set(files) - expected
    report["newPaths"] = sorted(extra)
    route = "/sitemap.xml"
    try:
        sitemap = xml_urls(public / "sitemap.xml")
    except (OSError, ElementTree.ParseError) as err:
        check(False, "missing or invalid sitemap", str(err))
        sitemap = []
    urls = {normalized_url(url) for url in sitemap}
    check(len(urls) == len(sitemap), "duplicate sitemap entries")
    check(urls == {HOST + path for path in files}, "sitemap mismatch", sorted(urls ^ {HOST + p for p in files}))
    check({HOST + p for p in original_paths} <= urls, "archived sitemap coverage")
    route = "/llms.txt"
    if check((public / "llms.txt").is_file(), "missing llms.txt"):
        llms = (public / "llms.txt").read_text(encoding="utf-8")
        links = re.findall(r"\]\((https://dronecleaning\.ca/[^\s)]*)\)", llms)
        check(set(links) == urls and len(links) == len(urls), "llms.txt coverage", sorted(set(links) ^ urls))
        totals["llmsEntries"] = len(links)
    route = "/robots.txt"
    if check((public / "robots.txt").is_file(), "missing robots.txt"):
        robots = (public / "robots.txt").read_text(encoding="utf-8")
        check(re.search(r"(?im)^sitemap:\s*https://dronecleaning\.ca/sitemap\.xml\s*$", robots), "robots sitemap")
        check(not re.search(r"(?im)^disallow:\s*/\s*$", robots), "robots exclusion")
    for f in sorted(public.rglob("*.css")):
        route = "/" + f.relative_to(public).as_posix()
        for url in css_urls(f.read_text(encoding="utf-8")):
            asset(url, route)
    for route, f in sorted(files.items()):
        p = parsed[route] = Page(f.read_text(encoding="utf-8"))
        row = originals.get(route, {})
        lang = "fr" if route == "/fr" or route.startswith("/fr/") else "en"
        alt = counterpart.get(route)
        canonical = HOST + route
        check(p.lang.lower() == lang + "-ca", "document language", p.lang)
        check(p.canonicals == [canonical], "canonical", p.canonicals)
        if alt is not None:
            en, fr = (route, alt) if lang == "en" else (alt, route)
            expected_alts = {"en-ca": [HOST + en], "fr-ca": [HOST + fr], "x-default": [HOST + en]}
            check(p.alternates == expected_alts, "hreflang", p.alternates)
        title, h1, body = [p.text(x) for x in ("title", "h1", "main")]
        for k, text in [("title", title), ("h1", h1), ("main", body)]:
            check(p.counts[k] == 1 and text, "one non-empty " + k, p.counts[k])
            duplicate[k][text].append(route)
        check("width=device-width" in "".join(p.meta["viewport"]).replace(" ", ""), "responsive viewport")
        for key in ["description", "og:title", "og:description", "og:image", "og:url", "og:locale", "og:type",
                    "twitter:card", "twitter:title", "twitter:description", "twitter:image"]:
            check(len(p.meta[key]) == 1 and norm(p.meta[key][0]), "missing or duplicate metadata", key)
        desc = " ".join(p.meta["description"])
        duplicate["description"][desc].append(route)
        check([normalized_url(v) for v in p.meta["og:url"]] == [canonical], "og:url")
        check(p.meta["og:locale"] == [lang + "_CA"], "og:locale", p.meta["og:locale"])
        robots = " ".join(p.meta["robots"] + p.meta["googlebot"]).lower()
        check(not re.search(r"\b(noindex|nofollow|none)\b", robots), "HTML excludes indexation", robots)
        for key in ("og:image", "twitter:image"):
            for url in p.meta[key]:
                check(url.startswith(HOST + "/"), "absolute social image", url)
                info = asset(url, route)
                dims = [p.meta[key + ":" + k] for k in ("width", "height")]
                if info and info.get("pixels") and any(dims):
                    check(dims == [[str(x)] for x in info["pixels"]], "social image dimensions", [key, dims, info["pixels"]])
                check(any(p.meta[key + ":alt"]), "social image alt", key, warn=True)
        for url in p.assets + [ref for inline in p.inline_css for ref in css_urls(inline)]:
            asset(url, route)
        for img in p.images:
            check("alt" in img, "missing image alt", img.get("src", ""))
            check(img.get("src") or img.get("srcset"), "missing image source")
            if img.get("srcset") and not img["srcset"].startswith("data:"):
                for source in img["srcset"].split(","):
                    parts = source.split()
                    if len(parts) != 2 or not parts[1].endswith("w"):
                        continue
                    entry = cache.get(path_of(urljoin(canonical, parts[0])))
                    if entry and entry.get("pixels"):
                        check(parts[1] == str(entry["pixels"][0]) + "w", "srcset width mismatch", source)
                        totals["responsiveCandidates"] += 1
        for form in p.forms:
            action = form.get("action")
            if action and action != "#":
                url = urlsplit(urljoin(canonical, action))
                check(form.get("method", "get").lower() == "get" and url.netloc == "dronecleaning.ca" and path_of(url.geturl()) in files,
                      "form action needs review", action)
        check(not p.counts["base"], "unexpected base URL")
        ids = collections.Counter(p.ids)
        check(len(ids) == len(p.ids), "duplicate id", [v for v in ids if ids[v] != 1])
        for ref in set(p.refs):
            check(ids[ref] == 1, "missing label or ARIA target", ref)
        types = []
        for mime, data in p.scripts:
            if mime != "application/ld+json":
                continue
            totals["jsonLDScripts"] += 1
            try:
                graph = list(schema_items(json.loads(data)))
            except ValueError as err:
                check(False, "invalid JSON-LD", str(err))
                continue
            for obj in graph:
                names = obj.get("@type", [])
                if not isinstance(names, list):
                    names = [names]
                check(bool(names), "schema object missing type")
                types.extend(names)
                schema_types.update(names)
                if set(names) & {"Service", "Article", "BlogPosting", "WebPage", "CollectionPage", "ContactPage", "FAQPage"}:
                    if "url" in obj:
                        check(normalized_url(obj["url"]) == canonical, "schema URL", obj["url"])
                    if "inLanguage" in obj:
                        check(obj["inLanguage"].lower().split("-")[0] == lang, "schema language", obj["inLanguage"])
                if "BreadcrumbList" in names:
                    items = obj.get("itemListElement", [])
                    for i, e in enumerate(items):
                        u = e.get("item")
                        check(e.get("position") == i + 1 and e.get("name"), "breadcrumb entry", i)
                        if isinstance(u, dict):
                            u = u.get("@id", u.get("url"))
                        if i != len(items) - 1 or u:
                            check(u and u.startswith(HOST) and path_of(u) in files, "breadcrumb destination", u)
                            if i == len(items) - 1:
                                check(normalized_url(u) == canonical, "breadcrumb final URL", u)
                if "FAQPage" in names:
                    for q in obj.get("mainEntity", []):
                        totals["schemaQuestions"] += 1
                        for text in [q.get("name", ""), q.get("acceptedAnswer", {}).get("text", "")]:
                            check(norm(text) and norm(text) in body, "FAQ absent from page copy", text[:80])
        check(types, "missing JSON-LD")
        if route in counterpart:
            english = route if lang == "en" else counterpart[route]
            if english == "/":
                check("FAQPage" in types and types.count("Question") == types.count("Answer") == 15, "expected 15 FAQs")
            else:
                check(types.count("BreadcrumbList") == 1, "expected breadcrumb list")
            if english.startswith(("/services/", "/cities/", "/industries/")):
                check(types.count("Service") == 1, "expected service")
            if english.startswith("/blog/"):
                check("BlogPosting" in types or "Article" in types, "expected article")
        report["pages"][route] = {
            "language": lang, "counterpart": alt, "title": title, "description": desc, "heading": h1,
            "titleRevised": title != row.get("title"), "descriptionRevised": desc != row.get("description"),
            "inOldSitemap": route in original_paths, "canonical": p.canonicals[0] if len(p.canonicals) == 1 else canonical,
            "schemaTypes": types,
            "oldSchemaTypes": json.loads(row.get("types", "[]")), "mainWords": len(body.split()),
            "images": len(p.images), "links": len(p.links), "ids": p.ids,
        }
        totals[lang] += 1
        totals["images"] += len(p.images)
    for route, p in parsed.items():
        parent = counterpart[route] if route in counterpart and route.startswith("/fr/") else route
        service_city = re.fullmatch("/services/([^/]+)/([^/]+)", parent)
        handoff_ok = False
        for raw in p.links:
            if not check(raw and raw != "#", "empty anchor"):
                continue
            url = urlsplit(urljoin(HOST + route, raw))
            check(url.scheme in ("https", "mailto", "tel"), "unexpected link scheme", raw)
            if url.netloc != "dronecleaning.ca":
                external[raw] += 1
                continue
            totals["internalAnchors"] += 1
            check(not raw.startswith(("http:", "https:", "//")), "internal link leaves preview", raw)
            dest = path_of(url.geturl())
            if dest not in files:
                check((public / dest.lstrip("/")).is_file(), "missing internal target", raw)
                continue
            edges[route].add(dest)
            if url.fragment:
                totals["fragments"] += 1
                check(unquote(url.fragment) in parsed[dest].ids, "unresolved fragment", raw)
            if url.query:
                totals["queryAnchors"] += 1
                if dest in ("/get-a-quote", "/fr/soumission"):
                    params = parse_qsl(url.query, keep_blank_values=True)
                    if check(params and all(valid_preset(k, v) for k, v in params), "unrecognized quote parameter", [k for k, v in params]):
                        handoffs[dest + "?" + url.query].add(route)
                        if service_city:
                            expected_q = "/fr/soumission" if route.startswith("/fr/") else "/get-a-quote"
                            values = dict(params)
                            handoff_ok |= (dest == expected_q and values.get("service") == service_city[1]
                                           and values.get("city") == service_city[2])
        if service_city:
            if check(handoff_ok, "city page lacks matching quote selection"):
                totals["serviceCityHandoffs"] += 1
        if route in counterpart:
            check(counterpart[route] in edges[route], "missing translated page link", counterpart[route])
    for lang, home in [("en", "/"), ("fr", "/fr")]:
        distances = {home: 0}
        todo = collections.deque([home])
        while todo:
            here = todo.popleft()
            for dest in edges[here]:
                if dest not in distances and report["pages"][dest]["language"] == lang:
                    distances[dest] = distances[here] + 1
                    todo.append(dest)
        for route, row in report["pages"].items():
            if row["language"] == lang:
                row["clicksFromHome"] = distances.get(route)
                check(route in distances, "unreachable from own-language homepage")
    route = "all pages"
    for field, d in duplicate.items():
        for routes in d.values():
            check(len(routes) == 1, "duplicate " + field, routes, warn=field == "h1")
    report["externalLinks"] = dict(sorted(external.items()))
    report["assets"] = dict(sorted(cache.items()))
    report["quoteLinks"] = {k: sorted(v) for k, v in sorted(handoffs.items())}
    totals["distinctQuoteLinks"] = len(handoffs)
    totals = dict(totals)
    totals.update({
        "paths": len(parsed), "previousPaths": len(expected), "previousPairs": len(en_fr),
        "sitemap": len(sitemap), "previousSitemap": len(archived), "assets": len(cache),
        "assetTypes": dict(extensions), "schemaTypes": dict(schema_types),
        "distinctExternalLinks": len(external), "unreachable": sum(row["clicksFromHome"] is None for row in report["pages"].values()),
        "maxDepth": max((row["clicksFromHome"] or 0 for row in report["pages"].values()), default=0),
        "errors": len(report["errors"]), "warnings": len(report["warnings"]),
    })
    (args.out / "metadata.json").write_text(json.dumps({"summary": totals, **report}, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(json.dumps(totals, ensure_ascii=False))
    for k in ("errors", "warnings"):
        if report[k]:
            print(k, collections.Counter(e[1] for e in report[k]))
            for issue in report[k][:3]:
                print(str(issue)[:300])
    return 1 if report["errors"] else 0


if __name__ == "__main__":
    sys.exit(main())
