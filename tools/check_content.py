"""Verify every editorial and search export against archived bytes, without third-party modules.
Optionally compare a rebuilt site to the same independently parsed HTML. Python 3.9+.
Run from the repository root without -O.
"""

import argparse
import csv
import hashlib
import json
import re
from html import unescape
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit


def sha(b):
    return hashlib.sha256(b).hexdigest()


def flat(s):
    return "".join(s.split())


class CheckHTML(HTMLParser):
    def __init__(self, raw):
        super().__init__()
        self.in_body = self.in_main = self.in_title = False
        self.javascript = self.skip = False
        self.meta, self.link, self.anchors, self.images = [], [], [], []
        self.title, self.main, self.shell = [], [], []
        self.schema = []
        self.headings = []
        self.heading = None
        self.feed(raw.decode("utf8"))
        self.close()

    def handle_starttag(self, tag, attrs):
        att = {k: v or "" for k, v in attrs}
        if tag == "html":
            self.lang = att.get("lang")
        if tag == "title":
            self.in_title = True
        if tag == "meta" and att.get("http-equiv", "").lower() != "content-security-policy":
            self.meta.append(att)
        if tag == "link":
            self.link.append(att)
        if tag == "body":
            self.in_body = True
        if tag == "main":
            self.in_main = True
        if tag in ("style", "script"):
            self.skip = True
            if att.get("type") == "application/ld+json":
                self.javascript = True
        if re.fullmatch("h[1-6]", tag):
            self.heading = []
        if tag == "a":
            self.anchors.append(att["href"])
        if tag == "img":
            self.images.append(att)

    def handle_endtag(self, tag):
        if tag == "title":
            self.in_title = False
        if tag == "body":
            self.in_body = False
        if tag == "main":
            self.in_main = False
        if tag in ("style", "script"):
            self.skip = self.javascript = False
        if re.fullmatch("h[1-6]", tag):
            self.headings.append((int(tag[1]), flat("".join(self.heading))))
            self.heading = None

    def handle_data(self, value):
        if self.javascript:
            self.schema.append(json.loads(value))
        if self.skip:
            return
        if self.in_title:
            self.title.append(value)
        if self.heading is not None:
            self.heading.append(value)
        if self.in_body:
            (self.main if self.in_main else self.shell).append(value)


def check_files(index):
    for name, expected in index.items():
        data = Path(name).read_bytes()
        assert len(data) == expected["bytes"] and sha(data) == expected["sha256"], name
        if name.endswith(".json"):
            json.loads(data)
        if name.endswith(".csv"):
            table = list(csv.reader(data.decode("utf8").splitlines(keepends=True)))
            assert len(table) > 1 and all(len(line) == len(table[0]) for line in table), name


def md_body(text):
    result = []
    for line in text.split("\n\n")[3:]:
        if line.strip() == "---":
            continue
        value = re.sub(r"^(?:#{1,6} |- )", "", line.strip())
        if value.startswith("**") and value.endswith("**"):
            value = value[2:-2]
        if len(value) == 2 and value.startswith("\\"):
            value = value[1:]
        result.append(unescape(value))
    return flat("".join(result))


def check_page(row, entry, original, site):
    url = row["url"]
    recorded = json.loads(Path(row["json"]).read_bytes())
    assert recorded["url"] == entry["url"] == url
    raw = Path(recorded["original"]).read_bytes()
    assert sha(raw) == recorded["originalSHA256"] == original["sha256"]
    rec = CheckHTML(raw)
    seo = recorded["seo"]
    assert "".join(rec.title) == seo["title"] == entry["title"] == row["title"], url
    assert rec.lang == seo["htmlLang"] == row["htmlLang"]
    assert rec.meta == seo["meta"] and rec.link == seo["linkTags"], url
    assert rec.schema == seo["jsonLD"] and len(rec.schema) == int(row["jsonLD"])
    assert rec.headings == [(x["level"], flat(x["text"])) for x in seo["headings"]], url
    assert rec.anchors == [a["href"] for a in recorded["anchors"]], url
    assert rec.images == recorded["media"], url
    for field, fragments in [("sections", rec.main), ("sharedCopy", rec.shell)]:
        copy = [b["text"] for s in recorded[field] for b in s["blocks"]]
        assert flat("".join(copy)) == flat("".join(fragments)), (url, field)
    main = flat("".join(rec.main))
    assert main == flat(entry["text"]), url
    assert main == md_body(Path(row["markdown"]).read_text(encoding="utf8")), url
    assert (
        entry["md"] == row["markdown"].split("/", 1)[1] and entry["data"] == row["json"].split("/", 1)[1]
    )
    for obj in [n for block in rec.schema for n in (block if isinstance(block, list) else [block])]:
        if obj["@type"] == "BreadcrumbList":
            assert obj["itemListElement"][-1]["item"] == row["canonical"]
        if obj["@type"] in ("Service", "Article"):
            assert (
                obj["inLanguage"] == rec.lang
                and obj.get("url", obj.get("mainEntityOfPage")) == row["canonical"]
            )
        if obj["@type"] == "Article":
            assert obj["headline"] == row["h1"]
    if site:
        local = CheckHTML((site / row["path"].lstrip("/") / "index.html").read_bytes())
        assert local.title == rec.title and local.lang == rec.lang, url
        assert local.headings == rec.headings and local.schema == rec.schema, url
        assert local.meta == rec.meta and local.images == rec.images, url
        for kind in ("canonical", "alternate", "icon"):
            assert [x for x in local.link if x.get("rel") == kind] == [
                x for x in rec.link if x.get("rel") == kind
            ], url
        assert local.anchors == [a["renderedHref"] for a in recorded["anchors"]], url
        assert flat("".join(local.main)) == main and flat("".join(local.shell)) == flat(
            "".join(rec.shell)
        ), url


def main():
    if not __debug__:
        raise SystemExit("Use Python without -O. Checks require assertions.")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--site", type=Path, help="Also verify a pristine rebuilt site, for example --site site"
    )
    args = parser.parse_args()
    manifest = json.loads(Path("content/files.json").read_bytes())
    check_files(manifest)
    lookup = Path("content/index.html").read_text(encoding="utf8")
    search = json.loads(lookup.split('id="catalogue">', 1)[1].split("</script>", 1)[0])
    pages = {e["url"]: e for e in search["pages"]}
    raw = {
        r["url"]: r
        for r in json.loads(Path("archive/resources.json").read_bytes())
        if r["kind"] == "page"
    }
    rows = list(
        csv.DictReader(Path("content/pages.csv").read_text(encoding="utf8").splitlines(keepends=True))
    )
    assert len(rows) == len(pages) == len(raw) == len(search["pages"]) == 298
    assert set(raw) == set(pages) == {row["url"] for row in rows}
    for row in rows:
        url = row["url"]
        check_page(row, pages[url], raw[url], args.site)
    for entry in search["resources"]:
        data = Path(entry["file"]).read_bytes()
        assert sha(data) == entry["sha256"] and len(data) == entry["bytes"], entry["file"]
    literal_sources = json.loads(Path("content/literals.json").read_bytes())
    for sources in literal_sources.values():
        for ref in sources:
            source = Path("archive/original/dronecleaning.ca") / urlsplit(ref["source"]).path.lstrip("/")
            data = source.read_text(encoding="utf8")[ref["startCharacter"] : ref["endCharacterExclusive"]]
            assert sha(data.encode("utf8")) == ref["literalSHA256"], ref
    print(
        f"Matched {len(rows)} pages, {len(manifest)} indexed exports, {len(literal_sources)} script data sets and "
        f"{len(search['resources'])} archived response records"
        + (f" against {args.site} and the original" if args.site else "")
    )


if __name__ == "__main__":
    main()
