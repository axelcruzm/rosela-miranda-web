#!/usr/bin/env python3
"""Build Rosela's image-first blog from the sole Pages CMS JSON editorial source.
Posts and sorting are editable through Pages CMS; no runtime database is needed.
"""
from pathlib import Path
from datetime import date
from urllib.parse import urlsplit
from html import escape
import json
import re
import markdown
import bleach

ROOT = Path(__file__).resolve().parent.parent
BLOG = ROOT / "blog"
POSTS = BLOG / "posts.json"
TEMPLATE = BLOG / "index.html"
MARKER = "<!-- BLOG_CARDS -->"
URL_BASE = "/assets/images/blog/"
SITE = "https://roselamiranda.com/"
END_MARKER = "<!-- /BLOG_CARDS -->"

def esc(value):
    return escape(str(value if value is not None else ""), quote=True)

def safe_image(value):
    """Allow URL-based editorial photos or uploaded files in the blog media folder."""
    value = str(value or "").strip()
    if not value or any(ch in value for ch in '"\'\\\n\r\t()<>'):
        return ""
    if value.startswith("/rosela-miranda-web" + URL_BASE):
        value = value.removeprefix("/rosela-miranda-web")
    if value.startswith(URL_BASE):
        return SITE.rstrip("/") + value
    parsed = urlsplit(value)
    if parsed.scheme == "https" and parsed.netloc and not parsed.username:
        return value
    return ""

def article_seo(p, day, cover):
    url = SITE + "blog/" + p["slug"] + "/"
    person = SITE + "#rosela"
    website = SITE + "#website"
    page = url + "#webpage"
    title = p["title"] + " | Rosela Miranda"
    desc = p["description"]
    author = {"@type": "Person", "@id": person, "name": "Rosela Miranda", "jobTitle": "Nutrióloga clínica", "url": SITE, "image": SITE + "assets/images/rosela-retrato-profesional-v1.webp", "mainEntityOfPage": {"@id": SITE + "cv/#webpage"}}
    post = {"@type": "BlogPosting", "@id": url + "#article", "headline": p["title"], "description": desc, "datePublished": day.isoformat(), "author": {"@id": person}, "publisher": {"@id": person}, "mainEntityOfPage": {"@id": page}, "inLanguage": "es-MX"}
    if cover:
        post["image"] = cover
    graph = {"@context": "https://schema.org", "@graph": [author, {"@type": "WebSite", "@id": website, "url": SITE, "name": "Rosela Miranda | Nutrición", "inLanguage": "es-MX", "publisher": {"@id": person}}, {"@type": "WebPage", "@id": page, "url": url, "name": title, "description": desc, "inLanguage": "es-MX", "isPartOf": {"@id": website}, "mainEntity": {"@id": post["@id"]}}, post]}
    tags = [('og:type', 'article'), ('og:locale', 'es_MX'), ('og:site_name', 'Rosela Miranda | Nutrición'), ('og:url', url), ('og:title', title), ('og:description', desc)]
    if cover:
        tags.append(('og:image', cover))
    html = '\n'.join(f'<meta property="{esc(k)}" content="{esc(v)}">' for k,v in tags)
    html += '\n<meta name="twitter:card" content="summary_large_image">'
    html += '\n' + '\n'.join(f'<meta name="{esc(k)}" content="{esc(v)}">' for k,v in [('twitter:title',title),('twitter:description',desc)] + ([('twitter:image',cover)] if cover else []))
    payload = json.dumps(graph, ensure_ascii=False).replace("<", "\\u003c")
    return html + '\n<script type="application/ld+json">' + payload + '</script>'

def to_article(p, day):
    title, subtitle, slug = esc(p["title"]), esc(p["description"]), esc(p["slug"])
    # Date is sufficient in the article header; categories remain editable as card metadata.
    content = markdown.markdown(str(p.get("body") or ""), extensions=["extra", "sane_lists"])
    content = bleach.clean(
        content,
        tags=["p","br","h2","h3","h4","ul","ol","li","blockquote","strong","em","a","img","hr","code","pre"],
        attributes={"a":["href","title"],"img":["src","alt","title"]},
        protocols=["https","http","mailto"],
        strip=True,
    )
    # Keep images working on the custom domain and legacy GitHub Pages.
    content = content.replace("/rosela-miranda-web/assets/images/blog/", SITE + "assets/images/blog/")
    cover = safe_image(p.get("cover"))
    detail = safe_image(p.get("image2"))
    cover_html = f'<img class="v3-article-second" src="{esc(cover)}" alt="" decoding="async">' if cover else ""
    detail_html = f'<img class="v3-article-second" src="{esc(detail)}" alt="" loading="lazy" decoding="async">' if detail else ""
    return f'''<!doctype html><html lang="es-MX"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><meta name="theme-color" content="#e5e6e2">
<meta name="description" content="{subtitle}">
<link rel="canonical" href="https://roselamiranda.com/blog/{slug}/">
{article_seo(p, day, cover)}
<link rel="icon" href="../../assets/images/favicon.png">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Geist:wght@400;500;600;700&family=Instrument+Serif:ital@0;1&display=swap" rel="stylesheet">
<link rel="stylesheet" href="../../assets/styles.css"><link rel="stylesheet" href="../../assets/v3.css"><link rel="stylesheet" href="../../assets/v4.css?v=mobile6">
<script type="module" src="../../assets/js/site.js?v=gifts13"></script><script type="module" src="../../assets/js/v3.js?v=copyless-20261027"></script>
<link rel="stylesheet" href="../../assets/v17.css?v=17"><script type="module" src="../../assets/js/v17.js?v=17"></script><link rel="stylesheet" href="../../assets/v18.css?v=20261027v13"><script type="module" src="../../assets/js/v18.js?v=20261027v12"></script><title>{title} | Rosela Miranda</title></head><body class="v3-site">
<a class="skip-link" href="#contenido">Saltar al contenido</a>
<header class="v3-header" data-header>
<a class="v3-brand" href="../../" aria-label="Rosela Miranda, inicio"><img class="rm-original-logo" src="../../assets/images/rosela-monogram.png" width="48" height="62" decoding="async" alt=""><span class="v3-wordmark"><span>Rosela</span> Miranda</span></a>
<button type="button" class="menu-toggle v3-mobile-menu" aria-label="Abrir menú" data-menu-button aria-controls="primary-nav" aria-expanded="false"><span></span><span></span></button>
<nav class="v3-nav" id="primary-nav" data-menu aria-label="Navegación principal"><a href="../../">Inicio</a><a href="../../cv/#acompanamiento">A quién acompaño</a><a href="../../cv/#enfoque">Mi enfoque</a><a href="../../cv/#perfil-profesional">Perfil Profesional</a><button type="button" data-open-quiz>Test de hábitos</button><a href="../../blog/">Blog</a></nav></header>
<main id="contenido" class="v3-blog-gallery"><article class="rm-blog-article" data-post="{slug}">
<p class="v3-label"><time datetime="{day.isoformat()}">{day.strftime("%d · %m · %Y")}</time></p>
<h1>{title}</h1><p class="rm-modal-desc">{subtitle}</p>
{cover_html}<div class="rm-blog-body">{content}</div>{detail_html}
<a class="rm-inline-link" href="../">← Volver al blog</a></article></main>
<footer class="v3-footer"><a href="../../" aria-label="Rosela Miranda inicio"><img class="rm-original-logo" src="../../assets/images/rosela-monogram.png" width="48" height="62" decoding="async" alt=""></a>
<span>© <span data-year>2026</span> Rosela Miranda</span><div><a href="../../cv/">Perfil</a><a href="../">Blog</a><a href="../../privacidad/">Privacidad</a><button type="button" data-open-contact>Contacto</button></div></footer>
</body></html>'''

raw = json.loads(POSTS.read_text(encoding="utf-8"))
if not isinstance(raw, list):
    raise ValueError("blog/posts.json must contain a list of articles")
today = date.today()
published = []
slugs = set()
for item in raw:
    if not isinstance(item, dict) or item.get("published") is not True:
        continue
    slug = str(item.get("slug") or "").strip()
    if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", slug):
        print(f"Skip invalid slug: {slug!r}")
        continue
    if slug in slugs:
        raise ValueError(f"Duplicated blog slug: {slug}")
    try:
        day = date.fromisoformat(str(item.get("date") or "")[:10])
    except ValueError:
        print(f"Skip article with invalid date: {slug}")
        continue
    if day > today or not item.get("title") or not item.get("description"):
        continue
    try:
        position = int(item.get("position", 100))
    except (ValueError, TypeError):
        position = 100
    slugs.add(slug)
    published.append((position, -day.toordinal(), slug, item, day))
published.sort(key=lambda row: (row[0], row[1], row[2]))

html = TEMPLATE.read_text(encoding="utf-8")
if MARKER not in html:
    raise ValueError("Missing blog build marker")
cards = []
for index, (_, _, slug, item, day) in enumerate(published, start=1):
    hero = safe_image(item.get("cover"))
    styles = f' style="--cover:url(&quot;{esc(hero)}&quot;)"' if hero else ""
    label = esc(item.get("label") or "ROSELA MIRANDA · JOURNAL")
    cards.append(
        f'<a class="v3-blog-card v3-blog-card-{index}" href="{esc(slug)}/" data-article="{esc(slug)}"{styles}>'
        f'<span class="v3-card-kicker">{label}</span>'
        '<div class="v3-card-copy">'
        f'<h2>{esc(item["title"])}</h2><p>{esc(item["description"])}</p>'
        '<span class="v3-card-arrow" aria-hidden="true">↗</span></div></a>'
    )
    directory = BLOG / slug
    directory.mkdir(parents=True, exist_ok=True)
    (directory / "index.html").write_text(to_article(item, day), encoding="utf-8")
card_html = "\n".join(cards) if cards else '<div class="v3-blog-no-posts" aria-live="polite"></div>'
block = MARKER + "\n" + card_html + "\n" + END_MARKER
if END_MARKER in html:
    html = re.sub(re.escape(MARKER) + r".*?" + re.escape(END_MARKER), lambda _: block, html, count=1, flags=re.S)
else:
    html = html.replace(MARKER, block, 1)
# Remove generated article pages that are no longer published; source remains in Git history.
for directory in BLOG.iterdir():
    article = directory / "index.html"
    if directory.is_dir() and directory.name not in slugs and article.is_file():
        old = article.read_text(encoding="utf-8")
        if 'data-post="' + directory.name + '"' in old:
            article.unlink()
TEMPLATE.write_text(html, encoding="utf-8")
print(f"Blog: {len(cards)} published articles built and sorted by position.")

# Keep the sitemap synchronized with the published editorial inventory.
from xml.etree.ElementTree import Element, SubElement, ElementTree, register_namespace
ns = "http://www.sitemaps.org/schemas/sitemap/0.9"
register_namespace("", ns)
root = Element(f"{{{ns}}}urlset")
for route in ["", "cv/", "blog/"] + [f"blog/{slug}/" for _, _, slug, _, _ in published]:
    url = SubElement(root, f"{{{ns}}}url")
    SubElement(url, f"{{{ns}}}loc").text = "https://roselamiranda.com/" + route
ElementTree(root).write(ROOT / "sitemap.xml", encoding="utf-8", xml_declaration=True)
