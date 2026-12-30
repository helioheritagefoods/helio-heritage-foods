#!/usr/bin/env python3
"""Build and validate the static Helio Heritage Foods site for GitHub Pages."""
from __future__ import annotations

import json
import re
import shutil
import xml.etree.ElementTree as ET
from pathlib import Path
from urllib.parse import unquote, urlparse

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "_site"
ADSENSE = '<script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client=ca-pub-3686465581284643" crossorigin="anonymous"></script>'
ROBOTS_NOINDEX = r'<meta[^>]+name="robots"[^>]+noindex'

LEGACY_REDIRECTS = {
    "authentic-kolhapuri-tambda-rassa.html": "/blog/tambda-pandhra-rassa-kolhapur.html",
    "byadgi-vs-kashmiri-vs-lavangi-chilli.html": "/blog/lavangi-mirchi.html",
    "garam-masala-vs-kolhapuri-masala.html": "/blog/kolhapuri-masala-history.html",
    "how-to-use-coriander-powder.html": "/",
    "how-to-use-red-chilli-powder.html": "/blog/lavangi-mirchi.html",
    "indian-spice-storage-guide.html": "/",
    "kolhapuri-kanda-lasun-masala-deep-guide.html": "/blog/kolhapuri-masala-history.html",
    "kolhapuri-kanda-lasun-masala.html": "/blog/kolhapuri-masala-history.html",
    "maharashtrian-spice-pantry.html": "/blog/traditional-vs-modern-spice-processing.html",
    "maharashtrian-spices-guide-marathi.html": "/blog/traditional-vs-modern-spice-processing-mr.html",
    "masala-for-50-meals.html": "/",
    "matki-usal-spice-timing.html": "/",
    "spices-for-bharli-vangi.html": "/",
    "whole-coriander-vs-powder.html": "/",
    "why-chilli-powder-colours-curry.html": "/blog/lavangi-mirchi.html",
}

def redirect_page(target: str) -> str:
    return f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex,follow">
<meta http-equiv="refresh" content="0;url={target}">
<link rel="canonical" href="https://helioheritagefoods.in{target}">
<title>Page moved | Helio Heritage Foods</title>
<script>location.replace({target!r});</script>
</head>
<body><main><p>This page has moved. <a href="{target}">Continue to Helio Heritage Foods</a>.</p></main></body>
</html>
'''

def local_file(relative_url: str) -> Path:
    parsed = urlparse(relative_url)
    rel = unquote(parsed.path.lstrip("/"))
    target = OUT / (rel or "index.html")
    return target / "index.html" if target.is_dir() else target

def build() -> None:
    if OUT.exists():
        shutil.rmtree(OUT)
    shutil.copytree(
        ROOT,
        OUT,
        ignore=shutil.ignore_patterns(".git", ".github", "_site", "__pycache__", "scripts"),
    )

    from editorial_enhancements import enhance_site
    enhance_site()

    blog_dir = OUT / "blog"
    for old_name, destination in LEGACY_REDIRECTS.items():
        old_page = blog_dir / old_name
        if old_page.exists():
            if destination != "/" and not local_file(destination).is_file():
                raise SystemExit(f"Legacy redirect target does not exist: {old_name} -> {destination}")
            old_page.write_text(redirect_page(destination), encoding="utf-8")
    blog_index = blog_dir / "index.html"
    if blog_index.exists():
        blog_index.write_text(redirect_page("/"), encoding="utf-8")

    sitemap = OUT / "sitemap.xml"
    if not sitemap.exists():
        raise SystemExit("sitemap.xml is missing from the publication artifact")
    root = ET.parse(sitemap).getroot()
    article_paths = []
    missing = []
    hreflang_errors = []
    for url_node in root.findall(".//{*}url"):
        loc_node = url_node.find("{*}loc")
        if loc_node is None or not loc_node.text:
            continue
        loc = loc_node.text
        target = local_file(loc)
        if not target.is_file():
            missing.append(loc)
        if "/blog/" in urlparse(loc).path and urlparse(loc).path.endswith(".html"):
            article_paths.append(target)
            alternates = {
                link.attrib.get("hreflang"): link.attrib.get("href")
                for link in url_node.findall("{*}link")
            }
            for code in ("en-IN", "mr-IN", "x-default"):
                href = alternates.get(code)
                if not href:
                    hreflang_errors.append(f"{loc}: missing {code}")
                elif not local_file(href).is_file():
                    hreflang_errors.append(f"{loc}: {code} target missing: {href}")
    if missing:
        raise SystemExit("Sitemap references missing files:\n" + "\n".join(missing))
    if hreflang_errors:
        raise SystemExit("Invalid sitemap language alternates:\n" + "\n".join(hreflang_errors))

    # Inject Auto ads loader on every sitemap-listed article/hub page, once only.
    injected = 0
    for page in article_paths:
        html = page.read_text(encoding="utf-8")
        if not re.search(ROBOTS_NOINDEX, html, re.I) and "adsbygoogle.js?client=ca-pub-3686465581284643" not in html:
            if not re.search(r'</head\s*>', html, re.I):
                raise SystemExit(f"Cannot inject AdSense loader; missing </head>: {page.relative_to(OUT)}")
            html = re.sub(r'</head\s*>', ADSENSE + "\n</head>", html, count=1, flags=re.I)
            page.write_text(html, encoding="utf-8")
            injected += 1

    errors = []
    content_pages = 0
    for page in article_paths:
        html = page.read_text(encoding="utf-8")
        if re.search(ROBOTS_NOINDEX, html, re.I):
            continue
        content_pages += 1
        checks = {
            "title": bool(re.search(r"<title[^>]*>.*?</title>", html, re.I | re.S)),
            "description": bool(re.search(r'<meta[^>]+name="description"', html, re.I)),
            "canonical": bool(re.search(r'<link[^>]+rel="canonical"', html, re.I)),
            "one H1": len(re.findall(r"<h1\b", html, re.I)) == 1,
            "language": bool(re.search(r'<html[^>]+lang="[^"]+', html, re.I)),
            "AdSense loader": html.count("adsbygoogle.js?client=ca-pub-3686465581284643") == 1,
            "image alt text": not any(
                not re.search(r'\balt="[^"]*"', img, re.I)
                for img in re.findall(r"<img\b[^>]*>", html, re.I)
            ),
        }
        for label, passed in checks.items():
            if not passed:
                errors.append(f"{page.relative_to(OUT)}: {label}")
        for block in re.findall(r'<script[^>]+type="application/ld\+json"[^>]*>(.*?)</script>', html, re.I | re.S):
            try:
                json.loads(block)
            except Exception as exc:
                errors.append(f"{page.relative_to(OUT)}: invalid JSON-LD ({exc})")

    ads_txt = OUT / "ads.txt"
    if not ads_txt.is_file() or "pub-3686465581284643" not in ads_txt.read_text(encoding="utf-8"):
        errors.append("ads.txt: publisher declaration missing")
    homepage = (OUT / "index.html").read_text(encoding="utf-8")
    if homepage.count("adsbygoogle.js?client=ca-pub-3686465581284643") != 1:
        errors.append("index.html: AdSense loader must appear exactly once")
    if "/assets/turmeric-powder.jpg" in homepage or "/assets/turmeric-roots.jpg" in homepage:
        errors.append("index.html: unverified turmeric images are still referenced")
    grid_match = re.search(r'<div[^>]+id="storyGrid"[^>]*>([\s\S]*?)</div>\s*</section>', homepage, re.I)
    if not grid_match:
        errors.append("index.html: story grid not found for mobile-card QA")
    else:
        grid_html = grid_match.group(1)
        pairs = dict(re.findall(r"'(/blog/[^']+\.html)':'(/blog/[^']+\.html)'", homepage))
        if len(pairs) != 62:
            errors.append(f"index.html: expected 62 bilingual article mappings, found {len(pairs)}")
        cards = re.findall(r"<article\b([^>]*)>([\s\S]*?)</article>", grid_html, re.I)
        for number, (attrs, body) in enumerate(cards, start=1):
            if "batch2" not in attrs and 'class="card-image-link"' not in body:
                errors.append(f"index.html: story card {number} is missing its responsive media wrapper")
            for href in re.findall(r'href="(/blog/[^"]+\.html)"', body):
                english_href = href[:-8] + ".html" if href.endswith("-mr.html") else href
                expected = english_href[:-5] + "-mr.html"
                if pairs.get(english_href) != expected:
                    errors.append(f"index.html: story card {number} has no matching language route for {href}")
    if errors:
        raise SystemExit("Site QA failed:\n" + "\n".join(errors))

    print(f"Built {OUT}")
    print(f"Indexable article/hub pages validated: {content_pages}")
    print(f"AdSense loaders injected during build: {injected}")
    print(f"Legacy redirects normalised: {len(LEGACY_REDIRECTS) + int(blog_index.exists())}")
    print("Sitemap targets, hreflang pairs, SEO metadata, H1, image alt, JSON-LD and ads.txt: PASS")

if __name__ == "__main__":
    build()
