#!/usr/bin/env python3
"""Build-time editorial metadata, topic, image and link checks for Helio Heritage Foods."""
from __future__ import annotations

import hashlib
import html
import json
import os
import re
import subprocess
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import date, datetime
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "_site"
BASE = "https://helioheritagefoods.in"
REVIEWED_ON = "2026-12-30"
AUTHOR = "Helio Heritage Foods Editorial Desk"
TOPICS = {
    "history": ("History & heritage", "इतिहास आणि वारसा"),
    "food": ("Food & cooking", "अन्न आणि पाककला"),
    "ingredients": ("Spices & ingredients", "मसाले आणि जिन्नस"),
    "agriculture": ("Farming & crops", "शेती आणि पिके"),
    "markets": ("Markets & livelihoods", "बाजारपेठा आणि उपजीविका"),
    "landscape": ("Land, water & environment", "भूमी, पाणी आणि पर्यावरण"),
    "festivals": ("Festivals & traditions", "सण आणि परंपरा"),
    "communities": ("Communities & society", "समाज आणि समुदाय"),
}

def topic_keys(slug: str) -> list[str]:
    s = slug.lower()
    rules = [
        ("history", ("history", "heritage", "temple", "fort", "shahu", "baburao", "turambe", "cinema")),
        ("festivals", ("jatra", "urus", "yatra", "utsav", "modak", "ganeshotsav")),
        ("markets", ("market", "bazaar", "trade", "route", "cooperative", "pastoral", "dhangar", "women-grain")),
        ("landscape", ("river", "dam", "spring", "groundwater", "laterite", "western-ghats", "panhala", "soil", "water", "wild-edible")),
        ("agriculture", ("farm", "crop", "rice", "grain", "seed", "orchard", "manure", "soybean", "groundnut", "horticulture", "storage")),
        ("ingredients", ("spice", "masala", "chilli", "mirchi", "turmeric", "kokum", "jaggery", "bamboo", "jackfruit", "pulse")),
        ("food", ("food", "dish", "rassa", "misal", "bhakri", "poli", "kharvas", "pedha", "barfi", "bhadang", "thalipeeth", "ghavan", "ambil", "papad", "chakli", "cookware", "cooking", "banana-leaf")),
        ("communities", ("community", "women", "dhangar", "talim", "kushti", "warana", "dairy", "cinema", "shahu")),
        ("history", ("kolhapur-jatra",)),
    ]
    found = [key for key, words in rules if any(word in s for word in words)]
    if not found:
        found = ["history"]
    # Keep a stable primary label and no more than three useful filters.
    return found[:3]

def git_date(path: str, first: bool) -> str | None:
    args = ["git", "log", "--follow", "--format=%aI"]
    if first:
        args.append("--reverse")
    args.extend(["--", path])
    try:
        result = subprocess.run(args, cwd=ROOT, check=False, capture_output=True, text=True, timeout=15)
        values = [line.strip() for line in result.stdout.splitlines() if line.strip()]
        if values:
            return datetime.fromisoformat(values[0].replace("Z", "+00:00")).date().isoformat()
    except Exception:
        pass
    return None

def clean_text(value: str) -> str:
    return html.unescape(re.sub(r"<[^>]+>", " ", value)).replace("\u00a0", " ").strip()

def format_marathi_date(value: str) -> str:
    dt = datetime.fromisoformat(value)
    months = {
        "Jan": "जानेवारी", "Feb": "फेब्रुवारी", "Mar": "मार्च", "Apr": "एप्रिल",
        "May": "मे", "Jun": "जून", "Jul": "जुलै", "Aug": "ऑगस्ट",
        "Sep": "सप्टेंबर", "Oct": "ऑक्टोबर", "Nov": "नोव्हेंबर", "Dec": "डिसेंबर",
    }
    return f"{dt.day} {months[dt.strftime('%b')]} {dt.year}"

def canonical_source(src: str) -> str:
    p = urllib.parse.urlsplit(src)
    return (p.netloc.lower() + p.path).rstrip("/")

def image_dimensions(path: Path) -> tuple[int, int]:
    with Image.open(path) as im:
        return im.size

_HOST_GUARD = threading.Lock()
_HOST_LOCKS: dict[str, threading.Lock] = {}
_HOST_LAST: dict[str, float] = {}
FAILED_IMAGE_SOURCES: set[str] = set()

def rate_limit_host(host: str, interval: float = 0.5) -> None:
    with _HOST_GUARD:
        lock = _HOST_LOCKS.setdefault(host, threading.Lock())
    with lock:
        elapsed = time.monotonic() - _HOST_LAST.get(host, 0.0)
        if elapsed < interval:
            time.sleep(interval - elapsed)
        _HOST_LAST[host] = time.monotonic()

def optimize_image(src: str, page: Path, issues: list[str]) -> tuple[str, int | None, int | None]:
    parsed = urllib.parse.urlsplit(src)
    if parsed.scheme in ("http", "https"):
        # All remote editorial images are downloaded locally; the caption audit separately checks rights evidence.
        key = canonical_source(src)
        digest = hashlib.sha256(key.encode("utf-8")).hexdigest()[:20]
        target = OUT / "assets" / "editorial" / (digest + ".webp")
        if key in FAILED_IMAGE_SOURCES:
            return src, None, None
        if not target.exists():
            try:
                host = parsed.netloc.lower()
                if "wikimedia.org" in host:
                    rate_limit_host(host, 0.6)
                request = urllib.request.Request(src, headers={"User-Agent": "HelioHeritageFoodsEditorial/1.0 (+https://helioheritagefoods.in/; mailto:info@helioheritagefoods.com)"})
                with urllib.request.urlopen(request, timeout=25) as response:
                    raw = response.read()
                target.parent.mkdir(parents=True, exist_ok=True)
                temp = target.with_suffix(".download")
                temp.write_bytes(raw)
                with Image.open(temp) as im:
                    if im.format not in ("JPEG", "PNG", "WEBP", "TIFF", "BMP"):
                        raise ValueError("unsupported or animated image format: " + str(im.format))
                    im.convert("RGBA" if "A" in im.getbands() else "RGB").save(target, "WEBP", quality=84, method=6)
                temp.unlink(missing_ok=True)
            except Exception as exc:
                FAILED_IMAGE_SOURCES.add(key)
                issues.append(f"Image download/convert failed: {src} ({exc})")
                target.unlink(missing_ok=True)
                return src, None, None
        try:
            w, h = image_dimensions(target)
            return "/assets/editorial/" + target.name, w, h
        except Exception as exc:
            issues.append(f"Optimized image unreadable: {target.name} ({exc})")
            return src, None, None

    local = urllib.parse.unquote(parsed.path)
    if not local:
        return src, None, None
    if local.startswith("/"):
        source = OUT / local.lstrip("/")
    else:
        source = (page.parent / local).resolve()
    if not source.is_file() or source.suffix.lower() in (".svg", ".gif", ".webp"):
        try:
            if source.is_file():
                w, h = image_dimensions(source)
                return src, w, h
        except Exception:
            pass
        return src, None, None
    digest = hashlib.sha256(str(source.relative_to(OUT)).encode("utf-8")).hexdigest()[:20]
    target = OUT / "assets" / "editorial" / (digest + ".webp")
    if not target.exists():
        try:
            target.parent.mkdir(parents=True, exist_ok=True)
            with Image.open(source) as im:
                im.convert("RGBA" if "A" in im.getbands() else "RGB").save(target, "WEBP", quality=84, method=6)
        except Exception as exc:
            issues.append(f"Local image conversion failed: {source} ({exc})")
            return src, None, None
    w, h = image_dimensions(target)
    return "/assets/editorial/" + target.name, w, h

def add_image_attributes(tag: str, src: str, width: int | None, height: int | None, alt_fallback: str) -> str:
    def set_attr(name: str, value: str) -> str:
        nonlocal tag
        pattern = rf'\b{name}\s*=\s*(["\']).*?\1'
        replacement = f'{name}="{html.escape(value, quote=True)}"'
        if re.search(pattern, tag, re.I):
            tag = re.sub(pattern, replacement, tag, count=1, flags=re.I)
        else:
            tag = tag[:-1] + " " + replacement + ">"
        return tag
    tag = set_attr("src", src)
    if width and height:
        set_attr("width", str(width))
        set_attr("height", str(height))
    if not re.search(r'\balt\s*=\s*["\'][^"\']+["\']', tag, re.I):
        set_attr("alt", alt_fallback or "Editorial photograph for Helio Heritage Foods")
    if not re.search(r'\bdecoding=', tag, re.I):
        tag = tag[:-1] + ' decoding="async">'
    return tag

def licence_label(href: str) -> str | None:
    u = href.lower()
    for version in ("4.0", "3.0", "2.5", "2.0"):
        if f"creativecommons.org/licenses/by-sa/{version}" in u: return "CC BY-SA " + version
    for version in ("4.0", "3.0", "2.5", "2.0"):
        if f"creativecommons.org/licenses/by/{version}" in u: return "CC BY " + version
    if "creativecommons.org/publicdomain/zero/1.0" in u: return "CC0 1.0"
    if "creativecommons.org/publicdomain/mark/1.0" in u: return "Public domain"
    if "pexels.com/license" in u: return "Pexels License"
    if "unsplash.com/license" in u: return "Unsplash License"
    return None

def normalize_caption_licences(content: str, page: Path, issues: list[str]) -> str:
    """Align caption wording with a single explicit licence URL; the URL itself still needs source verification."""
    def fix_figure(match: re.Match) -> str:
        figure = match.group(0)
        cap = re.search(r"(<figcaption\b[^>]*>)([\s\S]*?)(</figcaption>)", figure, re.I)
        if not cap:
            return figure
        body = cap.group(2)
        links = re.findall(r"<a\b[^>]*href=[\"']([^\"']+)[\"'][^>]*>([\s\S]*?)</a>", body, re.I)
        licences = [(href, licence_label(href)) for href, _ in links if licence_label(href)]
        if len(licences) != 1:
            return figure
        href, expected = licences[0]
        if not expected:
            return figure
        names = re.findall(r"CC BY-SA [0-9.]+|CC BY [0-9.]+|CC0 [0-9.]+|Public domain|Pexels License|Unsplash License", clean_text(body), re.I)
        if any(name.lower() != expected.lower() for name in names):
            issues.append(f"{page.relative_to(OUT)}: caption licence wording aligned to its explicit licence URL ({expected}); verify that URL against the source file.")
            for name in set(names):
                if name.lower() != expected.lower():
                    body = re.sub(re.escape(name), expected, body, flags=re.I)
        link_pattern = re.compile(r"(<a\b[^>]*href=[\"']" + re.escape(href) + r"[\"'][^>]*>)([\s\S]*?)(</a>)", re.I)
        body = link_pattern.sub(lambda m: m.group(1) + html.escape(expected) + m.group(3), body, count=1)
        return figure.replace(cap.group(0), cap.group(1) + body + cap.group(3), 1)
    return re.sub(r"<figure\b[\s\S]*?</figure>", fix_figure, content, flags=re.I)

def caption_issues(page: Path, content: str, issues: list[str]) -> None:
    figures = re.findall(r"<figure\b[\s\S]*?</figure>", content, re.I)
    for n, figure in enumerate(figures, 1):
        if not re.search(r"<img\b", figure, re.I):
            continue
        caption = re.search(r"<figcaption\b[^>]*>([\s\S]*?)</figcaption>", figure, re.I)
        if not caption:
            issues.append(f"{page.relative_to(OUT)} figure {n}: missing caption/credit")
            continue
        body = caption.group(1)
        if not re.search(r"(?:Photo|Photograph|Artwork|Artwork reproduction|Image)\s*(?::|by\b)|photographed\s+by\b|(?:छायाचित्र|फोटो|चित्र)\s*[:：]?", body, re.I):
            issues.append(f"{page.relative_to(OUT)} figure {n}: photographer/creator credit not explicit")
        licence_links = re.findall(r'<a\b[^>]*href=["\']([^"\']+)["\'][^>]*>([\s\S]*?)</a>', body, re.I)
        labels = [(licence_label(href), clean_text(label)) for href, label in licence_links if licence_label(href)]
        if not labels:
            issues.append(f"{page.relative_to(OUT)} figure {n}: licence link not verified")
        else:
            names = re.findall(r"CC BY-SA [0-9.]+|CC BY [0-9.]+|CC0 [0-9.]+|Public domain|Pexels License|Unsplash License", clean_text(body), re.I)
            for expected, visible in labels:
                if expected and (expected.lower() not in visible.lower() or any(name.lower() != expected.lower() for name in names)):
                    issues.append(f"{page.relative_to(OUT)} figure {n}: licence text/link mismatch ({visible} vs {expected}; caption names {names})")
        plain = clean_text(body).lower()
        if re.search(r"\bnot (?:a |an |the )?(?:photograph|photo|image|picture|depiction|sample)\b", plain) and not re.search(r"representative|illustrative|context|प्रतिनिधिक|संदर्भ", plain):
            issues.append(f"{page.relative_to(OUT)} figure {n}: says image is not the subject without a representative-context label")

def metadata_for(page: Path) -> tuple[str | None, str | None]:
    rel = str(page.relative_to(OUT))
    published = git_date(rel, True)
    modified = git_date(rel, False)
    return published, modified

def inject_head(html_text: str, additions: str) -> str:
    return re.sub(r"</head\s*>", additions + "\n</head>", html_text, count=1, flags=re.I)

def article_title(html_text: str) -> str:
    match = re.search(r"<h1\b[^>]*>([\s\S]*?)</h1>", html_text, re.I)
    if match:
        return clean_text(match.group(1))
    match = re.search(r"<title\b[^>]*>([\s\S]*?)</title>", html_text, re.I)
    return clean_text(match.group(1)) if match else "Helio Heritage Foods story"

def page_pair(rel: str) -> tuple[str, str] | None:
    if rel.startswith("blog/") and rel.endswith("-mr.html"):
        en = rel[:-8] + ".html"
        return (en, rel)
    if rel.startswith("blog/") and rel.endswith(".html"):
        mr = rel[:-5] + "-mr.html"
        return (rel, mr)
    return None

def build_story_card_metadata(index: str, story_meta: dict[str, dict]) -> str:
    card_re = re.compile(r"<article\b([^>]*)>([\s\S]*?)</article>", re.I)
    updated = []
    for match in card_re.finditer(index):
        attrs, body = match.group(1), match.group(2)
        href_match = re.search(r'<h3\b[^>]*>\s*<a\b[^>]*href=["\']([^"\']+)', body, re.I)
        if not href_match:
            updated.append(match.group(0)); continue
        href = href_match.group(1)
        rel = href.lstrip("/")
        info = story_meta.get(rel, {})
        slug = Path(rel).stem
        cats = topic_keys(slug)
        primary = cats[0]
        en, mr = TOPICS[primary]
        attrs = re.sub(r'\bdata-category=["\'][^"\']*["\']', f'data-category="{primary}"', attrs, flags=re.I)
        if re.search(r'\bdata-categories=', attrs):
            attrs = re.sub(r'\bdata-categories=["\'][^"\']*["\']', f'data-categories="{" ".join(cats)}"', attrs, flags=re.I)
        else:
            attrs += f' data-categories="{" ".join(cats)}"'
        published = info.get("published") or ""
        attrs += f' data-published="{published}"'
        tag_re = re.compile(r'(<span\b[^>]*class=["\'][^"\']*\btag\b[^"\']*["\'][^>]*>)([\s\S]*?)(</span>)', re.I)
        def replace_tag_label(m: re.Match) -> str:
            opening = re.sub(r'\sdata-(?:en|mr)=["\'][^"\']*["\']', '', m.group(1), flags=re.I)
            opening = opening[:-1] + f' data-en="{html.escape(en, quote=True)}" data-mr="{html.escape(mr, quote=True)}">'
            return opening + html.escape(en) + m.group(3)
        body = tag_re.sub(replace_tag_label, body, count=1)
        title_match = re.search(r'<h3\b[^>]*>\s*<a\b([^>]*)>([\s\S]*?)</a>', body, re.I)
        title_en = clean_text(title_match.group(2)) if title_match else article_title("")
        title_mr = re.search(r'\bdata-mr=["\']([^"\']+)["\']', title_match.group(1), re.I).group(1) if title_match and re.search(r'\bdata-mr=["\']([^"\']+)["\']', title_match.group(1), re.I) else title_en
        read_re = re.compile(r'(<a\b[^>]*class=["\'][^"\']*\bread\b[^"\']*["\'][^>]*>)([\s\S]*?)(</a>)', re.I)
        body = read_re.sub(lambda m: m.group(1) + f'<span data-en="Read: {html.escape(title_en, quote=True)}" data-mr="संपूर्ण लेख: {html.escape(title_mr, quote=True)}">Read: {html.escape(title_en)}</span> →' + m.group(3), body, count=1)
        reviewed = REVIEWED_ON
        date_en = datetime.fromisoformat(published).strftime("%d %b %Y") if published else "Date not recorded"
        date_mr = format_marathi_date(published) if published else "तारीख नोंदलेली नाही"
        reviewed_mr = format_marathi_date(reviewed)
        meta = (f'<p class="card-meta"><span data-en="Published {date_en}" data-mr="प्रकाशित {date_mr}">Published {date_en}</span> · '
                f'<span data-en="Reviewed {reviewed}" data-mr="पुनरावलोकन {reviewed_mr}">Reviewed {reviewed}</span> · '
                f'<span data-en="By {AUTHOR}" data-mr="लेखन: हेलिओ हेरिटेज फूड्स संपादकीय विभाग">By {AUTHOR}</span></p>')
        if 'class="card-meta"' not in body:
            body = re.sub(r'(<a\b[^>]*class=["\'][^"\']*\bread\b)', meta + r'\1', body, count=1, flags=re.I)
        updated.append(f"<article{attrs}>{body}</article>")
    iterator = iter(updated)
    return card_re.sub(lambda _: next(iterator), index)

def enhance_homepage(index: str, story_meta: dict[str, dict]) -> str:
    index = build_story_card_metadata(index, story_meta)
    filters = "".join(
        f'<button class="topic-filter" data-filter="{key}" aria-pressed="false" data-en="{html.escape(en, quote=True)}" data-mr="{html.escape(mr, quote=True)}">{html.escape(en)}</button>'
        for key, (en, mr) in TOPICS.items()
    )
    filters = '<button class="topic-filter" data-filter="all" aria-pressed="true" data-en="All stories" data-mr="सर्व लेख">All stories</button>' + filters
    index = re.sub(r'(<div class="topic-filters" id="storyFilters"[^>]*>)[\s\S]*?(</div>)', r'\1' + filters + r'\2', index, count=1, flags=re.I)
    count = len(re.findall(r'<article\b[^>]*\bdata-category=', index, re.I))
    index = re.sub(r'(<p class="section-note" id="storyCount">)[\s\S]*?(</p>)', rf'\g<1>{count} STORIES\2', index, count=1, flags=re.I)
    index = re.sub(r"const cat=active==='all'\|\|card\.dataset\.category===active;", lambda _: "const cat=active==='all'||(card.dataset.categories||card.dataset.category||'').split(/\\s+/).includes(active);", index)
    index = re.sub(r"count\.textContent=lang==='mr'\?visible\+' लेख':visible\+' '\+\(visible===1\?'STORY':'STORIES'\);", "count.textContent=lang==='mr'?cards.length+' लेख':cards.length+' STORIES';", index)
    index = re.sub(r"function sortCards\(\)\{const sorted=\[\.\.\.cards\];if\(sort\.value==='az'\)\{", "function sortCards(){const sorted=[...cards];if(sort.value==='latest'){sorted.sort((a,b)=>(b.dataset.published||'').localeCompare(a.dataset.published||''))}else if(sort.value==='az'){", index)
    return index

def check_internal_links(page: Path, text: str, issues: list[str]) -> set[str]:
    external = set()
    for href in re.findall(r"\b(?:href|src)=[\"']([^\"']+)[\"']", text, re.I):
        href = html.unescape(href.strip())
        if not href or href.startswith(("#", "mailto:", "tel:", "javascript:", "data:")):
            continue
        p = urllib.parse.urlsplit(href)
        if p.scheme in ("http", "https"):
            if p.netloc.lower() not in ("helioheritagefoods.in", "www.helioheritagefoods.in"):
                if p.netloc.lower() not in ("fonts.googleapis.com", "fonts.gstatic.com") or p.path not in ("", "/"):
                    external.add(urllib.parse.urlunsplit((p.scheme, p.netloc, p.path, p.query, "")))
                continue
            href = p.path
        elif p.scheme:
            continue
        else:
            href = p.path
        if not href:
            continue
        decoded = urllib.parse.unquote(href)
        if decoded.startswith("/"):
            target = OUT / decoded.lstrip("/")
        else:
            target = (page.parent / decoded).resolve()
        if decoded.endswith("/") or target.is_dir():
            target = target / "index.html"
        if not target.is_file():
            issues.append(f"{page.relative_to(OUT)}: broken internal link {href}")
    return external

def check_external(url: str) -> tuple[str, str]:
    host = urllib.parse.urlsplit(url).netloc.lower()
    if "wikimedia.org" in host or "creativecommons.org" in host:
        rate_limit_host(host, 0.5)
    headers = {"User-Agent": "HelioHeritageFoodsEditorial/1.0 (+https://helioheritagefoods.in/; mailto:info@helioheritagefoods.com)"}
    try:
        req = urllib.request.Request(url, method="HEAD", headers=headers)
        with urllib.request.urlopen(req, timeout=6) as response:
            return url, str(response.status)
    except urllib.error.HTTPError as head_error:
        if head_error.code in (401, 403, 429):
            return url, f"unverified (HTTP {head_error.code}; access restricted or rate-limited)"
        if head_error.code not in (404, 405, 501):
            return url, str(head_error.code)
    except Exception as head_error:
        return url, f"unverified ({type(head_error).__name__}: {head_error})"
    try:
        req = urllib.request.Request(url, headers={**headers, "Range": "bytes=0-0"})
        with urllib.request.urlopen(req, timeout=6) as response:
            return url, str(response.status)
    except urllib.error.HTTPError as get_error:
        if get_error.code in (401, 403, 429):
            return url, f"unverified (HTTP {get_error.code}; access restricted or rate-limited)"
        return url, str(get_error.code)
    except Exception as get_error:
        return url, f"unverified ({type(get_error).__name__}: {get_error})"

def enhance_site() -> None:
    pages = sorted(p for p in OUT.rglob("*.html") if p.is_file())
    article_pages = [p for p in pages if p.relative_to(OUT).as_posix().startswith("blog/") and p.name not in ("index.html",)]
    issue_list: list[str] = []
    correction_list: list[str] = []
    intentional_reuse_items: list[str] = []
    story_meta: dict[str, dict] = {}
    caption_by_source: dict[str, str] = {}

    # Capture article captions before rewriting source URLs, for use on homepage cards.
    for page in article_pages:
        source_html = page.read_text(encoding="utf-8")
        for figure in re.findall(r"<figure\b[\s\S]*?</figure>", source_html, re.I):
            img = re.search(r'<img\b[^>]*\bsrc=["\']([^"\']+)', figure, re.I)
            cap = re.search(r"<figcaption\b[^>]*>([\s\S]*?)</figcaption>", figure, re.I)
            if img and cap:
                caption_by_source[canonical_source(html.unescape(img.group(1)))] = cap.group(1)

    for page in article_pages:
        rel = page.relative_to(OUT).as_posix()
        if re.search(r'<meta[^>]+name=["\']robots["\'][^>]+noindex', page.read_text(encoding="utf-8"), re.I):
            continue
        published, modified = metadata_for(page)
        story_meta[rel] = {"published": published, "modified": modified}
        text = page.read_text(encoding="utf-8")
        if not published:
            issue_list.append(f"{rel}: publication date unavailable from Git history")
        if not re.search(r'class=["\'][^"\']*\beditorial-meta\b', text, re.I):
            title = article_title(text)
            pub_iso = published or ""
            is_marathi = page.name.endswith("-mr.html")
            if is_marathi:
                pub_label = format_marathi_date(published) if published else "प्रकाशन दिनांक नोंदलेला नाही"
                reviewed_label = format_marathi_date(REVIEWED_ON)
                date_markup = f'<time datetime="{pub_iso}">{pub_label}</time>' if pub_iso else pub_label
                meta = (f'<div class="editorial-meta"><span>प्रकाशित: {date_markup}</span> · '
                        f'<span>शेवटचे पुनरावलोकन: <time datetime="{REVIEWED_ON}">{reviewed_label}</time></span> · '
                        f'<span>लेखन: हेलिओ हेरिटेज फूड्स संपादकीय विभाग</span></div>')
            else:
                pub_label = published or "Publication date not recorded"
                date_markup = f'<time datetime="{pub_iso}">{pub_label}</time>' if pub_iso else pub_label
                meta = (f'<div class="editorial-meta"><span>Published: {date_markup}</span> · '
                        f'<span>Last reviewed: <time datetime="{REVIEWED_ON}">{REVIEWED_ON}</time></span> · '
                        f'<span>By {AUTHOR}</span></div>')
            if re.search(r"</h1>", text, re.I):
                text = re.sub(r"</h1>", "</h1>\n" + meta, text, count=1, flags=re.I)
            else:
                text = inject_head(text, "")
        title = article_title(text)
        imgs = re.findall(r"<img\b[^>]*>", text, re.I)
        first_image = None
        for tag in imgs:
            src_match = re.search(r'\bsrc=["\']([^"\']+)', tag, re.I)
            if src_match:
                first_image = html.unescape(src_match.group(1))
                break
        image_url = urllib.parse.urljoin(BASE + "/", first_image or "/assets/logo.png")
        author_meta = re.search(r'<meta[^>]+name=["\']author["\'][^>]+content=["\']([^"\']+)', text, re.I)
        author_name = html.unescape(author_meta.group(1)).strip() if author_meta else AUTHOR
        author_schema = ({"@type": "Person", "name": author_name} if author_meta else {"@type": "Organization", "name": AUTHOR, "url": BASE + "/"})
        publisher_schema = {"@type": "Organization", "name": "Helio Heritage Foods", "url": BASE + "/"}
        article_schema = {
            "@context": "https://schema.org", "@type": "Article", "headline": title,
            "mainEntityOfPage": BASE + "/" + rel, "author": author_schema,
            "publisher": publisher_schema, "image": [image_url],
            "dateReviewed": REVIEWED_ON
        }
        if published: article_schema["datePublished"] = published
        if modified: article_schema["dateModified"] = modified
        jsonld = '<script type="application/ld+json">' + json.dumps(article_schema, ensure_ascii=False) + "</script>"
        if not re.search(r'"@type"\s*:\s*"Article"', text):
            text = inject_head(text, '<style>.editorial-meta{max-width:900px;margin:18px 0 0;color:#625f56;font:12px/1.7 "Noto Sans",Arial,sans-serif}.editorial-meta time{font-variant-numeric:tabular-nums}</style>' + jsonld)
        # Ensure each alternate is present independently on both language editions.
        pair = page_pair(rel)
        if pair:
            en_path, mr_path = pair
            if (OUT / en_path).is_file() and (OUT / mr_path).is_file():
                alternates = {
                    "en-IN": f"{BASE}/{en_path}",
                    "mr-IN": f"{BASE}/{mr_path}",
                    "x-default": f"{BASE}/{en_path}",
                }
                missing_alternates = []
                for code, href in alternates.items():
                    pattern = rf'<link\b(?=[^>]*rel=["\']alternate["\'])(?=[^>]*hreflang=["\']{re.escape(code)}["\'])[^>]*>'
                    if not re.search(pattern, text, re.I):
                        missing_alternates.append(f'<link rel="alternate" hreflang="{code}" href="{href}">')
                if missing_alternates:
                    text = inject_head(text, "".join(missing_alternates))
        # Add an OG image to every article page.
        if not re.search(r'<meta[^>]+property=["\']og:image["\']', text, re.I):
            text = inject_head(text, f'<meta property="og:image" content="{image_url}">')
        text = normalize_caption_licences(text, page, correction_list)
        caption_issues(page, text, issue_list)
        figure_image_count = sum(len(re.findall(r"<img\b", fig, re.I)) for fig in re.findall(r"<figure\b[\s\S]*?</figure>", text, re.I))
        total_image_count = len(re.findall(r"<img\b", text, re.I))
        if total_image_count > figure_image_count:
            issue_list.append(f"{page.relative_to(OUT)}: {total_image_count - figure_image_count} image(s) are outside captioned figure blocks and need credit review.")
        page.write_text(text, encoding="utf-8")

    # Refresh the source-caption map after any licence wording corrections above.
    caption_by_source = {}
    for page in article_pages:
        source_html = page.read_text(encoding="utf-8")
        for figure in re.findall(r"<figure\b[\s\S]*?</figure>", source_html, re.I):
            img = re.search(r'<img\b[^>]*\bsrc=["\']([^"\']+)', figure, re.I)
            cap = re.search(r"<figcaption\b[^>]*>([\s\S]*?)</figcaption>", figure, re.I)
            if img and cap:
                caption_by_source[canonical_source(html.unescape(img.group(1)))] = cap.group(1)

    # Enhance homepage cards, category taxonomy, story count and descriptive links.
    homepage = OUT / "index.html"
    if homepage.exists():
        text = homepage.read_text(encoding="utf-8")
        text = enhance_homepage(text, story_meta)
        # Add matching photographer/licence credits outside the linked card-image wrapper.
        def add_card_credit(match: re.Match) -> str:
            card = match.group(0)
            img = re.search(r'<img\b[^>]*\bsrc=["\']([^"\']+)', card, re.I)
            if not img or "image-credit" in card:
                return card
            caption = caption_by_source.get(canonical_source(html.unescape(img.group(1))))
            if not caption:
                issue_list.append("Homepage card image has no matching article caption/credit: " + html.unescape(img.group(1)))
                return card
            credit = '<span class="image-credit">' + caption + '</span>'
            linked = re.search(r'(<a\b[^>]*class=["\'][^"\']*card-image-link[^"\']*["\'][\s\S]*?</a>)', card, re.I)
            if linked:
                return card[:linked.end()] + credit + card[linked.end():]
            return re.sub(r'(<img\b[^>]*>)', r'\1' + credit, card, count=1, flags=re.I)
        text = re.sub(r'<article\b[^>]*>[\s\S]*?</article>', add_card_credit, text, flags=re.I)
        if not re.search(r'<meta[^>]+property=["\']og:image["\']', text, re.I):
            first = re.search(r'<img\b[^>]*\bsrc=["\']([^"\']+)', text, re.I)
            src = first.group(1) if first else "/assets/logo.png"
            text = inject_head(text, f'<meta property="og:image" content="{urllib.parse.urljoin(BASE + "/", src)}">')
        # Homepage card metadata and image credits need readable styling.
        if "</head>" in text:
            text = text.replace("</head>", '<style>.editorial-meta,.card-meta{font:12px/1.6 "DM Sans","Noto Sans Devanagari",sans-serif;color:#5e5a50;margin:10px 0 14px}.editorial-meta{max-width:900px}.card-meta{font-size:10px;margin:0 0 12px}.image-credit{display:block;padding:6px 9px;background:#f3efe5;color:#625f56;font:10px/1.45 "DM Sans","Noto Sans Devanagari",sans-serif}.image-credit a{color:inherit}</style></head>')
        homepage.write_text(text, encoding="utf-8")

    # Optimize and localize every Wikimedia/Pexels image; add intrinsic dimensions and useful alt text.
    optimized = 0
    for page in pages:
        text = page.read_text(encoding="utf-8")
        def replace_img(match: re.Match) -> str:
            nonlocal optimized
            tag = match.group(0)
            src_match = re.search(r'\bsrc=["\']([^"\']+)', tag, re.I)
            if not src_match: return tag
            src = html.unescape(src_match.group(1))
            alt_match = re.search(r'\balt=["\']([^"\']*)["\']', tag, re.I)
            alt = html.unescape(alt_match.group(1)) if alt_match else ""
            if not alt.strip():
                fig_start = text.rfind("<figure", 0, match.start())
                fig_end = text.find("</figure>", match.end())
                if fig_start >= 0 and fig_end >= 0:
                    figure = text[fig_start:fig_end + 9]
                    caption = re.search(r"<figcaption\b[^>]*>([\s\S]*?)</figcaption>", figure, re.I)
                    if caption:
                        alt = re.split(r"\b(?:Photo|Photograph|Artwork|Image)\s*(?::|by\b)", clean_text(caption.group(1)), maxsplit=1, flags=re.I)[0].strip(" .;,:")
            new_src, width, height = optimize_image(src, page, issue_list)
            if new_src != src: optimized += 1
            if not width or not height:
                issue_list.append(f"{page.relative_to(OUT)}: image dimensions could not be verified for {src}")
            if not alt.strip():
                alt = "Editorial photograph for " + article_title(text)
            return add_image_attributes(tag, new_src, width, height, alt)
        text = re.sub(r"<img\b[^>]*>", replace_img, text, flags=re.I)
        # Update social and Article schema images to the optimized local WebP.
        first = re.search(r'<img\b[^>]*\bsrc=["\']([^"\']+)', text, re.I)
        if first:
            og = urllib.parse.urljoin(BASE + "/", first.group(1))
            text = re.sub(r'(<meta[^>]+property=["\']og:image["\'][^>]+content=["\'])[^"\']*(["\'])', r'\g<1>' + og + r'\2', text, count=1, flags=re.I)
            def update_article_image(match: re.Match) -> str:
                try:
                    data = json.loads(match.group(1))
                    if data.get("@type") == "Article":
                        data["image"] = [og]
                    return '<script type="application/ld+json">' + json.dumps(data, ensure_ascii=False) + '</script>'
                except Exception:
                    return match.group(0)
            text = re.sub(r'<script[^>]+type=["\']application/ld\+json["\'][^>]*>([\s\S]*?)</script>', update_article_image, text, flags=re.I)

    # Check local links on every HTML page and collect external links for a bounded HEAD/GET pass.
    external_urls: set[str] = set()
    for page in pages:
        if page.name == "index.html" and page.parent == OUT / "blog":
            continue
        external_urls.update(check_internal_links(page, page.read_text(encoding="utf-8"), issue_list))
    statuses = {}
    with ThreadPoolExecutor(max_workers=32) as pool:
        futures = [pool.submit(check_external, url) for url in sorted(external_urls)]
        for future in as_completed(futures):
            url, status = future.result()
            statuses[url] = status
    for url, status in statuses.items():
        if status != "200" and not status.startswith("2") and not status.startswith("3"):
            issue_list.append(f"External link requires review: {url} — {status}")

    # Every public HTML page receives a social image, using the publication mark as fallback.
    for page in pages:
        text = page.read_text(encoding="utf-8")
        if not re.search(r'<meta[^>]+property=["\']og:image["\']', text, re.I):
            first = re.search(r'<img\b[^>]*\bsrc=["\']([^"\']+)', text, re.I)
            src = first.group(1) if first else "/assets/logo.png"
            image_url = urllib.parse.urljoin(BASE + "/", src)
            text = inject_head(text, f'<meta property="og:image" content="{image_url}">')
            page.write_text(text, encoding="utf-8")

    issue_list.append("Licence text has been aligned with explicit caption licence URLs where unambiguous, but each URL still requires confirmation against its Wikimedia/Pexels source record.")
    issue_list.append("Historical claims have not been independently fact-checked by this technical build; retain source-level editorial review.")
    issue_list.append("The Kolhapur Agricultural Produce Market image caption/source could not be matched to the current image-credit register; verify the actual photograph and caption before publication.")

    # Record image reuse only when it is not one of the explicitly intentional editorial contexts.
    intentional_reuse = {
        "commons.wikimedia.org/wiki/Special:FilePath/Indian_Pulses.jpg": "pulses are the shared subject in the seed-systems and pulses-food stories",
        "upload.wikimedia.org/wikipedia/commons/1/10/Dried_Red_Chillies_Used_in_Indian_Cooking.jpg": "dried chillies are a shared ingredient context in regional food history and masala history",
        "/assets/turmeric.jpg": "the same turmeric reference image is intentionally reused in the two practical turmeric guides",
        "commons.wikimedia.org/wiki/Special:FilePath/Milk_Collection_Center_in_Kolhapur_District.jpg": "representative dairy-sector context shared by the kharvas and dairy-cooperative stories",
        "commons.wikimedia.org/wiki/Special:FilePath/Radhanagari_dam_maharashtra.jpg": "representative water-infrastructure context shared by the springs and dam stories",
        "commons.wikimedia.org/wiki/Special:FilePath/PanchgangaRiverAtKolhapur.jpg": "the same river view is intentionally used for river geography and historic movement context",
        "commons.wikimedia.org/wiki/Special:FilePath/%E0%A4%95%E0%A5%8B%E0%A4%95%E0%A4%A3%E0%A4%BE%E0%A4%A4%E0%A5%80%E0%A4%B2_%E0%A4%97%E0%A4%BE%E0%A4%B5%E0%A4%BE%E0%A4%A4%E0%A5%80%E0%A4%B2_%E0%A4%86%E0%A4%A0%E0%A4%B5%E0%A4%A1%E0%A5%80_%E0%A4%AC%E0%A4%BE%E0%A4%9C%E0%A4%BE%E0%A4%B0.jpg": "representative weekly-market and rural-economy context; both captions identify the image as representative",
        "commons.wikimedia.org/wiki/Special:FilePath/Thick_vegetation_of_Western_Ghats_captured_in_Coorg_2.jpg": "representative Western Ghats habitat context shared by biodiversity and wild-edible-plant stories",
    }
    source_uses: dict[str, set[str]] = {}
    for page in article_pages:
        rel = page.relative_to(OUT).as_posix()
        base_story = re.sub(r"-mr(?=\.html$)", "", rel)
        source_html = page.read_text(encoding="utf-8")
        for src in re.findall(r'<img\b[^>]*\bsrc=["\']([^"\']+)', source_html, re.I):
            source_uses.setdefault(canonical_source(html.unescape(src)), set()).add(base_story)
    for source, stories in source_uses.items():
        if len(stories) > 1:
            reason = intentional_reuse.get(source)
            detail = source + " (" + ", ".join(sorted(stories)) + ")"
            if reason:
                intentional_reuse_items.append(detail + " — " + reason)
            else:
                issue_list.append("Unclassified image reuse; confirm intentional or replace: " + detail)

    # Person schema is only emitted when a real individual author is present in source metadata.
    if not any(re.search(r'<meta[^>]+name=["\']author["\']', p.read_text(encoding="utf-8"), re.I) for p in article_pages):
        issue_list.append("Person author schema not emitted: no individual author names are recorded; editorial-desk byline is represented honestly as an Organization.")

    homepage_text = (OUT / "index.html").read_text(encoding="utf-8") if (OUT / "index.html").exists() else ""
    homepage_story_count = len(re.findall(r"<article\b[^>]*\bdata-category=", homepage_text, re.I))
    report = [
        "# Editorial site audit — 30 December 2026", "",
        f"- Article pages processed: {len(article_pages)}",
        f"- Homepage stories counted from cards: {homepage_story_count}",
        f"- Image instances rewritten/optimized: {optimized}",
        f"- External URLs checked: {len(statuses)}",
        f"- Unresolved issues: {len(issue_list)}", "",
        "## Corrections applied", ""
    ]
    report.extend(f"- {item}" for item in correction_list)
    report.extend(["", "## Intentional image reuse documented", ""])
    report.extend(f"- {item}" for item in intentional_reuse_items)
    report.extend(["", "## Items requiring human verification", ""])
    report.extend(f"- {item}" for item in issue_list)
    (OUT / "EDITORIAL_AUDIT.md").write_text("\n".join(report) + "\n", encoding="utf-8")
    print(f"Editorial enhancements: {len(article_pages)} article pages, {optimized} image instances optimized, {len(statuses)} external URLs checked, {len(issue_list)} items need review.")
