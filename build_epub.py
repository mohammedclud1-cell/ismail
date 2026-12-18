# -*- coding: utf-8 -*-
"""يبني الكتاب الإلكتروني التفاعلي EPUB3 لمشروع «دانة وبحر المادة».
الاستخدام:  python3 build_epub.py https://USER.github.io/REPO/
(الرابط هو عنوان الموقع بعد نشره على GitHub Pages)"""
import os, re, sys, json, zipfile, html, uuid, datetime, glob, shutil
from content import *

ROOT = os.path.dirname(os.path.abspath(__file__))
BASE = (sys.argv[1] if len(sys.argv) > 1 else os.environ.get("BASE_URL", "")).rstrip("/") + "/"
DRAFT = BASE == "/"
if DRAFT:
    BASE = "https://example.invalid/RABET-AL-MAWQE3/"  # مسودة: يجب إعادة البناء برابط النشر الحقيقي
OUT = os.path.join(ROOT, "dist")
os.makedirs(OUT, exist_ok=True)
E = lambda s: html.escape(str(s), quote=True)

def link(path, label, cls="btn"):
    url = BASE + path
    return f'<p class="lnk"><a class="{cls}" href="{E(url)}">{label}</a><br/><span class="url" dir="ltr">{E(url)}</span></p>'

def page(title, body, scripts=(), kind=""):
    sc = "".join(f'<script src="../js/{s}"></script>' for s in scripts)
    return f'''<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE html>
<html xmlns="http://www.w3.org/1999/xhtml" xmlns:epub="http://www.idpf.org/2007/ops" xml:lang="ar" lang="ar" dir="rtl">
<head><meta charset="UTF-8"/><title>{E(title)}</title><link rel="stylesheet" type="text/css" href="../css/book.css"/></head>
<body dir="rtl" class="{kind or 'neutral'}">{body}{sc}</body></html>'''

def link_abs(url, label, cls="btn"):
    return f'<p class="lnk"><a class="{cls}" href="{E(url)}">{label}</a><br/><span class="url" dir="ltr">{E(url)}</span></p>'

def table(head, rows, cls="t"):
    return (f'<table class="{cls}"><thead><tr>' + "".join(f"<th>{E(h)}</th>" for h in head) + "</tr></thead><tbody>" +
            "".join("<tr>" + "".join(f"<td>{c}</td>" for c in r) + "</tr>" for r in rows) + "</tbody></table>")

def ul(items, tag="ul"): return f"<{tag}>" + "".join(f"<li>{E(i)}</li>" for i in items) + f"</{tag}>"

DANA = open(os.path.join(ROOT, "site/assets/js/ui.js"), encoding="utf-8").read().split("const DANA_SVG = `")[1].split("`;")[0].strip()

GFORM = os.environ.get("GFORM_URL", "").strip()
BAN = {"acad": '<p class="banner acad">📘 صفحة أكاديمية — للمعلم والمحكّم</p>',
       "stu": '<p class="banner stu">🧒 صفحة التلميذ — رحلة الغوّاص الصغير</p>', "": ""}

def P(file, title, body, kind="stu", scripts=(), props=""):
    pages.append((file, title, page(title, BAN[kind] + body, scripts, kind), props))

def sec(kind, html_):
    lab = "📘 للمعلم والمحكّم" if kind == "acad" else "🧒 للتلميذ"
    return f'<div class="sec {kind}"><p class="tag">{lab}</p>{html_}</div>'

def say(text):
    return f'<button type="button" class="say" data-say="{E(text)}">🔊 استمع</button>'

pages = []  # (file, title, xhtml, props)
F = {k: f"{i+1:02d}_{k}.xhtml" for i, k in enumerate(
    ["cover", "assignment", "lesson", "objective", "toc", "guide", "diagnostic", "test_link", "skills", "routing",
     "path_low", "path_mid", "path_high", "transitions", "goal", "webar", "final_assess", "plan", "refs", "qr"])}

def navbar():
    return (f'<div class="nav"><a href="{F["diagnostic"]}">🤿 الفحص</a> <a href="{F["routing"]}">🧭 التوجيه</a> <a href="{F["path_low"]}">🏖️ الساحل</a> '
            f'<a href="{F["path_mid"]}">⚓ الهِير</a> <a href="{F["path_high"]}">🐠 الأعماق</a> <a href="{F["goal"]}">🔍 الهدف</a> <a href="{F["toc"]}">📑 الفهرس</a></div>')

# 1) الغلاف
P(F["cover"], "الغلاف", f'''
<div class="cover"><img src="../images/cover.png" alt="غلاف الكتاب: دانة وبحر المادة"/></div>
<div class="box center">
<h1>دانة وبحر المادة</h1><p class="sub">درس رقمي تفاعلي وفق نظام التدريس الذكي (ITS) — {E(LESSON["title"])}</p>
{table(["البيان", "التفاصيل"], [["المقرر", E(STUDENT["course"])], ["الكلية", E(STUDENT["college"])], ["اسم الطالب", E(STUDENT["name"])],
  ["الرقم الجامعي", E(STUDENT["id"])], ["الشعبة", E(STUDENT["section"])], ["موعد التسليم", E(STUDENT["due"])]])}
</div>''', "")

# 2) بيانات التكليف
P(F["assignment"], "بيانات التكليف", f'''
<h1>📋 بيانات التكليف</h1>
<div class="box"><p><b>عنوان التكليف:</b> إنشاء درس رقمي (عمل فردي) — المشروع النهائي، 40 درجة.</p>
<p><b>شرح مبسط:</b> صممتُ درسًا رقميًا تفاعليًا على شكل كتاب إلكتروني بصيغة EPUB3، يطبق فكرة <b>نظام التدريس الذكي (ITS)</b>: يبدأ التلميذ باختبار تشخيصي إلكتروني من 20 سؤالًا (100 درجة)، وعلى أساس درجته يُوجَّه إلى أحد ثلاثة مسارات تعلم مخصصة (منخفض، متوسط، مرتفع)، لكل منها نشاط غامر وتقييم بتغذية راجعة، ثم يلتقي الجميع في نشاط الهدف التعليمي بتقنية الواقع المعزز عبر الويب (WebAR) وتقييمه بمحك واضح وآلية دعم لمن لم يحقق الهدف. صُممت الأنشطة وفق نموذج <b>TPACK</b>.</p></div>
<div class="box sand"><h2>🌊 الفكرة الإبداعية: {E(THEME["name"])}</h2><p>{E(THEME["idea"])}</p><p><b>لماذا هذه الفكرة؟</b> {E(THEME["why"])}</p></div>
<h2>🎨 الهوية البصرية</h2>
{table(["اللون", "الرمز", "الاستخدام"], [[f'<span class="sw" style="background:{c}"></span> {E(n)}', c, E(u)] for n, c, u in THEME["palette"]])}
<p><b>الخطوط:</b> {E(THEME["fonts"])}.</p>
<p><b>التمييز البصري:</b> الصفحات الأكاديمية (للمعلم والمحكّم) ذات شريط كحلي 📘 وخلفية رمادية فاتحة، وصفحات التلميذ ذات شريط مرجاني 🧒 وخلفية لؤلؤية.</p>''', "acad")

# 3) بيانات الدرس
book_imgs = sorted(glob.glob(os.path.join(ROOT, "book_pages", "*.png")) + glob.glob(os.path.join(ROOT, "book_pages", "*.jpg")))[:3]
def _pg(p, i):
    m = re.search(r"(\d+)", os.path.basename(p)); return f"ص {int(m.group(1))}" if m else f"صفحة {i+1}"
imgs_html = "".join(f'<figure><img src="../images/book_{i+1}{os.path.splitext(p)[1]}" alt="{_pg(p, i)} من درس المادة وقياسها في كتاب الطالب"/><figcaption>{_pg(p, i)} من درس «{E(LESSON["title"])}» كما تظهر في كتاب الطالب</figcaption></figure>' for i, p in enumerate(book_imgs))
if not imgs_html:
    imgs_html = '<div class="box note"><p>📌 [ضع هنا لقطات صفحات الدرس من كتاب الطالب — صفحة إلى 3 صفحات، في مجلد book_pages ثم أعد البناء]</p></div>'
P(F["lesson"], "بيانات الدرس الرقمي", f'''
<h1>📘 بيانات الدرس الرقمي</h1>
{table(["البيان", "التفاصيل"], [["الكتاب المدرسي", E(LESSON["book"])], ["المادة", E(LESSON["subject"])], ["الصف والمرحلة", E(LESSON["grade"])],
  ["عنوان الوحدة", E(LESSON["unit"])], ["عنوان الدرس", E(LESSON["title"])], ["موقعه في الكتاب", E(LESSON["chapter"] + "، " + LESSON["pages"])], ["رابط الكتاب", f'<span class="url" dir="ltr">{E(LESSON["book_url"])}</span>']])}
<h2>صورة الدرس كما يظهر في كتاب المقرر</h2>{imgs_html}
<h2>مطابقة المحتوى مع كتاب الطالب</h2>{table(["الصفحة", "ما في الكتاب", "توظيفه في الدرس الرقمي"], [["ص " + a, E(b), E(c)] for a, b, c in BOOK_ALIGN])}
<p><b>حدود الهدف:</b> {E(BOOK_SCOPE)}</p>
<h2>المفاهيم الجديدة</h2><p class="chips">{"".join(f'<span class="chip">{E(c)}</span>' for c in NEW_CONCEPTS)}</p>''', "acad")

# 4) الهدف
P(F["objective"], "الهدف التعليمي", f'''
<h1>🎯 الهدف التعليمي</h1>
<div class="goal">{E(OBJECTIVE)}</div>
<p><b>المستوى المعرفي:</b> {E(OBJECTIVE_LEVEL)}</p><p><b>مبرر الاختيار:</b> {E(OBJECTIVE_WHY)}</p>
<h2>الكفايات الرئيسة والفرعية</h2>{table(["المادة", "الكفاية الرئيسة", "الكفاية الفرعية", "توظيفها في الدرس"], [[E(sj), E(mn), "<br/>".join(E(n + " " + t) for n, t in sb), E(us)] for sj, mn, sb, us in COMPETENCIES])}
<p class="mini">المصدر: {E(COMPETENCIES_SRC)}</p>
<h2>خصائص SMART</h2>{table(["الخاصية", "تحققها في الهدف"], [[E(a), E(b)] for a, b in SMART])}
<h2>محك الحكم على تحقق الهدف</h2><p>{E(GOAL["criterion"]["rule"])}</p>
{sec("stu", "<p><b>🧒 هدفي بلغتي:</b> سأقارن بين خمسة أزواج من الأشياء في الكتلة والحجم: أتوقّع في دكان الطوّاش 360°، ثم أقرأ الميزان والمخبار في الواقع المعزز، وأكتشف هل الشيء الأكبر هو الأثقل دائمًا.</p>" + say("سأقارن بين خمسة أزواج من الأشياء في الكتلة والحجم: أتوقّع في دكان الطوّاش 360°، ثم أقرأ الميزان والمخبار في الواقع المعزز، وأكتشف هل الشيء الأكبر هو الأثقل دائمًا."))}''', "acad", scripts=("speak.js",), props="scripted")

# 5) الفهرس
TOC = [(F["cover"], "الغلاف", ""), (F["assignment"], "بيانات التكليف والفكرة الإبداعية", "📘"), (F["lesson"], "بيانات الدرس الرقمي", "📘"),
       (F["objective"], "الهدف التعليمي", "📘"), (F["toc"], "فهرس المحتويات", ""), (F["guide"], "إرشادات استخدام الكتاب", "🧒"),
       (F["diagnostic"], "واجهة التقييم التشخيصي: فحص الغوّاص", "🧒"), (F["test_link"], "رابط الاختبار التشخيصي الإلكتروني", "🧒"),
       (F["skills"], "جدول المهارات والمعارف السابقة", "📘"), (F["routing"], "واجهة التوجيه إلى المسارات", "🧒"),
       (F["path_low"], "المسار المنخفض: الساحل", "🧒📘"), (F["path_mid"], "المسار المتوسط: الهِير", "🧒📘"), (F["path_high"], "المسار المرتفع: الأعماق", "🧒📘"),
       (F["transitions"], "روابط الانتقال بين المسارات والهدف", "🧒"), (F["goal"], "واجهة الهدف التعليمي", "🧒📘"),
       (F["webar"], "نشاط الواقع المعزز WebAR وإرشاداته", "🧒"), (F["final_assess"], "التقييم النهائي للهدف", "🧒📘"),
       (F["plan"], "خطة الدرس", "📘"), (F["refs"], "المصادر والمراجع", "📘"), (F["qr"], "ملحق: جميع روابط الدرس ورموز QR", "🧒📘")]
P(F["toc"], "فهرس المحتويات", '<h1>📑 فهرس المحتويات</h1><p class="small">📘 صفحة أكاديمية • 🧒 صفحة التلميذ • اضغط أي عنوان للانتقال إليه.</p><ol class="toc">' +
  "".join(f'<li><a href="{f}">{E(t)}</a> <span class="k">{k}</span></li>' for f, t, k in TOC) + "</ol>", "")

# 6) الإرشادات
GUIDE_TXT = "مرحبًا! أنا دانة، لؤلؤة من بحر البحرين. ابدأ بفحص الغوّاص، ثم اذهب إلى مسارك، ثم إلى دكان الطوّاش 360° وميزان الطوّاش السحري مع زميلك، ثم أجب عن سؤال الهدف."
P(F["guide"], "إرشادات الاستخدام", f'''
<h1>🧭 إرشادات لك أيها الغوّاص الصغير</h1>
<div class="dana">{DANA}<p>مرحبًا! أنا <b>دانة</b>، لؤلؤة من بحر البحرين. سأرافقك في رحلتك لتكتشف <b>المادة</b> وكيف نقيس <b>كتلتها</b> و<b>حجمها</b>.</p></div>
<p>{say(GUIDE_TXT)}</p>
<ol class="steps">
<li>🤿 ابدأ بـ<b>فحص الغوّاص</b> (الاختبار التشخيصي): 20 سؤالًا، لكل سؤال 5 درجات.</li>
<li>📊 ستظهر لك درجتك و<b>مسارك</b>: الساحل (أقل من 25) أو الهِير (25 إلى 75) أو الأعماق (أكثر من 75).</li>
<li>🗺️ في صفحة مسارك: افتح النشاط من الزر، ونفّذ المحطات بنفسك، واجمع اللآلئ والشارات.</li>
<li>📝 أجب عن <b>سؤال التقييم</b> في نهاية مسارك، واقرأ التغذية الراجعة. يمكنك المحاولة مرة أخرى.</li>
<li>🔍 انتقل إلى <b>دكان الطوّاش 360°</b> لتتوقّع، ثم إلى <b>ميزان الطوّاش السحري</b> (الواقع المعزز) مع زميلك لتقارن، ثم أجب عن <b>التقييم النهائي</b>.</li>
</ol>
<div class="box note"><p>🔊 زر «استمع» يقرأ لك التعليمات. • 🌐 الأنشطة تحتاج إلى اتصال بالإنترنت. • 📷 نشاط الواقع المعزز يحتاج إلى جوال أو جهاز لوحي بكاميرا. • 🔁 يمكنك التنقل بين الصفحات من شريط التنقل أعلى الصفحات. • 🔒 لا تحتاج إلى أي حساب أو تسجيل دخول.</p></div>
{link("", "🏝️ افتح موقع الرحلة كاملًا")}''', "stu", scripts=("speak.js",), props="scripted svg")

# 7) واجهة التشخيص
P(F["diagnostic"], "فحص الغوّاص", f'''
{navbar()}<h1>🤿 واجهة التقييم التشخيصي: فحص الغوّاص</h1>
<div class="dana">{DANA}<p>قبل أن يغوص الغوّاص يفحص <b>الفطام</b> والحبل والسلة! وأنت قبل الغوص في درسنا نفحص ما تعرفه: الملاحظة بالحواس، ومقارنة الأحجام والأثقال، وقراءة الأعداد والتدريج، ومقارنة السعة.</p></div>
<p>{say("قبل الغوص نفحص ما تعرفه. عشرون سؤالًا، لكل سؤال خمس درجات. اختر إجابة واحدة لكل سؤال. لا تقلق، الفحص يساعدنا على اختيار المسار المناسب لك.")}</p>
<div class="box"><p>📝 <b>20 سؤال اختيار من متعدد</b> مرتبة من السهل إلى الصعب • لكل سؤال 4 بدائل • <b>5 درجات</b> لكل سؤال • الدرجة الكلية <b>100</b>.</p>
<p>بعد الفحص تظهر درجتك ومسارك المقترح فورًا.</p></div>
<p class="small">حلّ الفحص هنا داخل الكتاب 👇 (إذا كان قارئ الكتب يدعم التفاعل)، أو من <a href="{F["test_link"]}">صفحة رابط الاختبار الإلكتروني</a>.</p>
<div id="quiz" class="box"><p>⏳ إذا لم يظهر الاختبار هنا، استخدم <a href="{F["test_link"]}">رابط الاختبار</a>.</p></div>''',
  "stu", scripts=("data.js", "quiz.js", "speak.js"), props="scripted svg")

# 8) رابط الاختبار
gform = (f'<h2>1) الاختبار التشخيصي على Google Forms (المعتمد)</h2><p>اختبار بنقاط (Quiz) من 100 درجة: بعد الإرسال اضغط «عرض النتيجة» لتعرف درجتك، ثم اضغط رابط مسارك في رسالة الشكر أو في <a href="{F["routing"]}">واجهة التوجيه</a>.</p>' + link_abs(GFORM, "📋 افتح الاختبار التشخيصي على Google Forms")) if GFORM else ""
P(F["test_link"], "رابط الاختبار التشخيصي", f'''
{navbar()}<h1>🔗 رابط الاختبار التشخيصي الإلكتروني</h1>
{gform}
<h2>{"2) نسخة احتياطية: " if GFORM else ""}الاختبار الإلكتروني في موقع الرحلة</h2>{"<p>الأسئلة والدرجات نفسها، وتُستخدم إن تعذّر فتح Google Forms.</p>" if GFORM else ""}<p>تعرض السؤال تلو الآخر مع زر الاستماع، وتظهر الدرجة والمسار مباشرة مع زر الانتقال إليه.</p>
{link("diagnostic/", "🤿 افتح فحص الغوّاص")}
<p>20 سؤالًا • 5 درجات لكل سؤال • تصحيح آلي • يعمل على الجوال والحاسوب.</p>
<div class="box note"><p>🔒 لا يتطلب الاختبار تسجيل دخول التلميذ.</p></div>
<p class="center"><a class="btn" href="{F["routing"]}">🧭 انتقل إلى واجهة التوجيه ←</a></p>''', "stu")

# 9) جدول المهارات
rows = []
qs = diagnostic()
for code, name, src, subs in PRIOR:
    for i, (sk, txt) in enumerate(subs):
        nums = [q for q in qs if q["skill"] == sk]
        rows.append([f"<b>{code}</b> {E(name)}<br/><small>{E(src)}</small>" if i == 0 else "↑", f"{sk}: {E(txt)}",
                     "، ".join(str(q["n"]) for q in nums), "، ".join(q["letter"] for q in nums), str(5 * len(nums)), "، ".join(q["diff"] for q in nums)])
P(F["skills"], "جدول المهارات السابقة", f'''
<h1>🧩 جدول المهارات والمعارف السابقة وتحليلها وأسئلتها</h1>
<p>حُددت المهارات السابقة اللازمة لتحقيق الهدف من الدروس والصفوف السابقة، وقُسمت كل مهارة إلى مهارتين فرعيتين، ولكل فرعية سؤالان (10 درجات).</p>
{table(["المهارة/المعرفة السابقة", "المهارة/المعرفة الفرعية", "أرقام الأسئلة", "الإجابات الصحيحة", "الدرجات", "مستوى الصعوبة"], rows)}
<h2>صلة كل مهارة بالهدف</h2>{table(["المهارة", "كيف تخدم الهدف"], [[E(k), E(v)] for k, v in PRIOR_LINK.items()])}
<p><b>قاعدة التوجيه:</b> أقل من 25 ← المنخفض • من 25 إلى 75 ← المتوسط • أكثر من 75 ← المرتفع. المسارات الثلاثة تُنفَّذ <b>قبل الدرس</b> وتعالج المهارات السابقة التي كشفها التشخيص، ثم يلتقي الجميع عند نشاط الهدف.</p>
<h2>تطبيق TPACK على الاختبار التشخيصي</h2>{table(["العنصر", "التطبيق"], [[k, E(v)] for k, v in DIAG_TPACK.items()])}''', "acad")

# 10) واجهة التوجيه
P(F["routing"], "واجهة التوجيه", f'''
{navbar()}<h1>🧭 واجهة التوجيه: إلى أي عمق ستغوص؟</h1>
<div class="dana">{DANA}<p>انظر إلى درجتك في فحص الغوّاص، ثم اضغط على مسارك. كل مسار رحلة ممتعة، وفي النهاية نلتقي جميعًا عند <b>ميزان الطوّاش السحري</b>!</p></div>
<p>{say("انظر إلى درجتك في فحص الغوّاص. إذا كانت أقل من خمس وعشرين فاذهب إلى الساحل. إذا كانت من خمس وعشرين إلى خمس وسبعين فاذهب إلى الهير. وإذا كانت أكثر من خمس وسبعين فاذهب إلى الأعماق.")}</p>
<div class="route low"><h2>🏖️ الساحل — أقل من 25 درجة</h2><p>رحلة قصة مصوّتة مع دانة: نراجع الحواس، ومقارنة الأكبر والأثقل، وسعة الأواني خطوة بخطوة.</p><p><a class="btn" href="{F["path_low"]}">ادخل مسار الساحل ←</a></p></div>
<div class="route mid"><h2>⚓ الهِير — من 25 إلى 75 درجة</h2><p>مختبر سفينة البوم: ميزان بخرزات اللؤلؤ، وجحلة مدرّجة تقرأ تدريجها، وأوانٍ تقارن سعتها.</p><p><a class="btn" href="{F["path_mid"]}">ادخل مسار الهِير ←</a></p></div>
<div class="route high"><h2>🐠 الأعماق — أكثر من 75 درجة</h2><p>غوص افتراضي 360°: تحدي حجر الغوّاص والإزاحة والطفو.</p><p><a class="btn" href="{F["path_high"]}">ادخل مسار الأعماق ←</a></p></div>''',
  "stu", scripts=("speak.js",), props="scripted svg")

# 11-13) المسارات
PFILES = {"low": (F["path_low"], "path1/", "🏖️"), "mid": (F["path_mid"], "path2/", "⚓"), "high": (F["path_high"], "path3/", "🐠")}
PSAY = {"low": "مرحبًا بك في الساحل! سنسمع قصة دانة، ونرتب الأشياء ونقارن بينها، ونجمع أربع لآلئ.",
        "mid": "مرحبًا بك في الهير! ستوازن الأشياء بخرزات اللؤلؤ، وتقرأ تدريج الجحلة، وتقارن سعة الأواني، وتجمع ثلاث شارات.",
        "high": "مرحبًا بك في الأعماق! ستغوص في بيئة ثلاثية الأبعاد، وتكتشف الإزاحة والطفو، وتحل تحدي حجر الغواص."}
for key in ["low", "mid", "high"]:
    Pp = PATHS[key]; A = Pp["activity"]; f, web, ic = PFILES[key]
    head = ["المهارة السابقة", "الفرعية", "الفاقد التعليمي المتوقع", "المهارة المستهدفة في النشاط", "كيف يُعالج في النشاط"]
    trows = [[E(c) for c in r] for r in Pp["table"]]
    if key == "high":
        head = ["المحتوى الإثرائي", "المهارة/المعرفة الجديدة الإضافية", "كيف يتعلمها في النشاط"]
        trows = [[E(r[0]), E(r[3]), E(r[4])] for r in Pp["table"]]
    acad = f'''<p>{E(Pp["loss_intro"])}</p>
<h2>🧩 مهارات المسار (قبل الدرس، من نتائج التشخيص)</h2>{ul(Pp["skills"])}
<h2>{"📗 المحتوى الإثرائي الجديد" if key == "high" else "📗 الفاقد التعليمي والمهارات المستهدفة"}</h2>{table(head, trows)}
<h2>🎮 النشاط الغامر: {E(A["title"])}</h2>
{table(["العنصر", "الوصف"], [["المعرفة/المهارة المستهدفة", E(A["target"])], ["التقنية الغامرة (TK)", E(A["tech"])], ["الاستراتيجية (PK)", E(A["strategy"])],
  ["مبرر اختيار التقنية", E(A["why_tech"])], ["مبرر اختيار الاستراتيجية", E(A["why_strategy"])]])}
<h3>تطبيق TPACK في المسار</h3>{table(["العنصر", "التطبيق"], [[k, E(v)] for k, v in Pp["tpack"].items()])}
<div class="box"><h3>👩‍🏫 دور المعلم</h3>{ul(A["teacher"])}</div>'''
    stu = f'''<p>{say(PSAY[key])}</p>
<h3>خطوات التنفيذ</h3>{ul(A["steps"], "ol")}
<div class="box"><h3>👦 دوري (التلميذ)</h3>{ul(A["student"])}</div>
<div class="box note"><p><b>إرشاداتي:</b> {E(A["guide"])}</p><p><b>التقدم والانتقال:</b> {E(A["progress"])}</p></div>
{link(web, f"{ic} افتح النشاط الغامر")}
<h2>📝 تقييم المسار (سؤال واحد)</h2>
<div class="assess" data-key="{key}"><p>⏳ إذا لم يظهر السؤال هنا، افتح رابط التقييم:</p></div>
{link(f"assess/{key}.html", "📝 رابط تقييم المسار (بتغذية راجعة فورية)", "btn ghost")}
<div class="nav2"><a href="{F["transitions"]}">🔀 روابط الانتقال</a> <a href="{F["goal"]}">🔍 واجهة الهدف التعليمي ←</a></div>'''
    P(f, Pp["name"], f'{navbar()}<h1>{ic} {E(Pp["name"])}</h1>' + sec("stu", stu) + sec("acad", acad), "stu",
      scripts=("data.js", "assess.js", "speak.js"), props="scripted")

# 14) روابط الانتقال
P(F["transitions"], "روابط الانتقال", f'''
{navbar()}<h1>🔀 روابط الانتقال</h1>
<p>أنهيت مسارك؟ رائع! اختر خطوتك التالية:</p>
{table(["أين أنت؟", "الخطوة التالية", "للمراجعة أو الإثراء"], [
  ["🏖️ أنهيت الساحل وأجبت عن سؤاله", f'<a href="{F["path_mid"]}">⚓ تابع إلى مختبر الهِير</a>', f'<a href="{F["goal"]}">🔍 واجهة الهدف</a>'],
  ["⚓ أنهيت الهِير وأجبت عن سؤاله", f'<a href="{F["goal"]}">🔍 واجهة الهدف</a>', f'<a href="{F["path_low"]}">🏖️ راجع الساحل</a> • <a href="{F["path_high"]}">🐠 الأعماق للإثراء</a>'],
  ["🐠 أنهيت الأعماق وأجبت عن سؤاله", f'<a href="{F["goal"]}">🔍 واجهة الهدف</a>', f'<a href="{F["path_mid"]}">⚓ راجع الهِير</a>'],
  ["🔍 لم أحقق الهدف بعد", f'<a href="{F["final_assess"]}">🧩 خطة الدعم</a>', f'<a href="{F["goal"]}">🛖 أعد جولة الدكان 360°</a>'],
  ["🤿 أريد إعادة الفحص", f'<a href="{F["diagnostic"]}">🤿 فحص الغوّاص</a>', f'<a href="{F["routing"]}">🧭 واجهة التوجيه</a>']])}
<h2>🌐 روابط الأنشطة في موقع الرحلة</h2>
{link("path1/", "🏖️ نشاط الساحل", "btn ghost")}{link("path2/", "⚓ نشاط الهِير", "btn ghost")}{link("path3/", "🐠 نشاط الأعماق", "btn ghost")}{link("goal360/", "🛖 دكان الطوّاش 360°", "btn ghost")}{link("goal/", "🔍 ميزان الطوّاش السحري (WebAR)", "btn ghost")}
<p><a class="btn" href="{F["qr"]}">📱 كل الروابط مع رموز QR</a></p>''', "stu")

# 15) واجهة الهدف
G = GOAL
P(F["goal"], "واجهة الهدف التعليمي", f'''{navbar()}<h1>🔍 واجهة الهدف التعليمي: دكان الطوّاش 360° وميزان الطوّاش السحري</h1>
{sec("stu", f"""<div class="dana">{DANA}<p>جاء الطوّاش بميزانه السحري وقال: «لا تحكم على الأشياء بأحجامها!» هل الأكبر دائمًا هو الأثقل؟ لنكتشف معًا!</p></div>
<p>{say("جاء الطوّاش بميزانه السحري وقال: لا تحكم على الأشياء بأحجامها. هل الأكبر دائمًا هو الأثقل؟ لنكتشف معًا.")}</p>
<div class="goal">{E(OBJECTIVE)}</div>
<h2>🛖 المرحلة 1: «توقّع» في دكان الطوّاش 360° ({G["tour360"]["minutes"]} دقائق)</h2>
<p>{E(G["tour360"]["desc"])}</p>
<p>🖱️ اسحب الشاشة لتنظر حولك • 📱 حرّك جوالك • 🥽 اضغط زر النظارة لوضع الواقع الافتراضي.</p>
{link(G["tour360"]["path"], "🛖 ادخل دكان الطوّاش 360°")}
<h2>📷 المرحلة 2: «لاحظ وقارن» ثم «فسّر» في ميزان الطوّاش السحري</h2>
<p class="center"><a class="btn" href="{F["webar"]}">📷 إلى نشاط الواقع المعزز وإرشاداته ←</a></p>""")}
{sec("acad", f"""<h2>النشاط الغامر: {E(G["title"])}</h2>
{table(["عنصر TPACK", "التطبيق في النشاط"], [["التقنية (TK)", E(G["tech"]) + "<br/>" + E(G["tpack"]["TK"])], ["البيداغوجيا (PK)", E(G["strategy"]) + "<br/>" + E(G["tpack"]["PK"])],
  ["المحتوى (CK)", E(G["tpack"]["CK"])], ["TPK", E(G["tpack"]["TPK"])], ["TCK", E(G["tpack"]["TCK"])], ["PCK", E(G["tpack"]["PCK"])]])}
<div class="box"><h3>👩‍🏫 دور المعلم</h3>{ul(G["teacher"])}</div>""")}''', "stu", scripts=("speak.js",), props="scripted svg")

# 16) نشاط WebAR
P(F["webar"], "نشاط الواقع المعزز", f'''{navbar()}<h1>📷 نشاط الواقع المعزز: ميزان الطوّاش السحري</h1>
<p class="small">قبل هذا النشاط: سجّل توقعاتك في <a href="{F["goal"]}">دكان الطوّاش 360°</a>؛ ستظهر جاهزة بجانب كل مهمة.</p>
<h2>🎬 شاهد كيف يعمل النشاط</h2>
<video controls="controls" width="360" src="../media/goal_demo.mp4">تسجيل شاشة توضيحي للمهمة الأولى (البالون وكرة الحديد).</video>
<p class="small">تسجيل شاشة حقيقي للنشاط على المتصفح، باستخدام كاميرا محاكاة تعرض بطاقتي البالون وكرة الحديد.</p>
<h2>🧰 ماذا أحتاج؟</h2><ul><li>جوال أو جهاز لوحي بكاميرا ومتصفح (Chrome أو Safari).</li><li>بطاقات الأجسام الأربع: مطبوعة أو معروضة على شاشة الحاسوب.</li><li>زميل: أحدكما «حامل البطاقات» والآخر «الباحث» ثم تتبادلان.</li></ul>
<h3>بطاقات الواقع المعزز</h3><p class="cards">{"".join(f'<img src="../images/card_{i+1}.jpg" alt="{E(o[1])}"/>' for i, o in enumerate(AR_OBJECTS))}</p>
{link("markers/", "🃏 بطاقات الواقع المعزز للطباعة أو العرض", "btn ghost")}
<h2>🧭 خطوات التنفيذ (توقّع ← لاحظ ← فسّر)</h2>{ul(G["steps"], "ol")}
<div class="box"><h3>👦 دوري</h3>{ul(G["student"])}</div>
{link("goal/", "📷 افتح نشاط الواقع المعزز WebAR")}
<div class="box note"><h3>🛟 إذا واجهتك مشكلة</h3><ul><li>لم تفتح الكاميرا؟ اسمح للمتصفح باستخدامها، أو افتح الرابط في Chrome/Safari مباشرة (لا من داخل تطبيق آخر).</li>
<li>لا تظهر الأجسام؟ حسّن الإضاءة، وأبعد الجهاز قليلًا حتى تظهر البطاقة كاملة.</li><li>لا توجد كاميرا؟ استخدم «الوضع الاحتياطي» داخل النشاط: تضغط على البطاقة لإظهار القراءات.</li></ul></div>
<p class="center"><a class="btn" href="{F["final_assess"]}">📝 إلى التقييم النهائي ←</a></p>''', "stu")

# 17) التقييم النهائي
cr = G["criterion"]
P(F["final_assess"], "التقييم النهائي", f'''{navbar()}<h1>📝 التقييم النهائي: تقييم الهدف التعليمي</h1>
{sec("stu", f"""<p>سؤال واحد يقيس الهدف: اقرأ الجدول وحلّل البيانات. بعد كل إجابة تظهر لك التغذية الراجعة.</p>
<div class="assess" data-key="goal"><p>⏳ إذا لم يظهر السؤال هنا، افتح رابط التقييم:</p></div>
{link("assess/goal.html", "📝 رابط تقييم الهدف (يحكم على تحقق الهدف ويقترح خطة الدعم)", "btn ghost")}""")}
{sec("acad", f"""<h2>🎯 محك الحكم على تحقق الهدف</h2><p>{E(cr["rule"])}</p>
{table(["المستوى", "الدليل", "الإجراء"], [[E(a), E(b), E(c)] for a, b, c in cr["levels"]])}
<h2>🧩 آلية دعم التلميذ الذي لم يحقق الهدف</h2>{ul(G["support"], "ol")}""")}
<div class="nav2"><a href="{F["transitions"]}">🔀 روابط الانتقال</a> <a href="{F["plan"]}">📄 خطة الدرس ←</a></div>''', "stu",
  scripts=("data.js", "assess.js"), props="scripted")

# 18) خطة الدرس
P(F["plan"], "خطة الدرس", f'''
<h1>📄 خطة الدرس</h1>
<p>أُعدّت خطة الدرس وفق نموذج الكلية المعتمد، وتُسلَّم بصيغتي Word وPDF. فيما يلي ملخصها ورابط الملف الكامل:</p>
{link("lesson-plan.pdf", "📄 خطة الدرس كاملة (PDF)")}{link("lesson-plan.docx", "📝 خطة الدرس (Word)", "btn ghost")}
{table(["العنصر", "المحتوى"], [
  ["المهارات والمعارف السابقة", "<br/>".join(f"{E(c)} {E(n)}" for c, n, _, _ in PRIOR)],
  ["الهدف التعليمي", E(OBJECTIVE)],
  ["الاختبار التشخيصي والتوجيه", "20 سؤالًا × 5 درجات = 100 • أقل من 25 ← الساحل • 25–75 ← الهِير • أكثر من 75 ← الأعماق"],
  ["المسارات (قبل الدرس)", "مرتبطة بالتشخيص وتعالج المهارات السابقة؛ لا أهداف مستقلة لها."],
  ["المسار المنخفض", E(PATHS["low"]["activity"]["title"]) + " — " + E(PATHS["low"]["activity"]["strategy"])],
  ["المسار المتوسط", E(PATHS["mid"]["activity"]["title"]) + " — " + E(PATHS["mid"]["activity"]["strategy"])],
  ["المسار المرتفع", E(PATHS["high"]["activity"]["title"]) + " — " + E(PATHS["high"]["activity"]["strategy"])],
  ["التقييم الخاص بكل مسار", "سؤال اختيار من متعدد واحد لكل مسار بتغذية راجعة مفصلة لكل بديل وتلميح بعد محاولتين ورابط مراجعة."],
  ["نشاط الهدف", E(G["title"]) + " — " + E(G["strategy"])],
  ["تقييم الهدف ومحكه", E(cr["rule"])],
  ["التغذية الراجعة وآلية الدعم", "تغذية راجعة فورية تفسيرية لكل بديل ولكل مقارنة؛ ودعم علاجي: إعادة جولة الدكان 360° ومقارنة التوقعات بالقراءات، وإعادة مهام الواقع المعزز، ومحطات الهِير للأعداد والتدريج، وركن الأدوات الحقيقية، ودعم الأقران، وإعادة التقييم بسؤال مكافئ."],
  ["TPACK", "للاختبار التشخيصي ولكل مسار وللهدف جدول TPACK في صفحته، وتفصيل التكامل في القسم الأخير من الخطة."]])}''', "acad")

# 19) المراجع
P(F["refs"], "المصادر والمراجع",
  "<h1>📚 المصادر والمراجع (APA 7)</h1><ol class='refs'>" + "".join(f"<li>{E(r)}</li>" for r in REFERENCES) + "</ol>", "acad")

# 20) ملحق: جميع الروابط ورموز QR
import qr_links
QR = qr_links.make(BASE)
_qr_cells = [f'<td class="qr"><img src="../images/qr_{i+1:02d}.png" alt="رمز QR: {E(t)}"/><p class="qt">{ic} {E(t)}</p><p class="url" dir="ltr"><a href="{E(u)}">{E(u)}</a></p></td>' for i, (u, ic, t, _f) in enumerate(QR)]
if len(_qr_cells) % 2: _qr_cells.append('<td class="qr"></td>')
P(F["qr"], "جميع روابط الدرس ورموز QR", f'''
<h1>📱 جميع روابط الدرس ورموز QR</h1>
<p>وجّه كاميرا الجوال أو الجهاز اللوحي إلى الرمز لفتح النشاط مباشرة، أو اضغط الرابط تحته. الروابط كلها مجانية ولا تحتاج إلى تسجيل دخول.</p>
<table class="qrt"><tbody>{"".join("<tr>" + _qr_cells[j] + _qr_cells[j+1] + "</tr>" for j in range(0, len(_qr_cells), 2))}</tbody></table>
<div class="nav2"><a href="{F["toc"]}">📑 الفهرس</a> <a href="{F["transitions"]}">🔀 روابط الانتقال</a></div>''', "")

TOC = [(f, t) for f, t, k in TOC]

# ---------------- الملفات المساعدة ----------------
CSS = """@font-face{font-family:"Baloo Bhaijaan 2";src:url("../fonts/baloo-bhaijaan2.woff2")}
@font-face{font-family:"Tajawal";src:url("../fonts/tajawal-400.woff2");font-weight:normal}
@font-face{font-family:"Tajawal";src:url("../fonts/tajawal-700.woff2");font-weight:bold}
body{font-family:"Tajawal",serif;color:#16324A;background:#FFFBF2;line-height:1.75;margin:0 3%;font-size:1em}
h1,h2,h3{font-family:"Baloo Bhaijaan 2","Tajawal",sans-serif;line-height:1.35}
h1{color:#0B3C5D;font-size:1.6em;border-bottom:4px solid #4FB3BF;padding-bottom:.2em}
h2{color:#1D7A8C;font-size:1.3em}h3{color:#0B3C5D;font-size:1.1em}
table{width:100%;border-collapse:collapse;margin:.6em 0;font-size:.9em}
table.qrt td.qr{width:50%;text-align:center;vertical-align:top;padding:.6em;border:1px solid #cfe7ea;background:#fff}
td.qr img{width:150px;max-width:90%;height:auto}
td.qr .qt{font-weight:bold;margin:.3em 0 .1em}
td.qr .url{font-size:.7em;word-break:break-all;margin:0}
th{background:#1D7A8C;color:#fff;padding:.4em;border:1px solid #cfe7ea}
td{border:1px solid #cfe7ea;padding:.4em;vertical-align:top}
tr:nth-child(even) td{background:#f2fafb}
.box{background:#fff;border:2px solid #E6F6F7;border-radius:1em;padding:.6em 1em;margin:.8em 0}
.box.sand{background:#F4E4C1}.box.note{background:#FFF6DB;border-color:#E8B53A}
.goal{background:#0B3C5D;color:#fff;border-radius:1em;padding:.8em 1em;font-weight:bold;font-size:1.05em}
.center{text-align:center}.sub{color:#1D7A8C;font-weight:bold}
.cover{text-align:center;margin:0}.cover img{max-width:100%;max-height:95vh}
.btn{display:inline-block;background:#1D7A8C;color:#fff!important;text-decoration:none;border-radius:2em;padding:.5em 1.2em;font-weight:bold;margin:.2em 0}
.btn.ghost{background:#fff;color:#1D7A8C!important;border:2px solid #4FB3BF}
.lnk{margin:.6em 0}.url{font-size:.75em;color:#47657a;word-break:break-all}
.nav,.nav2{background:#E6F6F7;border-radius:1em;padding:.4em .6em;margin:.6em 0;font-size:.9em}
.nav a,.nav2 a{display:inline-block;margin:.15em .3em;text-decoration:none;color:#0B3C5D;font-weight:bold}
.two{display:block}
.chip{display:inline-block;background:#E6F6F7;border-radius:1em;padding:.1em .7em;margin:.15em;font-weight:bold}
.sw{display:inline-block;width:1em;height:1em;border-radius:.2em;vertical-align:middle;border:1px solid #999}
.dana{display:block;overflow:hidden}.dana svg{width:90px;height:90px;float:right;margin-left:.6em}
.steps li{margin:.3em 0}.small{font-size:.85em;color:#47657a}
.cards img{width:22%;margin:1%;border-radius:.5em}
figure{margin:.6em 0;text-align:center}figure img{max-width:100%;border:1px solid #ccc}
.opt{display:block;width:100%;text-align:right;font:inherit;background:#fff;border:2px solid #cfe7ea;border-radius:.8em;padding:.5em .8em;margin:.3em 0;cursor:pointer;color:#16324A}
.opt.sel{border-color:#1D7A8C;background:#E6F6F7}.opt.right{border-color:#2E9E6A;background:#E3F6EC}.opt.wrong{border-color:#D9534F;background:#FDECEA}
.fb{border-radius:.8em;padding:.5em .8em;margin-top:.5em;font-weight:bold}
.fb.ok{background:#E3F6EC;color:#1d6b47}.fb.no{background:#FDECEA;color:#8c2b28}.fb.hint{background:#FFF6DB;color:#6b4d00}
.qbtn{font:inherit;font-weight:bold;background:#1D7A8C;color:#fff;border:none;border-radius:2em;padding:.5em 1.3em;margin:.3em;cursor:pointer}
.qbtn[disabled]{opacity:.4}
.prog{height:.6em;background:#E6F6F7;border-radius:1em;overflow:hidden}.prog span{display:block;height:100%;background:#1D7A8C}
ol.toc li{margin:.35em 0;font-size:1.05em}ol.toc a{color:#0B3C5D;text-decoration:none;font-weight:bold}
.refs li{margin:.4em 0;font-size:.9em}
.banner{margin:.4em 0 .8em;padding:.35em .9em;border-radius:.6em;font-weight:bold;font-size:.9em}
.banner.acad{background:#16324A;color:#fff}.banner.stu{background:#FF7A59;color:#fff}
body.acad{background:#F4F6F8}body.acad h1{color:#16324A;border-bottom-color:#8A5A3B}
.sec{border-radius:1em;padding:.4em .9em;margin:1em 0}
.sec.acad{background:#F4F6F8;border-right:6px solid #16324A}.sec.stu{background:#FFFBF2;border-right:6px solid #FF7A59}
.sec .tag{font-weight:bold;font-size:.85em;margin:.2em 0;color:#47657a}
.say{font:inherit;font-weight:bold;background:#E8B53A;color:#16324A;border:none;border-radius:2em;padding:.3em 1em;cursor:pointer}
.route{border-radius:1em;padding:.4em 1em;margin:.7em 0;color:#16324A}
.route.low{background:#F4E4C1}.route.mid{background:#E6F6F7}.route.high{background:#d5e6f3}
ol.toc .k{font-size:.85em}
video{max-width:100%;border-radius:.8em;background:#0B3C5D}
"""

QUIZ_JS = r"""(function(){
var D=window.BOOK_DATA, box=document.getElementById('quiz'); if(!box||!D) return;
var Q=D.questions, i=0, ans=[], L='أبجد';
function el(t,c,h){var e=document.createElement(t); if(c) e.className=c; if(h!=null) e.innerHTML=h; return e;}
function show(){
  box.innerHTML=''; var q=Q[i];
  var pr=el('div','prog'); var s=el('span'); s.style.width=(i/Q.length*100)+'%'; pr.appendChild(s); box.appendChild(pr);
  box.appendChild(el('p','small','السؤال '+(i+1)+' من '+Q.length+' — المستوى: '+q.diff));
  box.appendChild(el('h3',null,q.stem));
  if(q.img){ box.appendChild(el('div','center',q.img)); }
  q.options.forEach(function(o,k){ var b=el('button','opt'+(ans[i]===k?' sel':''),L[k]+') '+o); b.type='button';
    b.onclick=function(){ans[i]=k; show();}; box.appendChild(b); });
  var nav=el('p','center'); var pv=el('button','qbtn','→ السابق'); pv.disabled=(i===0); pv.onclick=function(){i--;show();};
  var nx=el('button','qbtn',i===Q.length-1?'أنهِ الفحص ✔':'التالي ←'); nx.disabled=(ans[i]==null);
  nx.onclick=function(){ if(i<Q.length-1){i++;show();} else finish(); };
  nav.appendChild(pv); nav.appendChild(nx); box.appendChild(nav);
}
function finish(){
  var sc=0, weak={}; Q.forEach(function(q,k){ if(ans[k]===q.correct) sc+=q.points; else weak[q.skill]=1; });
  var r= sc<25?['🏖️ المسار الأول: الساحل','11_path_low.xhtml','أقل من 25 درجة'] : (sc<=75?['⚓ المسار الثاني: الهِير','12_path_mid.xhtml','من 25 إلى 75 درجة'] : ['🐠 المسار الثالث: الأعماق','13_path_high.xhtml','أكثر من 75 درجة']);
  var w=Object.keys(weak).sort();
  box.innerHTML='<h2 class="center">درجتك: '+sc+' من 100</h2><p class="center">مسارك المقترح ('+r[2]+'):</p><p class="center"><a class="btn" href="'+r[1]+'">'+r[0]+' ←</a></p>'+
   (w.length?'<p class="small">المهارات الفرعية التي تحتاج إلى تعزيز: '+w.map(function(s){return s+' '+D.skills[s];}).join('، ')+'</p>':'<p class="small">🌟 أتقنت جميع المهارات السابقة!</p>')+
   '<p class="center"><button class="qbtn" type="button" id="qa">🔁 إعادة الفحص</button></p>';
  document.getElementById('qa').onclick=function(){ans=[];i=0;show();};
}
box.innerHTML='<p>20 سؤالًا • 5 درجات لكل سؤال • اختر إجابة واحدة.</p>'; var st=el('button','qbtn','ابدأ الفحص 🤿'); st.type='button'; st.onclick=show; box.appendChild(st);
})();"""

ASSESS_JS = r"""(function(){
var D=window.BOOK_DATA; if(!D) return;
var boxes=document.querySelectorAll('.assess');
for(var n=0;n<boxes.length;n++)(function(box){
  var q=D.assess[box.getAttribute('data-key')]; if(!q) return; var tries=0, done=false;
  box.innerHTML='<div class="box"><h3>'+q.stem+'</h3>'+(q.img||'')+'<div class="os"></div><div class="fbx"></div></div>';
  var os=box.querySelector('.os'), fb=box.querySelector('.fbx');
  q.options.forEach(function(o){ var b=document.createElement('button'); b.type='button'; b.className='opt'; b.innerHTML=o.t;
    b.onclick=function(){ if(done||b.disabled) return; tries++;
      if(o.ok){ done=true; b.className='opt right'; fb.innerHTML='<div class="fb ok">✔ أحسنت! '+o.fb+'<br/>'+(tries===1?'🌟 من المحاولة الأولى.':'💪 وصلت للإجابة بعد '+tries+' محاولات — راجع سبب خطأ البدائل السابقة.')+'</div>'; }
      else { b.className='opt wrong'; b.disabled=true; fb.innerHTML='<div class="fb '+(tries>=2?'hint':'no')+'">✖ '+o.fb+(tries>=2?'<br/>💡 تلميح: '+q.hint+'<br/>📖 يمكنك مراجعة النشاط من الرابط في هذه الصفحة.':'<br/>حاول مرة أخرى.')+'</div>'; }
    }; os.appendChild(b); });
})(boxes[n]);
})();"""

SPEAK_JS = r"""(function(){
var bs=document.querySelectorAll('.say');
for(var i=0;i<bs.length;i++)(function(b){
  if(!('speechSynthesis' in window)){ b.style.display='none'; return; }
  b.onclick=function(){ try{ speechSynthesis.cancel(); var u=new SpeechSynthesisUtterance(b.getAttribute('data-say')); u.lang='ar-SA'; u.rate=.9;
    var v=speechSynthesis.getVoices().filter(function(x){return /^ar/.test(x.lang);})[0]; if(v) u.voice=v; speechSynthesis.speak(u);}catch(e){} };
})(bs[i]);
})();"""

def build():
    tmp = os.path.join(OUT, "_epub"); shutil.rmtree(tmp, ignore_errors=True)
    for d in ["META-INF", "OEBPS/text", "OEBPS/css", "OEBPS/js", "OEBPS/fonts", "OEBPS/images", "OEBPS/media"]: os.makedirs(os.path.join(tmp, d))
    W = lambda p, s: open(os.path.join(tmp, p), "w", encoding="utf-8").write(s)
    W("mimetype", "application/epub+zip")
    W("META-INF/container.xml", '<?xml version="1.0" encoding="UTF-8"?><container version="1.0" xmlns="urn:oasis:names:tc:opendocument:xmlns:container"><rootfiles><rootfile full-path="OEBPS/content.opf" media-type="application/oebps-package+xml"/></rootfiles></container>')
    for f, t, x, pr in pages: W("OEBPS/text/" + f, x)
    W("OEBPS/css/book.css", CSS)
    # بيانات الكتاب
    asmt = {}
    for k in ["low", "mid", "high", "goal"]:
        a = GOAL["assess"] if k == "goal" else PATHS[k]["assess"]
        img = a.get("img") or ""
        if a.get("table"): img = '<table class="t"><tr><th>الجسم</th><th>الكتلة</th><th>الحجم</th></tr>' + "".join(f"<tr><td>{x}</td><td>{y}</td><td>{z}</td></tr>" for x, y, z in a["table"]) + "</table>"
        order = {"low": [1, 0, 3, 2], "mid": [2, 1, 0, 3], "high": [1, 2, 0, 3], "goal": [1, 3, 0, 2]}[k]
        asmt[k] = dict(stem=a["stem"], img=img, hint=a["hint"], options=[dict(t=a["options"][i][0], ok=a["options"][i][1], fb=a["options"][i][2]) for i in order])
    skills = {sk: txt for _, _, _, subs in PRIOR for sk, txt in subs}
    # بعض القارئات (ومنها عارض Calibre) تقرأ ملفات JS بترميز غربي لا UTF-8، فتتشوّه الحروف العربية فيها؛
    # لذا تُكتب كل الحروف غير اللاتينية داخل ملفات JS برموز \uXXXX فتُقرأ صحيحة بأي ترميز.
    def jsa(t):
        out = []
        for c in t:
            o = ord(c)
            if o < 128: out.append(c)
            elif o < 0x10000: out.append("\\u%04x" % o)
            else: o -= 0x10000; out.append("\\u%04x\\u%04x" % (0xD800 + (o >> 10), 0xDC00 + (o & 0x3FF)))
        return "".join(out)
    W("OEBPS/js/data.js", jsa("window.BOOK_DATA=" + json.dumps(dict(questions=diagnostic(), skills=skills, assess=asmt), ensure_ascii=False) + ";"))
    W("OEBPS/js/quiz.js", jsa(QUIZ_JS)); W("OEBPS/js/assess.js", jsa(ASSESS_JS)); W("OEBPS/js/speak.js", jsa(SPEAK_JS))
    shutil.copy(os.path.join(ROOT, "site/assets/media/goal_demo.mp4"), os.path.join(tmp, "OEBPS/media/goal_demo.mp4"))
    for fn in ["baloo-bhaijaan2.woff2", "tajawal-400.woff2", "tajawal-700.woff2"]:
        shutil.copy(os.path.join(ROOT, "site/assets/fonts", fn), os.path.join(tmp, "OEBPS/fonts", fn))
    shutil.copy(os.path.join(ROOT, "assets_build/cover.png"), os.path.join(tmp, "OEBPS/images/cover.png"))
    from PIL import Image
    for i, (oid, *_r) in enumerate(AR_OBJECTS):
        im = Image.open(os.path.join(ROOT, f"site/markers/cards/{i+1}_{oid}.png")).convert("RGB"); im.thumbnail((300, 420))
        im.save(os.path.join(tmp, f"OEBPS/images/card_{i+1}.jpg"), quality=82)
    for i, p in enumerate(book_imgs):
        im = Image.open(p).convert("RGB"); im.thumbnail((1200, 1600))
        im.save(os.path.join(tmp, f"OEBPS/images/book_{i+1}{os.path.splitext(p)[1]}"), quality=85)
    for i, (_u, _ic, _t, f) in enumerate(QR): shutil.copy(f, os.path.join(tmp, f"OEBPS/images/qr_{i+1:02d}.png"))
    # OPF
    uid = "urn:uuid:" + str(uuid.uuid5(uuid.NAMESPACE_URL, "dana-matter-tcit419-" + STUDENT["id"]))
    now = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    man, spine = [], []
    for k, (f, t, x, pr) in enumerate(pages):
        idn = f"p{k+1}"; man.append(f'<item id="{idn}" href="text/{f}" media-type="application/xhtml+xml"{(" properties=" + chr(34) + pr + chr(34)) if pr else ""}/>'); spine.append(f'<itemref idref="{idn}"/>')
    def add(path, mt, idn, props=""):
        man.append(f'<item id="{idn}" href="{path}" media-type="{mt}"{(" properties=" + chr(34) + props + chr(34)) if props else ""}/>')
    add("nav.xhtml", "application/xhtml+xml", "nav", "nav"); add("toc.ncx", "application/x-dtbncx+xml", "ncx")
    add("css/book.css", "text/css", "css")
    add("media/goal_demo.mp4", "video/mp4", "vid1")
    for j in ["data", "quiz", "assess", "speak"]: add(f"js/{j}.js", "application/javascript", "js_" + j)
    for j, fn in enumerate(["baloo-bhaijaan2.woff2", "tajawal-400.woff2", "tajawal-700.woff2"]): add("fonts/" + fn, "font/woff2", f"f{j}")
    add("images/cover.png", "image/png", "cover", "cover-image")
    for i in range(len(AR_OBJECTS)): add(f"images/card_{i+1}.jpg", "image/jpeg", f"card{i+1}")
    for i, p in enumerate(book_imgs):
        ext = os.path.splitext(p)[1]; add(f"images/book_{i+1}{ext}", "image/png" if ext == ".png" else "image/jpeg", f"book{i+1}")
    for i in range(len(QR)): add(f"images/qr_{i+1:02d}.png", "image/png", f"qr{i+1}")
    W("OEBPS/content.opf", f'''<?xml version="1.0" encoding="UTF-8"?>
<package xmlns="http://www.idpf.org/2007/opf" version="3.0" unique-identifier="bookid" xml:lang="ar" dir="rtl">
<metadata xmlns:dc="http://purl.org/dc/elements/1.1/">
<dc:identifier id="bookid">{uid}</dc:identifier><dc:title>دانة وبحر المادة — المادة وقياسها</dc:title>
<dc:creator>{E(STUDENT["name"])}</dc:creator><dc:language>ar</dc:language><dc:publisher>كلية محمد جابر الأنصاري للمعلمين</dc:publisher>
<dc:date>2026-12-18</dc:date><dc:subject>العلوم، الصف الثالث، المادة، الكتلة، الحجم، الواقع المعزز، TCIT419</dc:subject>
<meta property="dcterms:modified">{now}</meta><meta name="cover" content="cover"/></metadata>
<manifest>{"".join(man)}</manifest>
<spine toc="ncx" page-progression-direction="rtl">{"".join(spine)}</spine></package>''')
    W("OEBPS/nav.xhtml", '<?xml version="1.0" encoding="UTF-8"?><!DOCTYPE html><html xmlns="http://www.w3.org/1999/xhtml" xmlns:epub="http://www.idpf.org/2007/ops" xml:lang="ar" lang="ar" dir="rtl"><head><meta charset="UTF-8"/><title>الفهرس</title></head><body><nav epub:type="toc" id="toc"><h1>الفهرس</h1><ol>' +
      "".join(f'<li><a href="text/{f}">{E(t)}</a></li>' for f, t in TOC) + '</ol></nav></body></html>')
    W("OEBPS/toc.ncx", f'<?xml version="1.0" encoding="UTF-8"?><ncx xmlns="http://www.daisy.org/z3986/2005/ncx/" version="2005-1"><head><meta name="dtb:uid" content="{uid}"/></head><docTitle><text>دانة وبحر المادة</text></docTitle><navMap>' +
      "".join(f'<navPoint id="n{k}" playOrder="{k+1}"><navLabel><text>{E(t)}</text></navLabel><content src="text/{f}"/></navPoint>' for k, (f, t) in enumerate(TOC)) + '</navMap></ncx>')
    name = os.path.join(OUT, "Dana_Matter_TCIT419_Ismail_Alqashar" + ("_DRAFT" if DRAFT else "") + ".epub")
    with zipfile.ZipFile(name, "w") as z:
        z.write(os.path.join(tmp, "mimetype"), "mimetype", compress_type=zipfile.ZIP_STORED)
        for dp, dn, fns in os.walk(tmp):
            for fn in fns:
                full = os.path.join(dp, fn); rel = os.path.relpath(full, tmp)
                if rel != "mimetype": z.write(full, rel, compress_type=zipfile.ZIP_DEFLATED)
    print("EPUB:", name, round(os.path.getsize(name) / 1024), "KB", "(DRAFT links)" if DRAFT else "")
    return name

if __name__ == "__main__":
    build()
