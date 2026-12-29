#!/usr/bin/env python3
"""Build and validate the static Helio Heritage Foods site for GitHub Pages."""
from __future__ import annotations

import re
import shutil
import xml.etree.ElementTree as ET
from pathlib import Path
from urllib.parse import unquote, urlparse

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "_site"
ADSENSE = '<script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client=ca-pub-3686465581284643" crossorigin="anonymous"></script>'

# Retired spice-shop-era URLs now point directly to the closest current editorial
# destination. Unrelated retired pages return readers to the publication homepage.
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

def build() -> None:
    if OUT.exists():
        shutil.rmtree(OUT)
    shutil.copytree(
        ROOT,
        OUT,
        ignore=shutil.ignore_patterns(".git", ".github", "_site", "__pycache__", "scripts"),
    )

    # Publish a clean direct redirect for old URLs rather than a two-hop redirect.
    blog_dir = OUT / "blog"
    for old_name, destination in LEGACY_REDIRECTS.items():
        old_page = blog_dir / old_name
        if old_page.exists():
            old_page.write_text(redirect_page(destination), encoding="utf-8")
    blog_index = blog_dir / "index.html"
    if blog_index.exists():
        blog_index.write_text(redirect_page("/"), encoding="utf-8")

    # Auto ads: apply the loader to indexable editorial pages only. Redirects and
    # utility pages are excluded. Existing tags are left untouched, preventing duplicates.
    injected = 0
    skipped = 0
    for page in blog_dir.glob("*.html"):
        html = page.read_text(encoding="utf-8")
        if re.search(r"<meta[^>]+name=[\"']robots[\"'][^>]+noindex", html, re.I):
            skipped += 1
            continue
        if "adsbygoogle.js?client=ca-pub-3686465581284643" in html:
            skipped += 1
            continue
        if not re.search(r'</head\s*>', html, re.I):
            raise SystemExit(f"Cannot inject AdSense loader; missing </head>: {page.relative_to(OUT)}")
        html = re.sub(r'</head\s*>', ADSENSE + "\n</head>", html, count=1, flags=re.I)
        page.write_text(html, encoding="utf-8")
        injected += 1

    # Sitemap URLs must resolve to files in the publication artifact.
    sitemap = OUT / "sitemap.xml"
    if not sitemap.exists():
        raise SystemExit("sitemap.xml is missing from the publication artifact")
    root = ET.parse(sitemap).getroot()
    missing = []
    for loc in root.findall(".//{*}loc"):
        parsed = urlparse(loc.text or "")
        rel = unquote(parsed.path.lstrip("/"))
        target = OUT / (rel or "index.html")
        if target.is_dir():
            target = target / "index.html"
        if not target.is_file():
            missing.append(loc.text)
    if missing:
        raise SystemExit("Sitemap references missing files:\\n" + "\\n".join(missing))

    # Validate that each non-redirect article page has exactly one AdSense loader.
    article_pages = [p for p in blog_dir.glob("*.html") if not re.search(
        r"<meta[^>]+name=[\"']robots[\"'][^>]+noindex", p.read_text(encoding="utf-8"), re.I
    )]
    bad_ads = []
    for page in article_pages:
        count = page.read_text(encoding="utf-8").count("adsbygoogle.js?client=ca-pub-3686465581284643")
        if count != 1:
            bad_ads.append((str(page.relative_to(OUT)), count))
    if bad_ads:
        raise SystemExit(f"AdSense loader count is not exactly one: {bad_ads}")

    print(f"Built {OUT}")
    print(f"Indexable article pages: {len(article_pages)}")
    print(f"AdSense loaders injected: {injected}; existing/skipped: {skipped}")
    print(f"Legacy redirects normalised: {len(LEGACY_REDIRECTS) + int(blog_index.exists())}")
    print("Sitemap file targets: all valid")

if __name__ == "__main__":
    build()
