#!/usr/bin/env python3
"""Validate the actual built public artifact, including social metadata."""
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urlsplit
import json
import re
import struct
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
DIST = ROOT / "dist"
HOST = "https://orthoepical.com"
IMAGE = HOST + "/assets/social-card-v2.png"
ROUTES = ["/", "/orthoepical-error/", "/methodology/", "/global-50/"]

class Page(HTMLParser):
    def __init__(self, content):
        super().__init__(convert_charrefs=True)
        self.meta = {}
        self.canonical = []
        self.links = []
        self.h1 = 0
        self.ids = set()
        self.ld = []
        self.in_ld = False
        self.feed(content)
    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "meta":
            key = a.get("property") or a.get("name")
            if key:
                assert key not in self.meta, ("duplicate meta", key)
                self.meta[key] = a.get("content", "")
        if tag == "link" and a.get("rel") == "canonical":
            self.canonical.append(a["href"])
        if tag in ("a", "link", "script"):
            link = a.get("href") or a.get("src")
            if link:
                self.links.append(link)
        if "id" in a:
            assert a["id"] not in self.ids, ("duplicate id", a["id"])
            self.ids.add(a["id"])
        if tag == "h1":
            self.h1 += 1
        if tag == "script" and a.get("type") == "application/ld+json":
            self.in_ld = True
    def handle_endtag(self, tag):
        if tag == "script":
            self.in_ld = False
    def handle_data(self, data):
        if self.in_ld:
            self.ld.append(json.loads(data))

def target(path):
    p = DIST / path.lstrip("/")
    return p / "index.html" if path.endswith("/") else p

def main():
    pages = {r: Page(target(r).read_text(encoding="utf-8")) for r in ROUTES}
    for r, p in pages.items():
        assert p.h1 == 1, r
        assert p.canonical == [HOST+r], r
        assert p.meta["og:url"] == HOST+r, r
        for k in ("og:title", "og:description", "og:image:alt", "twitter:title", "twitter:description", "twitter:image:alt", "description"):
            assert p.meta[k], (r,k)
        for k in ("og:image","og:image:secure_url","twitter:image"):
            assert p.meta[k] == IMAGE, (r,k)
        assert p.meta["og:image:type"] == "image/png"
        assert p.meta["og:image:width"] == "1200"
        assert p.meta["og:image:height"] == "630"
        assert p.meta["twitter:card"] == "summary_large_image"
        assert p.ld, r
        for link in p.links:
            u = urlsplit(link)
            if u.scheme or u.netloc:
                continue
            path = u.path or r
            assert target(path).is_file(), (r,link)
            if u.fragment:
                assert path in pages and u.fragment in pages[path].ids, (r,link)
    assert pages["/global-50/"].meta["robots"] == "noindex,follow"
    assert "Dataset" not in json.dumps(pages["/global-50/"].ld)
    term = (ROOT/"terminology/orthoepical-error.md").read_text(encoding="utf-8")
    definition = term.split("## Definition\n",1)[1].split("\n\n",1)[0].strip()
    assert pages["/orthoepical-error/"].ld[0]["description"] == definition
    assert pages["/"].ld[0]["@graph"][1]["description"] == definition
    png = (DIST/"assets/social-card-v2.png").read_bytes()
    assert png[:8] == b"\x89PNG\r\n\x1a\n" and png[12:16] == b"IHDR"
    assert struct.unpack(">II",png[16:24]) == (1200,630)
    assert len(png) < 5_000_000
    sitemap = ET.parse(DIST/"sitemap.xml")
    assert {n.text for n in sitemap.findall(".//{http://www.sitemaps.org/schemas/sitemap/0.9}loc")} == {HOST+r for r in ROUTES if r != "/global-50/"}
    assert not any((DIST/x).exists() for x in ("governance","terminology","design","scripts",".github","data","publication","licensing","methodology/evidence-acceptance.md","LICENSING.md","CITATION.cff"))
    # Dual-color wordmark: segmented visually, never in plain text, titles or metadata.
    wm = '<span class="wm-ortho">Ortho</span><span class="wm-epical">epical</span></span>'
    for r in ROUTES:
        html = target(r).read_text(encoding="utf-8")
        assert html.count(wm) == 2, (r, "header and footer wordmark")
        assert 'aria-label="Orthoepical home"' in html and 'role="img" aria-label="Orthoepical"' in html, r
        assert not re.search(r"Ortho[\s.\-·]+epical", re.sub(r"<[^>]+>", "", html)), (r, "separator in wordmark")
        assert "Orthoepical" in pages[r].meta["og:title"] or r == "/global-50/" or "Orthoepical" in pages[r].meta["og:site_name"]
    # Acquisition pathway: direct contact, verified listing, no published price.
    home = target("/").read_text(encoding="utf-8")
    assert 'href="mailto:agent@sohadot.com?subject=Orthoepical.com%20acquisition%20inquiry"' in home
    assert 'href="https://www.afternic.com/domain/orthoepical.com"' in home
    for f in DIST.rglob("*.html"):
        assert not re.search(r"(\$|USD|€)\s?\d", f.read_text(encoding="utf-8")), (f, "price published")
    # Licensing boundary: no blanket license, proposed grants inactive until approved.
    manifest = json.loads((ROOT/"licensing/manifest.json").read_text(encoding="utf-8"))
    assert not (ROOT/"LICENSE").exists() and not (ROOT/"LICENSE.md").exists(), "blanket license file"
    if manifest["status"] == "active":
        assert (ROOT/"LICENSES/CC-BY-4.0.txt").is_file() and (ROOT/"LICENSES/MIT.txt").is_file()
    else:
        assert manifest["status"] == "proposed" and not (ROOT/"LICENSES").exists()
    # Public reporting example must equal the schema-validated example file.
    m = re.search(r'<code id="example-record">(.*?)</code>', target("/orthoepical-error/").read_text(encoding="utf-8"), re.S)
    import html as _h
    assert json.loads(_h.unescape(m.group(1))) == json.loads((ROOT/"terminology/examples/contextual-mismatch.json").read_text(encoding="utf-8"))
    print("PASS: four routes, links, canonical URLs, metadata, term consistency, PNG, sitemap, publication boundary, wordmark, acquisition, licensing boundary")

if __name__ == "__main__":
    main()
