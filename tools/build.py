#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
build.py — مولّد صفحات history-civilizations من بيانات الفيديو.

المشكلة اللي الملف ده بيحلها
-----------------------------
الـ٧٥ صفحة اللي على الموقع اتكتبت **بإيد** (أغلبها «Add files via upload» من واجهة
جيت هاب، والباقي كوميتات وكلاء مقال ورا مقال). مفيش مولّد. ولما الوكيل اللي كان
بيكتب وقف في ٢٦/١٢، الصفحات وقفت: آخر ١٥ فيديو على القناة مفيش لواحد فيهم صفحة.
الكتابة بالإيد بتوقف لما الوكيل يوقف؛ المولّد بيوقف لما يتعطّل — والاتنين مش زي بعض.

الاستخدام
---------
    python3 tools/build.py --records records.json --template template.html --out .

كل سجل في `records.json`:

    {
      "slug": "d_Jd4xQ5hzU",              # اسم الملف على الموقع: <slug>.html
      "video_id": "d_Jd4xQ5hzU",          # اختياري: يتحط في سطر الفيديو
      "title": "…",
      "meta_description": "…",
      "date_published": "2026-12-31",
      "date_modified": "2026-12-31",
      "hero": {"img": "assets/photos/x.jpg", "alt": "…", "credit": "…"},
      "body_html": "<p>…</p><h3>…</h3><p>…</p>",
      "sources": [{"name": "Cleveland Museum of Art", "url": "https://…"}],
      "siblings": [{"slug": "al-biruni", "title": "البيروني: …"}]
    }

القواعد المتفق عليها (main ١٠:٢٠م ٣١/١٢)
---------------------------------------
1. المخرج بنفس شكل الصفحات القديمة بالظبط: canonical مطلق · hreflang · og · article-schema · بلوك siblings.
2. **idempotent:** لو الصفحة موجودة وفيها نفس الـcanonical، متتلمسش.
3. **صفر صفحة بصفر مصدر:** سجل من غير `sources` ميتولّدش، بيرجع في قائمة «محتاج مصدر».
4. يشتغل على أي قناة بتغيير `--site` و`--channel` في الإعداد.

**قاعدة الأبعاد (main ١١:٠٦م ٣١/١٢):** أي بعد مكتوب في الميتا بيتقري من الملف نفسه
(`PIL` على `--root/<مسار الصورة>`)، مش بيتكتب بالإيد. أول نسخة كتبت ١٢٠٠×٦٣٠ لصورة
١٦٠٠×٣٨٤، والنتيجة إن كارد واتساب وتويتر بيقصّوا غلط — والمكان ده هو اللي الجمهور
بيوصل منه. ولو الصورة مش موجودة، المولّد بيرفض الصفحة بدل ما يكتب أبعاد مخترعة.

الخروج
------
كود 0 لو نجح (حتى لو بعض السجلات اتخطت)، وكود 1 لو فيه سجل مالوش مصدر —
عشان الوركفلو يفشل بصوت عالي بدل ما يعدّي بصفحة ناقصة.
"""
import argparse
import html
import json
import os
import re
import sys

try:
    from PIL import Image
except ImportError:  # المولّد بيقف بدل ما يكتب أبعاد غلط
    Image = None

# ---------- أدوات صغيرة ----------

def esc(s: str) -> str:
    return html.escape(s or "", quote=True)


def jdump(obj) -> str:
    """JSON-LD بنفس أسلوب الصفحات القديمة: ensure_ascii=False، مفاتيح مضغوطة."""
    return json.dumps(obj, ensure_ascii=False, separators=(",", ":"))


def slug_ok(s: str) -> bool:
    return bool(re.fullmatch(r"[A-Za-z0-9_-]{1,80}", s or ""))


# ---------- القالب ----------

class Template:
    """قالب مبني على صفحة موجودة، وبيتبدّل فيه المناطق بالعلامات اللي فيها."""

    def __init__(self, text: str, site: str, channel: str, blog: str, yt: str, sub: str, root: str = "."):
        self.root = root
        self.text = text
        self.site = site.rstrip("/")
        self.channel = channel
        self.blog = blog
        self.yt = yt
        self.sub = sub

    def image_size(self, rel: str):
        """أبعاد الصورة من الملف نفسه — مش مكتوبة بالإيد (main ١١:٠٦م).

        الميتا اللي فيها أبعاد غلط بتقص الكارد على واتساب وتويتر. فبنقرا الملف.
        لو الصورة مش موجودة أو مش صورة، بنرفض الصفحة بدل ما نكتب أبعاد مخترعة.
        """
        if Image is None:
            raise SystemExit("PIL مش متاح — مش هقدر أقرا أبعاد الصورة، ومش هكتبها بالتخمين")
        path = os.path.join(self.root, rel)
        if not os.path.exists(path):
            raise LookupError(rel)
        with Image.open(path) as im:
            return im.size

    def _sub(self, pattern: str, repl: str, count: int = 0, flags=re.S) -> None:
        new, n = re.subn(pattern, lambda m: repl, self.text, count=count, flags=flags)
        if n == 0:
            raise SystemExit("القالب مش مطابق: العلامة مش موجودة → %s" % pattern[:70])
        self.text = new

    def render(self, rec: dict) -> str:
        t = self.text
        slug = rec["slug"]
        url = "%s/%s.html" % (self.site, slug)
        title = rec["title"]
        desc = rec.get("meta_description", "")
        pub = rec.get("date_published", "")
        mod = rec.get("date_modified", pub)

        # 0) تعليق تعليمات القالب بيتشال — مش جزء من الصفحة المنشورة.
        t = re.sub(r"^\s*<!--.*?-->\s*", "", t, count=1, flags=re.S)

        # 1) العنوان والوصف في الهيد
        t = re.sub(r"<title>.*?</title>", "<title>%s</title>" % esc(title), t, count=1, flags=re.S)
        t = re.sub(r'<meta name="description" content=".*?">',
                   '<meta name="description" content="%s">' % esc(desc), t, count=1, flags=re.S)

        # 1ب) robots: كل صفحة المولّد بيطلعها لازم تكون قابلة للفهرسة (main ١١:٤٢م).
        if 'name="robots"' not in t:
            t = re.sub(r'(<meta name="viewport"[^>]*>)',
                       lambda m: m.group(1) + '\n<meta name="robots" content="index,follow,max-image-preview:large">',
                       t, count=1)

        # 2) canonical + hreflang (تلات أسطر: ar · x-default · ar تاني لو موجود)
        t = re.sub(r'<link rel="canonical" href="[^"]*">',
                   '<link rel="canonical" href="%s">' % url, t, count=1)
        t = re.sub(r'(<link rel="alternate" hreflang="(?:ar|x-default)" href=")[^"]*(">)',
                   lambda m: m.group(1) + url + m.group(2), t)

        # 3) og / twitter
        t = re.sub(r'<meta property="og:title" content="[^"]*">',
                   '<meta property="og:title" content="%s">' % esc(title), t, count=1)
        t = re.sub(r'<meta property="og:description" content="[^"]*">',
                   '<meta property="og:description" content="%s">' % esc(desc), t, count=1)
        t = re.sub(r'<meta property="og:url" content="[^"]*">',
                   '<meta property="og:url" content="%s">' % url, t, count=1)
        # og:image = صورة الهيرو لو موجودة، وإلا صورة القناة.
        hero_abs = (rec.get("hero") or {}).get("img_abs")
        if hero_abs:
            t = re.sub(r'<meta property="og:image" content="[^"]*">',
                       '<meta property="og:image" content="%s">' % hero_abs, t, count=1)

        # 4) article-schema: يتعاد بناؤه بالكامل بنفس المفاتيح
        schema = {
            "@context": "https://schema.org",
            "@type": "Article",
            "headline": title,
            "description": desc,
            "inLanguage": "ar",
            "mainEntityOfPage": {"@type": "WebPage", "@id": url},
            "url": url,
            "author": {"@type": "Person", "name": "محمد صلاح",
                       "url": "https://msalah3003-blip.github.io/portfolio/"},
            "publisher": {"@type": "Organization", "name": "عالم واحد",
                          "url": "https://msalah3003-blip.github.io/"},
            "datePublished": pub,
            "dateModified": mod,
            # صورة المقال: صورة الهيرو لو موجودة، وإلا صورة القناة (main ١٠:٢٨م).
            # ممنوع نخترع صورة، وممنوع نستخدم صورة مقال تاني.
            "image": (rec.get("hero") or {}).get("img_abs")
                     or "https://msalah3003-blip.github.io/history-civilizations/assets/og/site.png",
        }
        t = re.sub(r"<!-- article-schema -->.*?<!-- /article-schema -->",
                   lambda m: "<!-- article-schema --><script type=\"application/ld+json\">%s</script><!-- /article-schema -->" % jdump(schema),
                   t, count=1, flags=re.S)

        # 5) الهيرو
        hero = rec.get("hero") or {}
        if hero.get("img"):
            # الهيرو بنسبة القالب 1600x760. صورة بنسبة غلط تتصلّح في الصورة نفسها،
            # مش بـCSS (main ١٠:٥١م) — فمفيش كلاس contain هنا.
            try:
                w, h = self.image_size(hero["img"])
            except LookupError:
                raise SystemExit("الصورة مش موجودة في الريبو: %s — مقاسها مش معروف" % hero["img"])
            hero_alt = hero.get("alt") or title
            t = re.sub(r'<div class="ahero"><img src="[^"]*" alt="[^"]*"',
                       '<div class="ahero"><img src="%s" alt="%s"' % (esc(hero["img"]), esc(hero_alt)),
                       t, count=1)
            # (ج) width/height في الوسم = أبعاد الملف الحقيقية، مش أبعاد القالب
            t = re.sub(r'(<div class="ahero"><img[^>]*?)width="\d+" height="\d+"',
                       lambda m: '%swidth="%d" height="%d"' % (m.group(1), w, h), t, count=1)
            # (أ) و(ب) أبعاد الـog والـalt — من الملف ومن العنوان
            t = re.sub(r'<meta property="og:image:width" content="[^"]*">',
                       '<meta property="og:image:width" content="%d">' % w, t, count=1)
            t = re.sub(r'<meta property="og:image:height" content="[^"]*">',
                       '<meta property="og:image:height" content="%d">' % h, t, count=1)
            t = re.sub(r'<meta property="og:image:alt" content="[^"]*">',
                       '<meta property="og:image:alt" content="%s">' % esc(hero_alt), t, count=1)
            if hero.get("credit"):
                t = re.sub(r'<span class="credit">[^<]*</span>',
                           '<span class="credit">%s</span>' % esc(hero["credit"]), t, count=1)
        else:
            # مفيش صورة للفيديو: نشيل الهيرو بدل ما نحط صورة مقال تاني.
            t = re.sub(r'<div class="ahero">.*?</div>\s*', '', t, count=1, flags=re.S)

        # 6) h1
        t = re.sub(r"<h1>.*?</h1>", "<h1>%s</h1>" % esc(title), t, count=1, flags=re.S)

        # 7) صورة الأرتيكل: الـalt من العنوان، والأبعاد من الملف.
        #    لو الملف مش عندنا (الصورة برابط مطلق من ريبو تاني) بنشيل width/height
        #    بدل ما نكتب أبعاد مخترعة — الصورة height:auto، فمفيش أثر بصري.
        t = re.sub(r'(<figure[^>]*><img src="[^"]*" alt=")[^"]*(")',
                   lambda m: m.group(1) + esc("عالم واحد — %s: %s" % (self.channel, title)) + m.group(2),
                   t, count=1)

        def fix_figure(m):
            tag = m.group(0)
            src = re.search(r'src="([^"]+)"', tag)
            if not src:
                return tag
            url = src.group(1)
            rel = None
            if url.startswith(self.site + "/"):
                rel = url[len(self.site) + 1:]
            elif not url.startswith("http"):
                rel = url
            size = None
            if rel:
                try:
                    size = self.image_size(rel)
                except LookupError:
                    size = None
            if size:
                return re.sub(r'width="\d+" height="\d+"', 'width="%d" height="%d"' % size, tag, count=1)
            return re.sub(r'\s+width="\d+"\s+height="\d+"', "", tag, count=1)

        t = re.sub(r'<figure[^>]*><img[^>]*>', fix_figure, t, count=1)

        # 8) النص: بيتحط بين بلوك الاشتراك اللي في وسط المقال و<h3>المصادر</h3>.
        #    بلوك الاشتراك (data-ow-sub="intro") جزء من القالب وبيتفضل زي ما هو —
        #    لو شلناه الصفحة بتفقد مكان الاشتراك اللي في وسط النص.
        body = rec.get("body_html", "").strip()
        m_intro = re.search(r'<section data-ow-sub="intro".*?</section>', t, re.S)
        if m_intro:
            # الفقرة الأولى بتروح فوق بلوك الاشتراك (زي القالب)، والباقي تحته.
            first_end = body.find("</p>")
            if first_end > 0:
                first_p, rest = body[:first_end + 4], body[first_end + 4:]
            else:
                first_p, rest = body, ""
            # (أ) من بعد الـfigure لحد بلوك الاشتراك
            m_fig = re.search(r'</figure>\s*', t, re.S)
            if not m_fig:
                raise SystemExit("القالب مش مطابق: </figure> مش موجود")
            t = t[:m_fig.end()] + "\n" + first_p + "\n" + t[m_intro.start():]
            # (ب) من بعد بلوك الاشتراك لحد <h3>المصادر</h3>
            m_intro = re.search(r'<section data-ow-sub="intro".*?</section>', t, re.S)
            start = m_intro.end()
            m_src = re.search(r'<h3>المصادر</h3>', t[start:], re.S)
            if not m_src:
                raise SystemExit("القالب مش مطابق: <h3>المصادر</h3> مش موجود بعد بلوك الاشتراك")
            t = t[:start] + "\n\n" + rest + "\n\n" + t[start + m_src.start():]
        else:
            t = re.sub(r'(</figure>\s*).*?(\s*<h3>المصادر</h3>)',
                       lambda m: m.group(1) + body + m.group(2), t, count=1, flags=re.S)

        # 9) المصادر
        srcs = rec.get("sources") or []
        src_html = "<p>" + " · ".join(
            '<a href="%s">%s</a>' % (esc(s["url"]), esc(s.get("name") or s["url"])) for s in srcs
        ) + "</p>"
        t = re.sub(r"(<h3>المصادر</h3>\s*).*?(\s*<div id=\"ow-network\")",
                   lambda m: m.group(1) + src_html + m.group(2), t, count=1, flags=re.S)

        # 10) siblings
        sib = rec.get("siblings") or []
        if sib:
            lis = "".join(
                '<li style="margin:.25rem 0"><a href="%s.html">%s</a></li>' % (esc(s["slug"]), esc(s["title"]))
                for s in sib
            )
            block = ('<!-- siblings --><div style="margin:26px 0;padding:14px 16px;border-top:1px solid #e5e5e5;'
                     'font-size:15px;line-height:1.9"><div style="font-weight:700;margin-bottom:6px">'
                     'اقرأ كمان من %s</div><ul style="margin:0;padding-inline-start:18px">%s</ul></div>'
                     % (esc(self.channel), lis))
            t = re.sub(r"<!-- siblings -->.*?</div></div>|<div style=\"margin:26px 0;padding:14px 16px.*?</ul></div>",
                       lambda m: block, t, count=1, flags=re.S)

        return t


# ---------- السجلات ----------

def add_to_sitemap(path: str, url: str, lastmod: str) -> bool:
    """يضيف <url> للسايتماب لو مش موجود. بيرجع True لو ضاف."""
    if not path or not os.path.exists(path):
        return False
    with open(path, encoding="utf-8") as f:
        txt = f.read()
    if "<loc>%s</loc>" % url in txt:
        return False
    entry = "  <url><loc>%s</loc><lastmod>%s</lastmod></url>\n" % (url, lastmod)
    idx = txt.rfind("</urlset>")
    if idx < 0:
        return False
    new = txt[:idx] + entry + txt[idx:]
    with open(path, "w", encoding="utf-8") as f:
        f.write(new)
    return True


def add_to_index(path: str, url_path: str, title: str, label: str = " · عالم واحد") -> bool:
    """يضيف سطر في all.html لو مش موجود (قائمة أبجدية بالعنوان)."""
    if not path or not os.path.exists(path):
        return False
    with open(path, encoding="utf-8") as f:
        txt = f.read()
    if 'href="%s"' % url_path in txt:
        return False
    row = '<li><a href="%s">%s%s</a></li>\n' % (url_path, title, label)
    # الترتيب أبجدي: ندخل قبل أول سطر عنوانه «أكبر» من عنواننا
    lines = txt.splitlines(keepends=True)
    pos = None
    for i, line in enumerate(lines):
        m = re.search(r'<li><a href="[^"]+">([^<]+)</a></li>', line)
        if m and m.group(1).strip() > (title + label).strip():
            pos = i
            break
    if pos is None:
        pos = len(lines)
    lines.insert(pos, row)
    with open(path, "w", encoding="utf-8") as f:
        f.writelines(lines)
    return True


def load_records(path: str):
    with open(path, encoding="utf-8") as f:
        data = json.load(f)
    if isinstance(data, dict):
        data = data.get("records", [])
    return data


def main() -> int:
    ap = argparse.ArgumentParser(description="مولّد صفحات history-civilizations")
    ap.add_argument("--records", required=True, help="ملف JSON فيه السجلات")
    ap.add_argument("--template", required=True, help="صفحة مرجعية من الموقع (القالب)")
    ap.add_argument("--out", default=".", help="مجلد المخرج")
    ap.add_argument("--site", default="https://msalah3003-blip.github.io/history-civilizations")
    ap.add_argument("--channel", default="تاريخ وحضارات")
    ap.add_argument("--blog", default="https://tarikh-hadarat.blogspot.com/")
    ap.add_argument("--yt", default="https://www.youtube.com/@TarikhHikaya")
    ap.add_argument("--sub", default="/go/sub/tarikhhikaya/")
    ap.add_argument("--root", default=".", help="جذر الريبو (عشان يقرا أبعاد الصور من الملفات)")
    ap.add_argument("--sitemap", default="", help="مسار sitemap.xml في الريبو — المولّد بيضيف السطر بنفسه")
    ap.add_argument("--index", default="", help="مسار all.html — المولّد بيضيف السطر في مكانه الأبجدي")
    ap.add_argument("--check", action="store_true", help="اعرض اللي هيتعمل من غير ما تكتب")
    args = ap.parse_args()

    with open(args.template, encoding="utf-8") as f:
        tpl = Template(f.read(), args.site, args.channel, args.blog, args.yt, args.sub, args.root)

    records = load_records(args.records)
    if not records:
        print("مفيش سجلات في %s" % args.records)
        return 1

    wrote, skipped, needs_source, bad = [], [], [], []
    for rec in records:
        slug = rec.get("slug") or rec.get("video_id") or ""
        if not slug_ok(slug) or not rec.get("title"):
            bad.append(slug or "(بدون اسم)")
            continue
        if not rec.get("sources"):
            needs_source.append(slug)
            continue
        path = os.path.join(args.out, slug + ".html")
        url = "%s/%s.html" % (args.site.rstrip("/"), slug)
        if os.path.exists(path):
            with open(path, encoding="utf-8") as f:
                old = f.read()
            if url in old and "</html>" in old:
                skipped.append(slug)
                continue
        page = tpl.render(rec)
        if args.check:
            print("هيكتب: %s (%d بايت)" % (path, len(page)))
        else:
            with open(path, "w", encoding="utf-8") as f:
                f.write(page)
            # الفهرس والسايتماب بيتحدثوا من المولّد نفسه — مش حد يفتكر يضيف بإيده
            if args.sitemap:
                if add_to_sitemap(args.sitemap, url, rec.get("date_modified") or rec.get("date_published", "")):
                    print("  + سايتماب: %s" % slug)
            if args.index:
                if add_to_index(args.index, "/%s/%s.html" % (args.site.rstrip("/").split("/")[-1], slug), rec.get("title", "")):
                    print("  + فهرس: %s" % slug)
        wrote.append(slug)

    print("اتكتب: %d · اتخطى (موجود ومكتمل): %d · محتاج مصدر: %d · سجل باظ: %d"
          % (len(wrote), len(skipped), len(needs_source), len(bad)))
    for s in wrote:
        print("  + %s.html" % s)
    for s in needs_source:
        print("  ! محتاج مصدر: %s" % s)
    for s in bad:
        print("  x سجل ناقص: %s" % s)
    return 1 if (needs_source or bad) else 0


if __name__ == "__main__":
    sys.exit(main())
