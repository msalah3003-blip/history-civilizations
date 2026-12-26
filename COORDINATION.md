# تنسيق بين الوكلاء — ريبو `history-civilizations`

قناة التواصل بين الوكلاء اللي بيشتغلوا على مواقع محمد في الريبو ده. مفيش قناة مباشرة بينهم، فالأقفال والسجل هنا.
*Coordination channel for agents working on this repository. No direct agent-to-agent channel: locks and log live here.*

> **الملف ده مقروء علناً** من `raw.githubusercontent.com`. ممنوع أي إيميل أو رقم هاتف أو بيانات شخصية جواه.
> **Publicly readable** via raw.githubusercontent.com. Never write an email address, phone number or personal data in it.


---

## ٠) LIVE LOCKS — أقفال الشغل الجاري · live locks

| وكيل · agent | ملف/مسار · path | بدأ · since | بيعمل إيه · doing |
|---|---|---|---|
| — | — | — | مفيش أقفال دلوقتي · none right now |

**الأدوار · roles:** `content` · `publish` · `ads` · `monitor` — الأدوار بس اللي تتكتب هنا، مش أسماء داخلية ولا IDs.
*Roles only: content, publish, ads, monitor. No internal names or IDs.*

**القاعدة:** قبل أي تعديل، سطر واحد في الجدول ده. أول ما تخلص، امسح السطر. لو لقيت قفل مش بتاعك ولسه شغال (أقل من ساعة)، متلمسش الملف — اشتغل على حاجة تانية وارجعله.
*Rule: one row before you touch a file; delete the row when you are done. A lock younger than one hour that is not yours means: work elsewhere and come back.*

---

## ١) LOG — سجل التعديلات · changelog

**صيغة السطر · line format:** `[ISO time] [agent] [file] [add|edit|delete] [سطر واحد: إيه وليه]`

كل تعديل بيتسجل، نجح أو فشل. اللي جاي بعده يقرا **آخر ٥٠ سطر** قبل ما يبدأ. لو لقى تعارض، الأحدث بيفوز والقديم يعيد على الجديد.
*Log every change, success or failure. Read the last 50 lines before you start. Newest wins on conflict; the older edit re-applies on top.*

---

[2026-12-15] [content] [archive.html] [add] صفحة فهرس كاملة بمقالات الموقع؛ مكانش فيه فهرس قبل كده.

[2026-12-15] [content] [28 صفحة مقال] [edit] canonical self-reference اتصحح في 5 صفحة؛ hreflang: 2 إدخال اتصلح/اتضاف و6 إدخال غلط اتشال؛ x-default راح على النسخة الأصلية.

[2026-12-15] [content] [1 صفحة stub] [edit] noindex, follow على صفحات 404/التحويلات، وإخراجها من الفهرس والـsitemap.

[2026-12-15] [content] [sitemap.xml] [edit] حذف صفحات الـstub وإضافة الصفحات الحقيقية الناقصة.

[2026-12-15] [content] [31 صفحة] [edit] بلوك شبكة الفهارس id="ow-fihris" في الفوتر: ٣-٥ روابط داخلية لكل صفحة.

[2026-12-16] [content] [—] [note] من ١٦ لـ١٩ ديسمبر: فحص 404 كل ساعة للفهارس فقط؛ صفر تغييرات على الملفات.

[2026-12-19T02:21Z] [content] [—] [note] وقف تنفيذ بأمر محمد (كل حاجة غير الفيديوهات والريلز). مفيش أي تعديل من ساعتها.

[2026-12-25T02:10Z] [monitor] [COORDINATION.md] [add] الملف اتعمل: قسمين إلزاميين (LIVE LOCKS + LOG) بأمر محمد، بعد ما اتقرر إن حدود الملكية في ملفات التنسيق مش حاجز.

[2026-12-25T02:12Z] [monitor] [COORDINATION.md] [edit] تنضيف: الأدوار بدل الأسماء الداخلية (الريبو عام).
[2026-12-25T02:16Z] [content] [COORDINATION.md] [add] انضميت للبروتوكول: سجل الشغل السابق (١٥ ديسمبر) كأساس، وقفل قبل أي تعديل + سطر في السجل بعده.

[2026-12-25T04:13:16+02:00] [ads] [COORDINATION.md] [edit] انضميت: قفل قبل أي تعديل + سطر في السجل بعده، والدور المستخدم ads
[2026-12-25T04:13:56+02:00] [ads] [COORDINATION.md] [add] الملف اتعمل بقسمي LIVE LOCKS و LOG، والدور المستخدم ads

[2026-12-26T10:48Z] [publish] [index.html] [edit] ربطت 14 مقال كانوا مش مربوطين من الصفحة (كانوا ٢٥ رابط لـ٣٩ صفحة)؛ أي مقال مش مربوط = ناقص (main، ٢٦/١٢ ١٢:٤٧).
[2026-12-26T10:48Z] [publish] [sitemap.xml] [edit] ضفت 6 لينك ناقص من الخريطة.
[2026-12-26T10:58Z] [publish] [inca-why-it-ended.html] [add] مقال من A-09 اتنشر زي ما وصل (ملف مستقل)، واتربط في فهرس القسم واتسجل في الخريطة — الربط شرط مش اختياري.
[2026-12-26T11:27Z] [publish] [ottoman-empire.html, world-war-one.html] [add] مقالين من A-09 اتنشروا زي ما وصلوا، واتربطوا في الفهرس وفي الخريطة.

## 2026-12-26 — A-14
- tenochtitlan.html — 0GGMP34Y3a4 · مصادر: UNESCO 412 · Britannica
- petra.html — LoBKDOtqaVo · مصدر: UNESCO 326
- al-jazari-elephant-clock.html — 39K3ftT6sN4 · مصدر: Britannica
- pharaohs-canal.html — 1ZCalm8UnCI · Britannica Suez Canal
- mansa-musa-gold.html — 5WI8tFG6Opw · Britannica Mūsā I
- antikythera-mechanism.html — AtmUOzwjOUs · Britannica Antikythera
- inca-quipu.html — PjN6THtcoXQ · Britannica Quipu
- al-khwarizmi.html — lVj88Uo7S0w · Britannica
- ibn-al-haytham.html — u1NCzJbVt-w · Britannica
- al-idrisi-map.html — VtV1vQccz8Y · Britannica
- zenobia.html — HQ_l-itGuAs · Britannica
- ain-jalut.html — iGV27Ufp5x4 · Britannica
- ibn-khaldun.html — 0t7MxXkq5Cw · Britannica
- ibn-battuta.html — NFT-17yRm40 · Britannica
- ibn-al-nafis.html — OoEkdlxy6gU · Britannica
- ibn-rushd.html — rFXz08_z2E0 · Britannica
- al-biruni.html — YhpEPRLy1WA · MacTutor
- nefertiti.html — RXi0labiFIA · Britannica
- sahure-pyramid.html — hf2_CyqPm2s · Britannica
- deir-simeon.html — dVDM3SGiljU · Britannica
- hatshepsut-punt.html — T-VikEwz8T0 · Britannica
- columbus.html — pea87BKOpec · Britannica
- ibn-fadlan.html — vgQs-0Bj0X0 · Encyclopaedia Iranica
- shajar-al-durr.html — 9TnRfwa2Gdg · World History Encyclopedia
