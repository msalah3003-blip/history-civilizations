#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
يضيف Article JSON-LD لكل مقال في القسم.

قاعدة إلزامية: البلوك ASCII بالكامل (ensure_ascii=True). جوجل بيقرا البلوك
الخام، وأي حرف عربي غير مُهرَّب أو أي & جواه بيكسره.

الاستخدام:  python3 .github/add_article_schema.py
"""
import glob
import json
import os
import re
import subprocess

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = "https://msalah3003-blip.github.io/history-civilizations"
AUTHOR = "محمد صلاح"
PUBLISHER = "عالم واحد"
SKIP = {"archive.html", "index.html", "404.html", "all-pages.html"}

MARK_START = "<!-- article-schema -->"
MARK_END = "<!-- /article-schema -->"


def git_date(path, first=False):
    args = ["git", "log", "--format=%ad", "--date=short"]
    if first:
        args.insert(2, "--diff-filter=A")
    args += ["--", path]
    try:
        out = subprocess.run(args, cwd=ROOT, capture_output=True, text=True, timeout=20).stdout.strip().splitlines()
    except Exception:
        return None
    if not out:
        return None
    return out[-1] if first else out[0]


def build(path):
    s = open(path, encoding="utf-8", errors="replace").read()
    h1 = re.search(r"<h1[^>]*>(.*?)</h1>", s, re.S)
    if h1:
        headline = re.sub(r"<[^>]+>", "", h1.group(1)).strip()
    else:
        # صفحات من غير h1 — بناخد العنوان من <title> ونقول إن ده حصل
        t = re.search(r"<title>(.*?)</title>", s, re.S)
        headline = re.sub(r"\s*·\s*عالم واحد\s*$", "", (t.group(1) if t else "")).strip()
        if not headline:
            return None
        print("  no h1, used <title>:", os.path.basename(path))
    headline = re.sub(r"\s+", " ", headline)
    desc = re.search(r'<meta name="description" content="(.*?)"', s, re.S)
    canon = re.search(r'<link rel="canonical" href="(.*?)"', s, re.S)
    img = re.search(r'<img[^>]+src="([^"]+)"', s)
    rel = os.path.relpath(path, ROOT)
    url = canon.group(1) if canon else "%s/%s" % (SITE, os.path.basename(path))
    data = {
        "@context": "https://schema.org",
        "@type": "Article",
        "headline": headline,
        "description": (desc.group(1).strip() if desc else headline),
        "inLanguage": "ar",
        "mainEntityOfPage": {"@type": "WebPage", "@id": url},
        "url": url,
        "author": {"@type": "Person", "name": AUTHOR, "url": "https://msalah3003-blip.github.io/portfolio/"},
        "publisher": {"@type": "Organization", "name": PUBLISHER, "url": "https://msalah3003-blip.github.io/"},
    }
    pub = git_date(rel, first=True)
    mod = git_date(rel)
    if pub:
        data["datePublished"] = pub
    if mod:
        data["dateModified"] = mod
    if img and img.group(1).startswith("http"):
        data["image"] = img.group(1)
    block = json.dumps(data, ensure_ascii=True, separators=(",", ":"))
    return '<script type="application/ld+json">%s</script>' % block


def main():
    changed = []
    for p in sorted(glob.glob(os.path.join(ROOT, "*.html"))):
        name = os.path.basename(p)
        if name in SKIP:
            continue
        s = open(p, encoding="utf-8", errors="replace").read()
        block = build(p)
        if not block:
            print("skip (no h1):", name)
            continue
        # remove an earlier block we wrote
        s = re.sub(re.escape(MARK_START) + r".*?" + re.escape(MARK_END), "", s, flags=re.S)
        if "</head>" not in s:
            print("skip (no </head>):", name)
            continue
        s = s.replace("</head>", MARK_START + block + MARK_END + "\n</head>", 1)
        open(p, "w", encoding="utf-8").write(s)
        changed.append(name)
    print("schema added to %d pages" % len(changed))


if __name__ == "__main__":
    main()
