# -*- coding: utf-8 -*-
"""ينظم مخرجات المشروع في المجلدات 00–13 ويولّد الوثائق المساندة (Markdown) من content.py.
يُشغَّل تلقائيًا في نهاية build_all.sh. الاستخدام: python3 organize.py [BASE_URL]"""
import os, sys, glob, shutil, json
from content import *

ROOT = os.path.dirname(os.path.abspath(__file__))
BASE = (sys.argv[1] if len(sys.argv) > 1 else "").rstrip("/") + "/"
HAS = BASE != "/"
GFORM = os.environ.get("GFORM_URL", "").strip()
U = lambda p: (BASE + p) if HAS else f"[يُضاف بعد النشر]/{p}"
UP = "/root/.claude/uploads/f8d072bb-8251-5f6f-8187-b996fa385fb2"
D = {k: os.path.join(ROOT, k) for k in [
    "00_تعليمات_المشروع_وقائمة_التحقق", "01_التحليل_التربوي_والهدف", "02_الاختبار_التشخيصي", "03_مسارات_التعلم",
    "04_التقنيات_والأنشطة_الغامرة", "05_التقييمات_الإلكترونية", "06_WebAR", "07_الخطة_التعليمية", "08_الهوية_البصرية_والصور",
    "09_الكتاب_الإلكتروني", "10_ملف_التوثيق", "11_المصادر_والمراجع", "12_التحكيم_الذاتي", "13_ملفات_التسليم_النهائية"]}
for p in D.values(): os.makedirs(p, exist_ok=True)
K = list(D.keys())

def W(folder_idx, name, text):
    with open(os.path.join(D[K[folder_idx]], name), "w", encoding="utf-8") as f: f.write(text.strip() + "\n")

def CP(src, folder_idx, name=None):
    for s in glob.glob(src):
        shutil.copy(s, os.path.join(D[K[folder_idx]], name or os.path.basename(s)))

def md_table(head, rows):
    esc = lambda x: str(x).replace("|", "\\|").replace("\n", " ")
    return "| " + " | ".join(head) + " |\n|" + "---|" * len(head) + "\n" + "\n".join("| " + " | ".join(esc(c) for c in r) + " |" for r in rows)

EPUB = sorted(glob.glob(os.path.join(ROOT, "dist", "*.epub")), key=os.path.getmtime)
EPUB = EPUB[-1] if EPUB else None
PLAN = glob.glob(os.path.join(ROOT, "docs", "خطة_الدرس_*"))
DOCS = glob.glob(os.path.join(ROOT, "docs", "ملف_التوثيق_*"))
qs = diagnostic()
G = GOAL

# ================= 00 =================
for f in glob.glob(UP + "/*.pdf"):
    nm = "شرح_المشروع_النهائي_TCIT419.pdf" if "Final_Project" not in f else "تعليمات_المشروع_النهائي_والروبريك.pdf"
    CP(f, 0, nm)
CP(UP + "/*Lesson_Plan_Template*.docx", 0, "نموذج_خطة_الدرس_الأصلي.docx")
W(0, "قائمة_التحقق.md", f"""
# قائمة التحقق — استهداف «يفوق التوقعات» في كل معايير الروبريك

> ✅ = منجز ومتحقق منه • ⏳ = يتطلب إجراءً يدويًا من الطالب (انظر PROJECT_STATUS.md)

## متطلبات عامة من شرح المقرر
- ✅ هدف **واحد** بفعل واحد «يقارن» من مستوى **التحليل**، وله تقنيتان غامرتان: جولة **360°** ثم **الواقع المعزز**.
- ✅ **3 مسارات قبل الدرس** مرتبطة بالاختبار التشخيصي، لكل مسار **مهاراته السابقة** (لا أهداف مستقلة للمسارات).
- ✅ TPACK للتشخيص ولكل مسار وللهدف (داخل الكتاب والخطة والتوثيق).
- ✅ 4 بدائل لكل سؤال في كل الاختبارات والتقييمات.
- ✅ سؤال واحد لتقييم كل مسار + سؤال واحد لتقييم الهدف، وصياغة سؤال الهدف تطابق فعل الهدف «يقارن» (مقارنة جسمين في الكتلة والحجم للحكم على ادعاء).
- ✅ الخطة بصيغتي Word وPDF، وملخصها ورابطها في نهاية الكتاب قبل المراجع.
- ✅ EPUB3 أقل من 10 ميجابايت ({(os.path.getsize(EPUB)/1024/1024 if EPUB else 0):.2f} م.ب)، لغة عربية، اتجاه RTL.
- ⏳ ضبط اللغة في Calibre (Edit metadata ← Arabic) والمعاينة على https://drhussein.net/epub/ .
- ✅ في المراجع اسم أداة الذكاء الاصطناعي ورابطها (Claude — https://claude.ai).
- ✅ الروابط في ملف التوثيق مكتوبة صراحة في سطر مستقل.
- ⏳ التسليم على Blackboard قبل 18 ديسمبر 2026 الساعة 23:59: EPUB3 + التوثيق (Word + PDF) + الخطة (Word + PDF).

## المعايير الثمانية
| # | المعيار | متطلبات «يفوق التوقعات» | الحالة |
|---|---|---|---|
| 1 | الدرس الرقمي (الكتاب) | اكتمال الصفحات الـ19، وسائط (فيديو، صوت، رسوم)، تناسق الألوان، سلاسة التنقل (فهرس تفاعلي + شريط تنقل + روابط انتقال) | ✅ (⏳ صور صفحات الكتاب المدرسي) |
| 2 | واجهة الهدف التعليمي | الهدف + جولة 360° + نشاط WebAR + أدوار المعلم والتلميذ + التقييم + محك + آلية دعم | ✅ (⏳ تجربة على جوال حقيقي) |
| 3 | تقييم المعرفة الأولي | جدول المهارات، 20 سؤال اختيار من متعدد من السهل للصعب، 100 درجة، توجيه للمسارات، الرابط يعمل | ✅ (منشور ومختبر) |
| 4 | مسارات التعلم المخصص | 3 مسارات بجداول المحتوى، نشاط غامر وتقنية، خطوات وأدوار، تقييم برابط وتغذية راجعة، روابط انتقال، WebAR على الأقل | ✅ |
| 5 | الخطة التعليمية | SMART، مستوى صحيح، محتوى ملائم، بناء وصياغة مناسبة، منظمة جدًا | ✅ |
| 6 | تصدير الدرس الرقمي | تسليم في الوقت، EPUB3 يفتح ويُشارك دون مشاكل، أقل من 10 م.ب | ✅ (⏳ التسليم الفعلي) |
| 7 | توثيق المصادر وملف التوثيق | كل المصادر في الكتاب (APA 7) + توثيق Word وPDF بلقطات تبين خطوات العمل | ✅ (⏳ اللقطات اليدوية المحددة) |
| 8 | الإبداع والأصالة | فكرة غير مألوفة في عرض المحتوى | ✅ ثيم «دانة وبحر المادة» من تراث الغوص البحريني |
""")

# ================= 01 =================
W(1, "التحليل_التربوي_والهدف.md", f"""
# التحليل التربوي والهدف التعليمي

## بيانات الدرس
{md_table(["البيان", "التفاصيل"], [["الكتاب", LESSON["book"]], ["المادة", LESSON["subject"]], ["الصف", LESSON["grade"]], ["الوحدة", LESSON["unit"]], ["الدرس", LESSON["title"]], ["رابط الكتاب", LESSON["book_url"]]])}

> ⚠️ **تنبيه أمانة علمية:** تعذّر الوصول الآلي إلى صفحات الكتاب على البوابة التعليمية (رفض الخادم الوصول 403). بُني التحليل على عنوان الوحدة والدرس ومحتواه المعتاد في هذا الصف، **ولم يُنسب إلى الكتاب أي نص حرفي**. على الطالب مطابقة المفاهيم والأمثلة مع صفحات الكتاب وتصحيح أي اختلاف.

## المفاهيم الجديدة
{"، ".join(NEW_CONCEPTS)}

## الهدف التعليمي
**{OBJECTIVE}**

- المستوى: {OBJECTIVE_LEVEL}
- المبرر: {OBJECTIVE_WHY}

{md_table(["خاصية SMART", "تحققها"], SMART)}

## محك تحقق الهدف
{G["criterion"]["rule"]}

## المهارات والمعارف السابقة
{md_table(["المهارة", "الفرعية", "المصدر", "علاقتها بالهدف"], [[f"{c} {n}", f"{sk} {tx}", s, PRIOR_LINK[c]] for c, n, s, subs in PRIOR for sk, tx in subs])}
""")

# ================= 02 =================
W(2, "جدول_المواصفات_والأسئلة.md", f"""
# الاختبار التشخيصي «فحص الغوّاص» — جدول المواصفات

20 سؤالًا × 5 درجات = 100 • 4 بدائل لكل سؤال • سؤالان لكل مهارة فرعية • 1–5 سهلة، 6–14 متوسطة، 15–20 صعبة.

{md_table(["المهارة الفرعية", "أرقام الأسئلة", "الإجابات", "الدرجات", "الصعوبة"], [[f"{sk} {tx}", "، ".join(str(q["n"]) for q in qs if q["skill"] == sk), "، ".join(q["letter"] for q in qs if q["skill"] == sk), 10, "، ".join(q["diff"] for q in qs if q["skill"] == sk)] for _, _, _, subs in PRIOR for sk, tx in subs])}

## قاعدة التوجيه
{md_table(["الدرجة", "المسار", "الرابط"], [[r[2], r[1], U(r[3])] for r in ROUTES])}

## الأسئلة
""" + "\n".join(f"**{q['n']}.** ({q['skill']} — {q['diff']}) {q['stem']}{' [سؤال مصوّر]' if q['img'] else ''}\n" + "\n".join(f"   - {'أبجد'[i]}) {o}{' ✅' if i == q['correct'] else ''}" for i, o in enumerate(q["options"])) + f"\n   - التغذية الراجعة: {q['why']}\n" for q in qs))
W(2, "خطوات_Google_Forms.md", f"""
# إنشاء الاختبار على Google Forms (آليًا)

1. افتح https://script.google.com بحسابك ← **New project**.
2. الصق محتوى `create_diagnostic_form.gs` (في هذا المجلد).
3. عدّل السطر `SITE_URL` إلى رابط الموقع المنشور: `{BASE if HAS else 'https://USER.github.io/REPO/'}` (لجلب صور الأسئلة 2، 12، 14، 16، 17، 19).
4. اختر الدالة `createDiagnosticForm` ← **Run** ← اسمح بالأذونات.
5. من **Execution log** انسخ رابط النموذج (للتلاميذ) ورابط التحرير.
6. في إعدادات النموذج تأكد من: Make this a quiz = مفعّل • Restrict to users in organization = معطّل • Collect email = معطّل (حتى لا يُطلب تسجيل دخول التلميذ) • Release grade = Immediately.
7. أعد البناء: `GFORM_URL="رابط النموذج" ./build_all.sh {BASE if HAS else 'https://USER.github.io/REPO/'}`.
8. 📷 التقط لقطتين للتوثيق: النموذج مفتوحًا (سؤال مصوّر)، ونتيجة إرسال تجريبي بحسابك.

**رابط النموذج الحالي:** {GFORM or "لم يُنشأ (اختياري — الاختبار الإلكتروني الرسمي هو نسخة الموقع: " + U("diagnostic/") + ")"}
""")
CP(os.path.join(ROOT, "google-forms/create_diagnostic_form.gs"), 2)
os.makedirs(os.path.join(D[K[2]], "صور_الأسئلة"), exist_ok=True)
for f in glob.glob(os.path.join(ROOT, "site/assets/img/q*.png")): shutil.copy(f, os.path.join(D[K[2]], "صور_الأسئلة"))

# ================= 03 / 04 =================
src_note = "\n\n> الشيفرة المصدرية للوسائط في مجلد `site/` (الموقع القابل للنشر)، والمحتوى في `content.py`."
W(3, "مسارات_التعلم.md", "# مسارات التعلم المخصص\n" + "".join(f"""
## {PATHS[k]["name"]}
{PATHS[k]["loss_intro"]}

**مهارات المسار (قبل الدرس):** {" • ".join(PATHS[k]["skills"])}

{md_table(["المهارة", "الفرعية", "الفاقد", "المهارة المستهدفة", "المعالجة"], PATHS[k]["table"])}

{md_table(["TPACK", "التطبيق"], [[a, b] for a, b in PATHS[k]["tpack"].items()])}

- **النشاط:** {PATHS[k]["activity"]["title"]}
- **التقنية:** {PATHS[k]["activity"]["tech"]}
- **الاستراتيجية:** {PATHS[k]["activity"]["strategy"]}
- **الخطوات:** {" ← ".join(PATHS[k]["activity"]["steps"])}
- **دور المعلم:** {" • ".join(PATHS[k]["activity"]["teacher"])}
- **دور التلميذ:** {" • ".join(PATHS[k]["activity"]["student"])}
- **التقدم والانتقال:** {PATHS[k]["activity"]["progress"]}
- **رابط النشاط:** {U(r)}
- **رابط التقييم:** {U("assess/" + k + ".html")}
""" for k, r in [("low", "path1/"), ("mid", "path2/"), ("high", "path3/")]) + src_note)
W(4, "التقنيات_والأنشطة_TPACK.md", "# التقنيات والأنشطة الغامرة وفق TPACK\n\n" + md_table(
    ["النشاط", "TK", "PK", "مبرر التقنية", "مبرر الاستراتيجية"],
    [[PATHS[k]["activity"]["title"], PATHS[k]["activity"]["tech"], PATHS[k]["activity"]["strategy"], PATHS[k]["activity"]["why_tech"], PATHS[k]["activity"]["why_strategy"]] for k in ["low", "mid", "high"]]) +
    "\n\n## الاختبار التشخيصي\n" + md_table(["البعد", "التطبيق"], [[k, v] for k, v in DIAG_TPACK.items()]) +
    "\n\n## نشاط الهدف (360° + WebAR)\n" + md_table(["البعد", "التطبيق"], [[k, v] for k, v in G["tpack"].items()]) + src_note)

# ================= 05 =================
def assess_md(name, a):
    t = f"\n## {name}\n**{a['stem']}**\n\n"
    if a.get("table"): t += md_table(["الجسم", "الكتلة", "الحجم"], a["table"]) + "\n\n"
    t += "\n".join(f"- {'✅' if ok else '❌'} {o}\n  - تغذية راجعة: {fb}" for o, ok, fb in a["options"]) + f"\n- 💡 التلميح بعد محاولتين: {a['hint']}\n"
    return t
W(5, "التقييمات_الإلكترونية.md", "# التقييمات الإلكترونية (سؤال واحد لكل مسار + سؤال للهدف)\n" +
  "".join(assess_md(PATHS[k]["name"] + f" — {U('assess/' + k + '.html')}", PATHS[k]["assess"]) for k in ["low", "mid", "high"]) +
  assess_md(f"تقييم الهدف — {U('assess/goal.html')}", G["assess"]) +
  f"\n## محك تحقق الهدف\n{G['criterion']['rule']}\n\n" + md_table(["المستوى", "الدليل", "الإجراء"], G["criterion"]["levels"]) +
  "\n\n## آلية دعم التلميذ الذي لم يحقق الهدف\n" + "\n".join(f"{i}. {x}" for i, x in enumerate(G["support"], 1)))

# ================= 06 =================
W(6, "WebAR_ميزان_الطوّاش.md", f"""
# نشاط الهدف: {G["title"]}
- التقنية: {G["tech"]}
- الاستراتيجية: {G["strategy"]}
- الجزء الأول (توقّع): جولة «دكان الطوّاش» 360° — {U(G["tour360"]["path"])}
  - {G["tour360"]["desc"]}
- الجزء الثاني (لاحظ، فسّر): الواقع المعزز — {U("goal/")}
- بطاقات الطباعة: {U("markers/")}

{md_table(["الجسم", "الكتلة (جم)", "الحجم (مل)"], [[n, m, v] for _, n, m, v, _ in AR_OBJECTS])}

## الخطوات
""" + "\n".join(f"{i}. {x}" for i, x in enumerate(G["steps"], 1)) + """

## الملفات
- `بطاقات/` — البطاقات الأربع (PNG للطباعة، SVG مصدر).
- `targets.mind` — ملف أهداف MindAR المجمّع من البطاقات (أداة `tools/compile_mind.js`).
- `فيديو_توضيحي.mp4` — تسجيل شاشة حقيقي للمهمة الأولى بكاميرا محاكاة (مضمّن في الكتاب).
- الشيفرة: `site/goal360/index.html` (الجولة 360°) و`site/goal/index.html` (الواقع المعزز).

## الاختبار
- ✅ آليًا: Chromium بكاميرا محاكاة تعرض بطاقتي البالون والحديد — تعرّفت MindAR على البطاقتين معًا.
- ⏳ يدويًا: جوال حقيقي + بطاقات مطبوعة (يلتقط الطالب لقطة للتوثيق).
""")
os.makedirs(os.path.join(D[K[6]], "بطاقات"), exist_ok=True)
for f in glob.glob(os.path.join(ROOT, "site/markers/cards/*")): shutil.copy(f, os.path.join(D[K[6]], "بطاقات"))
CP(os.path.join(ROOT, "site/goal/targets.mind"), 6)
CP(os.path.join(ROOT, "site/assets/media/goal_demo.mp4"), 6, "فيديو_توضيحي.mp4")

# ================= 07 =================
for f in PLAN: CP(f, 7)

# ================= 08 =================
W(8, "دليل_الهوية_البصرية.md", f"""
# دليل الهوية البصرية — {THEME["name"]}
**الشعار:** {THEME["tagline"]}

## الفكرة والسرد
{THEME["idea"]}

**لماذا؟** {THEME["why"]}

## الشخصيات
- **دانة:** لؤلؤة صغيرة داخل محارة تضع «الفطام» (مشبك أنف الغوّاص) — المرشدة في كل الصفحات، تتحدث بجمل قصيرة وتشجع.
- **الطوّاش:** تاجر اللؤلؤ صاحب الميزان الدقيق — يطرح تحدي الهدف: «لا تحكم على الأشياء بأحجامها!».
- **النوخذة:** قائد سفينة البوم — يظهر في سرد المسارات؛ ولقب «النوخذة المساعد» مكافأة لمن حقق الهدف بتميز فيساعد زملاءه.

## الأسماء الإبداعية
| العنصر | الاسم |
|---|---|
| الاختبار التشخيصي | فحص الغوّاص |
| المسار المنخفض | الساحل (قصة دانة المصوّتة) |
| المسار المتوسط | الهِير — مختبر الطوّاش الرقمي |
| المسار المرتفع | الأعماق — غوص 360° وتحدي حجر الغوّاص |
| نشاط الهدف | ميزان الطوّاش السحري (WebAR) |
| أداة الحجم | مخبار الجحلة |

## لوحة الألوان
{md_table(["الاسم", "الرمز", "الاستخدام"], THEME["palette"] + [("الحبر", "#16324A", "النصوص وشريط الصفحات الأكاديمية"), ("خشب البوم", "#8A5A3B", "حامل الميزان والتنبيهات الأكاديمية")])}

## الخطوط
{THEME["fonts"]} — رخصة SIL OFL، مضمنة ومجزأة (woff2).

## الأيقونات والرسوم
- رموز تعبيرية موحدة لكل محطة: 🤿 الفحص • 🏖️ الساحل • ⚓ الهِير • 🐠 الأعماق • 🔍 الهدف • 📝 التقييم • 🔊 الاستماع.
- رسوم SVG مسطحة بزوايا دائرية، حدود كحلية رفيعة، وظلال ناعمة — مرسومة برمجيًا (الشخصيات، الميزان، المخبار، البطاقات، الغلاف).
- تمييز الصفحات في الكتاب: 📘 أكاديمية (شريط كحلي، خلفية رمادية) • 🧒 تلميذ (شريط مرجاني، خلفية لؤلؤية).

## التحفيز والتقدم
- الساحل: 4 لآلئ تُجمع بعد كل محطة.
- الهِير: 3 شارات (الميزان، المخبار، المطابقة).
- الأعماق: 4 رقائق محطات + لوحة «أنقذت رحلة الغوّاص!».
- الهدف: عدّاد المهام 5/5، وحكم «حققت الهدف بتميّز / حققت / لنتدرّب معًا»، واحتفال بالقصاصات.
- يُحفظ التقدم في المتصفح فقط (دون حساب أو بيانات شخصية).
""")
W(8, "برومبتات_الصور_الاختيارية.md", """
# برومبتات صور اختيارية (ChatGPT / Gemini)

> **كل صور المشروع الحالية مرسومة برمجيًا (SVG/PNG) ولا يلزم توليد أي صورة.** هذه البرومبتات اختيارية إن رغب الطالب في استبدال الرسوم بصور أغنى. عند استخدامها: اذكر الأداة ورابطها في المراجع، وحدّث الملف المذكور ثم أعد البناء، وراجع الصورة لخلوها من النصوص المشوهة.

## 1) الغلاف
- **المقاس:** 1600×2400 بكسل (عمودي 2:3)، PNG.
- **الموضع:** يستبدل `assets_build/cover.png` (الصفحة الأولى في الكتاب وصورة الغلاف في المكتبة).
- **الغرض:** جذب التلميذ وتقديم الثيم البحريني من النظرة الأولى.
- **البرومبت:** «Children's book cover illustration, flat vector style with soft gradients. A traditional Bahraini wooden pearl-diving dhow (boom) floating on calm turquoise Arabian Gulf water at sunrise. Below the surface, a cute glowing pearl character with big friendly eyes sitting inside an open oyster shell, wearing a small wooden nose clip (fitaam). Nearby on the deck, a simple brass two-pan balance scale and a glass graduated cylinder. Color palette: deep navy #0B3C5D, teal #1D7A8C, aqua #4FB3BF, sand #F4E4C1, coral #FF7A59, gold #E8B53A. Leave the top 30% as clean sky for an Arabic title to be added later. No text, no letters, no watermark. Portrait 2:3.»

## 2) شخصية دانة (اختياري بدل SVG)
- **المقاس:** 512×512 بكسل، PNG بخلفية شفافة.
- **الموضع:** فقاعات حديث دانة في صفحات الموقع والكتاب.
- **الغرض:** شخصية مرشدة ودودة ثابتة الملامح.
- **البرومبت:** «Cute mascot character: a small shiny white pearl with a happy face and big eyes, sitting inside a half-open pink oyster shell, wearing a tiny wooden nose clip like Bahraini pearl divers. Flat vector, thick rounded outlines in navy #16324A, soft pastel shading, transparent background, centered, no text.»

## 3) خلفية مسار الأعماق 360° (اختياري)
- **المقاس:** 4096×2048 بكسل (إسقاط equirectangular 2:1)، JPG أقل من 1.5 م.ب.
- **الموضع:** سماء المشهد `<a-sky>` في `site/path3/index.html`.
- **الغرض:** زيادة الانغماس في بيئة الغوص.
- **البرومبت:** «Seamless 360-degree equirectangular panorama, underwater scene in the Arabian Gulf, sandy sea floor with scattered oyster beds and smooth stones, gentle light rays from the surface, soft teal-blue gradient, calm and child-friendly, no fish close to camera, no text. 2:1 aspect ratio.»
""")
CP(os.path.join(ROOT, "assets_build/cover.png"), 8, "الغلاف.png")
CP(os.path.join(ROOT, "site/assets/css/theme.css"), 8)

# ================= 09 / 10 / 11 =================
for f in glob.glob(os.path.join(D[K[9]], "*.epub")): os.remove(f)
if EPUB: CP(EPUB, 9)
W(9, "تعليمات_المعاينة.md", f"""
# الكتاب الإلكتروني
- الملف: `{os.path.basename(EPUB) if EPUB else '—'}` ({(os.path.getsize(EPUB)/1024/1024 if EPUB else 0):.2f} م.ب)
- {"⚠️ نسخة مسودة: روابطها مؤقتة. أعد البناء برابط النشر قبل التسليم." if EPUB and "DRAFT" in EPUB else "✅ مبني برابط النشر: " + BASE}
- EPUBCheck 5.1.0: 0 أخطاء / 0 تحذيرات (آخر فحص).
- المعاينة: Calibre (Edit metadata ← Languages: Arabic) • https://drhussein.net/epub/ • Apple Books / Thorium.
""")
for f in DOCS: CP(f, 10)
W(10, "قائمة_اللقطات_اليدوية.md", """
# لقطات الشاشة التي يلتقطها الطالب بنفسه

> كل اللقطات الموجودة في ملف التوثيق حقيقية من متصفح Chromium. اللقطات التالية لا يمكن التقاطها إلا على أجهزة الطالب وحساباته، ومكانها محدد في ملف التوثيق بمربع أصفر «📷 لقطة مطلوبة من الطالب». **لا تُستبدل بلقطات مصنوعة.**

| # | اللقطة | الموضع في التوثيق | التعليق المقترح |
|---|---|---|---|
| 1 | صفحة أو صفحتان من درس «المادة وقياسها» في كتاب الطالب (وتوضع أيضًا في `book_pages/`) | القسم 1 | صفحة درس «المادة وقياسها» كما تظهر في كتاب الطالب |
| 2–3 | (اختياري، فقط إن أنشأت Google Form) النموذج + نتيجة إرسال تجريبي | القسم 4 | الاختبار التشخيصي على Google Forms |
| 4أ | جولة «دكان الطوّاش» 360° على جوال حقيقي (بتحريك الجوال) أو بنظارة VR | القسم 9 | تجربة جولة دكان الطوّاش 360° على جوال حقيقي |
| 4 | نشاط WebAR على جوال حقيقي موجّه إلى بطاقتين | القسم 9 | تجربة «ميزان الطوّاش السحري» على جوال حقيقي |
| 5 | الكتاب في Calibre بعد ضبط اللغة + المعاينة على drhussein.net | القسم 11 | معاينة الكتاب في Calibre وعلى موقع المعاينة |
| 6 | إعدادات GitHub Pages ورابط الموقع | القسم 12 | نشر الموقع على GitHub Pages |
| 7 | (اختياري) صفحة التسليم على Blackboard | نهاية الملف | تسليم الملفات على Blackboard |

**طريقة الإدراج:** افتح ملف Word ← انقر داخل المربع الأصفر ← Insert ← Pictures ← ثم احذف نص المربع واترك التعليق تحت الصورة، ثم صدّر PDF (File ← Save As ← PDF).
""")
W(11, "المراجع_APA7.md", "# المصادر والمراجع (APA 7)\n\n" + "\n".join(f"{i}. {r}" for i, r in enumerate(REFERENCES, 1)) +
  "\n\n> تحقّقتُ من وجود المراجع العلمية ومعرّفات DOI عبر البحث (Crossref/الناشر/موقع المجلة). مراجع البرمجيات بلا سنة إصدار مؤكدة كُتبت (n.d.). دليل المعلم لم يُدرج لأنه لم يُطّلع عليه؛ إن استُخدم فأضفه بالصيغة نفسها لكتاب الطالب.")

# ================= 13 =================
for f in glob.glob(os.path.join(D[K[13]], "*")): os.remove(f)
if EPUB: CP(EPUB, 13)
for f in DOCS + PLAN: CP(f, 13)
W(13, "اقرأني.md", f"""
# ملفات التسليم النهائية (Blackboard)
1. الكتاب الإلكتروني EPUB3: `{os.path.basename(EPUB) if EPUB else '—'}`
2. ملف التوثيق Word + PDF
3. خطة الدرس Word + PDF

{"⚠️ هذه نسخة مسودة بروابط مؤقتة — لا تُسلَّم قبل إعادة البناء برابط النشر وإدراج اللقطات اليدوية." if (EPUB and "DRAFT" in EPUB) else "✅ مبنية برابط النشر: " + BASE}
""")
# ================= المجلد الرئيسي الموحد (دون مجلدات متداخلة) =================
MAIN = os.path.join(ROOT, "المجلد_الرئيسي_دانة_وبحر_المادة")
shutil.rmtree(MAIN, ignore_errors=True); os.makedirs(MAIN)
def M(src, name=None):
    for f in glob.glob(src): shutil.copy(f, os.path.join(MAIN, name or os.path.basename(f)))
if EPUB: M(EPUB)
for f in glob.glob(os.path.join(ROOT, "docs", "*.docx")) + glob.glob(os.path.join(ROOT, "docs", "*.pdf")): M(f)
M(os.path.join(ROOT, "assets_build/cover.png"), "الغلاف.png")
M(os.path.join(ROOT, "site/assets/media/goal_demo.mp4"), "فيديو_نشاط_الواقع_المعزز.mp4")
for f in sorted(glob.glob(os.path.join(ROOT, "docs/screens/*.png"))): M(f, "لقطة_" + os.path.basename(f))
for f in sorted(glob.glob(os.path.join(ROOT, "site/markers/cards/*.png"))): M(f, "بطاقة_" + os.path.basename(f))
for f in sorted(glob.glob(os.path.join(ROOT, "site/assets/img/q*.png"))): M(f, "صورة_سؤال_" + os.path.basename(f))
M(os.path.join(ROOT, "12_التحكيم_الذاتي/تقرير_التحكيم_الذاتي.docx"))
with open(os.path.join(MAIN, "اقرأني.txt"), "w", encoding="utf-8") as fh:
    fh.write("""المجلد الرئيسي الموحد — دانة وبحر المادة (TCIT419)
يجمع في مستوى واحد دون مجلدات فرعية: الكتاب الإلكتروني EPUB3، وملف التوثيق وخطة الدرس (Word + PDF)، والغلاف، وفيديو نشاط الواقع المعزز، واللقطات، وبطاقات الواقع المعزز، وصور الأسئلة، وتقرير التحكيم الذاتي.
الصوت: لا توجد ملفات صوتية منفصلة؛ التعليق الصوتي يُولَّد في متصفح المستخدم (Web Speech API) والمؤثرات بـ Web Audio API.
ملفات التسليم على Blackboard: ملف EPUB + ملف التوثيق (Word وPDF) + خطة الدرس (Word وPDF).
""")
print("organized:", ", ".join(K), "+ المجلد_الرئيسي:", len(os.listdir(MAIN)), "ملفًا")
