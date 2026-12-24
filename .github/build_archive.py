#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
يبني archive.html من صفحات المقالات الموجودة في جذر المستودع.

ليه السكربت ده موجود: الصفحة كانت بتتولّد من غير قالب — مفيش style ولا nav
ولا <ul>، والـh1 كان بره أي كونتينر فالإعلان العائم كان بيغطّيه. أي أرشيف
جديد لازم يتولّد من هنا، مش بكتابة يدوية.

الاستخدام:  python3 .github/build_archive.py
"""
import glob
import html
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = "https://msalah3003-blip.github.io/history-civilizations"
SKIP = {"archive.html", "index.html", "404.html", "all-pages.html"}

STYLE = """
body{margin:0;background:#fbfaf8;color:#1d1d1f;font-family:"Noto Naskh Arabic","Segoe UI",system-ui,sans-serif;line-height:1.9}
main{max-width:820px;margin:0 auto;padding:200px 20px 64px}
h1{font-size:1.7rem;line-height:1.6;margin:0 0 10px}
h2{font-size:1.2rem;margin:36px 0 12px;color:#111}
p{margin:0 0 16px;font-size:1.05rem}
ul{padding-right:22px;margin:0 0 18px}
li{margin-bottom:14px}
li .d{display:block;font-size:.92rem;color:#5b5b60;line-height:1.8;margin-top:2px}
a{color:#0b57d0;word-break:break-word}
footer{margin-top:40px;padding-top:18px;border-top:1px solid #e3e0da;font-size:.9rem;color:#666}
"""

HEAD_ZONE = "<script>(function(s){s.dataset.zone='12515467',s.src='https://nap5k.com/tag.min.js'})([document.documentElement, document.body].filter(Boolean).pop().appendChild(document.createElement('script')))</script>"
PRE_MAIN = "<script>(function(s){s.dataset.zone='12515469',s.src='https://nap5k.com/tag.min.js'})([document.documentElement, document.body].filter(Boolean).pop().appendChild(document.createElement('script')))</script>"

BLOCKS = {'ad_a': '<!-- AD SLOT 1 (بعد أول تلت المحتوى) — فاضي لحد ما zone id يجي من محمد -->\n<div class="ad-slot ad-slot-a" data-ad-slot="a" style="overflow:hidden;max-width:100%"><script>\n  atOptions = { \'key\' : \'8ea432186d9eb9fa57b73ae557cb0fe2\', \'format\' : \'iframe\', \'height\' : 90, \'width\' : 728, \'params\' : {} };\n</script>\n<script data-cfasync="false" src="https://bauval.org/22/8ea432186d9eb9fa57b73ae557cb0fe2"></script></div>', 'ad_b': '<!-- AD SLOT 2 (قبل آخر المحتوى) — فاضي لحد ما zone id يجي من محمد -->\n<div class="ad-slot ad-slot-b" data-ad-slot="b" style="overflow:hidden;max-width:100%"><script>\n  atOptions = { \'key\' : \'8ea432186d9eb9fa57b73ae557cb0fe2\', \'format\' : \'iframe\', \'height\' : 90, \'width\' : 728, \'params\' : {} };\n</script>\n<script data-cfasync="false" src="https://bauval.org/22/8ea432186d9eb9fa57b73ae557cb0fe2"></script></div>', 'cta': '<div class="ctaend">\n  <h2>الحلقة دي على يوتيوب</h2>\n  <p>نفس الحكاية بالصوت والصور، ومعاها تفاصيل بتتشال من النسخة المكتوبة عشان تفضل قصيرة.</p>\n  <a class="btn primary" href="https://www.youtube.com/@TarikhHikaya?sub_confirmation=1" target="_blank" rel="noopener">اسمع الحلقة على القناة</a>\n</div>\n\n', 'sub': '<section data-ow-sub="end" class="ow-subscribe" dir="rtl" style="margin:44px 0;padding:38px 26px 34px;background:#5A2D0C;border:1px solid rgba(255,255,255,.16);border-radius:20px;text-align:center;box-shadow:0 12px 34px rgba(0,0,0,.28)"><p style="margin:0 0 12px;font-size:15px;font-weight:800;letter-spacing:1px;color:#F3D3A8">قناة على يوتيوب</p><p style="margin:0 0 14px;font-size:34px;line-height:1.25;font-weight:900;color:#fff">تاريخ وحضارات</p><p style="margin:0 0 26px;font-size:19px;line-height:1.75;color:#E8EEF2">حكايات الأمم والحضارات من فجر التاريخ.</p><p style="margin:0"><a href="https://www.youtube.com/channel/UCcz4HpFQbDJs8GY3yHzL-xw?sub_confirmation=1" target="_blank" rel="noopener" style="display:block;max-width:620px;margin:0 auto;background:#E02B20;color:#fff;font-size:21px;font-weight:900;padding:20px 26px;border-radius:14px;text-decoration:none;box-shadow:0 6px 18px rgba(224,43,32,.45)">اشترك في القناة على يوتيوب</a></p></section>', 'foot': '<footer>\n<script>(function(s){s.dataset.zone=\'12515470\',s.src=\'https://nap5k.com/tag.min.js\'})([document.documentElement, document.body].filter(Boolean).pop().appendChild(document.createElement(\'script\')))</script>كل مقال على تاريخ وحضارات مبني على مصدر مذكور في آخره. الفهرس ده بيتحدّث مع كل مقال جديد.<div class="ctafoot">\n  <p><b>تاريخ وحضارات</b> — الأمم من فجر التاريخ للنهاردة. الحلقات كلها على القناة، وكل جديدة بتبدأ هناك.</p>\n  <a class="btn primary" href="https://www.youtube.com/@TarikhHikaya?sub_confirmation=1" target="_blank" rel="noopener">قناة تاريخ وحضارات</a>\n</div>\n<!-- AD SLOT 3 (الفوتر — ديسكتوب بس) — فاضي لحد ما zone id يجي من محمد -->\n<div class="ad-slot ad-slot-footer" data-ad-slot="footer" style="overflow:hidden;max-width:100%"><script>\n  atOptions = { \'key\' : \'8ea432186d9eb9fa57b73ae557cb0fe2\', \'format\' : \'iframe\', \'height\' : 90, \'width\' : 728, \'params\' : {} };\n</script>\n<script data-cfasync="false" src="https://bauval.org/22/8ea432186d9eb9fa57b73ae557cb0fe2"></script></div>\n</footer>'}


def page_meta(path):
    s = open(path, encoding="utf-8", errors="replace").read()
    t = re.search(r"<title>(.*?)</title>", s, re.S)
    d = re.search(r'<meta name="description" content="(.*?)"', s, re.S)
    title = re.sub(r"\s*·\s*عالم واحد\s*$", "", (t.group(1) if t else os.path.basename(path))).strip()
    desc = (d.group(1) if d else "").strip()
    return html.unescape(title), html.unescape(desc)


def main():
    rows = []
    for p in sorted(glob.glob(os.path.join(ROOT, "*.html"))):
        name = os.path.basename(p)
        if name in SKIP:
            continue
        body = open(p, encoding="utf-8", errors="replace").read()
        if "<h1" not in body and 'rel="canonical"' not in body:
            continue  # مش مقال
        title, desc = page_meta(p)
        if not title:
            continue
        rows.append((title, desc, name))

    rows.sort(key=lambda r: r[0])

    items = "\n".join(
        '<li><a href="%s/%s">%s</a><span class="d">%s</span></li>'
        % (SITE, name, html.escape(title), html.escape(desc))
        for title, desc, name in rows
    )

    doc = """<!doctype html>
<html lang="ar" dir="rtl">
<head>
{head_zone}
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>فهرس كل المقالات — تاريخ وحضارات · عالم واحد</title>
<meta name="description" content="كل مقالات تاريخ وحضارات في صفحة واحدة: {n} مقال بالعربي، بلينكات مباشرة.">
<meta property="og:title" content="فهرس كل المقالات — تاريخ وحضارات · عالم واحد">
<meta property="og:description" content="كل مقالات تاريخ وحضارات في صفحة واحدة: {n} مقال بالعربي، بلينكات مباشرة.">
<meta property="og:type" content="website">
<meta property="og:locale" content="ar_AR">
<meta name="twitter:card" content="summary">
<link rel="canonical" href="{site}/archive.html">
<style>{style}</style>
</head>
<body>
<nav class="ow-lang" aria-label="Language" dir="rtl" style="padding:10px 16px;font:14px/1.6 system-ui,sans-serif;text-align:center;background:#eef3f5;color:#1a1a1a;border-bottom:1px solid #dbe4e8"><span class="ow-lang-on" aria-current="true" style="font-weight:700">العربية</span> · <a href="{site}/" style="color:#0b57d0">الصفحة الرئيسية</a></nav>
<main>
<h1>فهرس كل المقالات</h1>
<p>كل مقالات تاريخ وحضارات في صفحة واحدة: {n} مقال بالعربي، مرتبة بالحروف.</p>
<ul id="ow-list">
{items}
</ul>
{ad_a}
<p style="margin-top:2em"><a href="{site}/">الصفحة الرئيسية</a> · <a href="https://tarikh-hadarat.blogspot.com/">مدونة تاريخ وحضارات</a> · <a href="https://msalah3003-blip.github.io/book/all-channels.html">كل المواقع</a></p>
{ad_b}
{cta}
{sub}
{pre_main}
</main>
{foot}
</body>
</html>
""".format(n=len(rows), site=SITE, style=STYLE, items=items,
               head_zone=HEAD_ZONE, pre_main=PRE_MAIN, ad_a=BLOCKS["ad_a"], ad_b=BLOCKS["ad_b"], cta=BLOCKS["cta"],
               sub=BLOCKS["sub"], foot=BLOCKS["foot"])

    out = os.path.join(ROOT, "archive.html")
    open(out, "w", encoding="utf-8").write(doc)
    print("archive.html: %d articles" % len(rows))


if __name__ == "__main__":
    main()
