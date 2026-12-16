# -*- coding: utf-8 -*-
"""يملأ نموذج خطة الدرس المعتمد (Word) من content.py ويصدّره PDF."""
import copy, os, sys, subprocess
from docx import Document
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
from content import *

ROOT = os.path.dirname(os.path.abspath(__file__))
TPL = sys.argv[1] if len(sys.argv) > 1 else "/root/.claude/uploads/f8d072bb-8251-5f6f-8187-b996fa385fb2/0520801a-3.3_Lesson_Plan_Template_1.docx"
BASE = (sys.argv[2] if len(sys.argv) > 2 else "").rstrip("/") + "/"
OUT = os.path.join(ROOT, "docs")
os.makedirs(OUT, exist_ok=True)
d = Document(TPL)
GFORM = os.environ.get("GFORM_URL", "").strip()
L = lambda path: (BASE + path) if BASE != "/" else "[يُضاف بعد النشر]/" + path

def rtl_par(p):
    pPr = p._p.get_or_add_pPr()
    if pPr.find(qn("w:bidi")) is None: pPr.append(OxmlElement("w:bidi"))
    jc = pPr.find(qn("w:jc"))
    if jc is None: jc = OxmlElement("w:jc"); pPr.append(jc)
    jc.set(qn("w:val"), "right")

def add_run(p, text, bold=False, size=10):
    r = p.add_run(text); r.bold = bold
    rPr = r._r.get_or_add_rPr()
    rtl = OxmlElement("w:rtl"); rPr.append(rtl)
    fonts = rPr.find(qn("w:rFonts"))
    if fonts is None: fonts = OxmlElement("w:rFonts"); rPr.insert(0, fonts)
    for a in ("w:ascii", "w:hAnsi", "w:cs"): fonts.set(qn(a), "Sakkal Majalla" if a == "w:cs" else "Calibri")
    szcs = OxmlElement("w:szCs"); szcs.set(qn("w:val"), str(int(size * 2 + 2))); rPr.append(szcs)
    if bold: rPr.append(OxmlElement("w:bCs"))
    from docx.shared import Pt; r.font.size = Pt(size)
    return r

def fill(cell, lines, size=10):
    """lines: قائمة من النصوص أو (نص، عريض)"""
    for p in cell.paragraphs[1:]: p._p.getparent().remove(p._p)
    p0 = cell.paragraphs[0]
    for r in list(p0.runs): r._r.getparent().remove(r._r)
    for i, ln in enumerate(lines):
        p = p0 if i == 0 else cell.add_paragraph()
        rtl_par(p)
        if isinstance(ln, tuple): add_run(p, ln[0], ln[1], size)
        else: add_run(p, ln, False, size)

# ---------- الجدول 1: معلومات عامة ----------
t0 = d.tables[0]
vals = {(1, 4): STUDENT["name"], (1, 2): STUDENT["id"], (1, 0): STUDENT["section"],
        (2, 4): STUDENT["year"], (2, 2): "الأول", (2, 0): "18 ديسمبر 2026",
        (3, 4): "العلوم / الحلقة الأولى (المرحلة الابتدائية)", (3, 2): "45 دقيقة (حصة واحدة)", (3, 0): "حصة واحدة — تعلم ذاتي موجّه",
        (4, 4): "—", (4, 2): "—", (4, 0): "الصف الثالث الابتدائي"}
for (r, c), v in vals.items(): fill(t0.rows[r].cells[c], [v])

# ---------- الجدول 2: معلومات الدرس ----------
t1 = d.tables[1]
fill(t1.rows[1].cells[1], [f"الوحدة: {LESSON['unit']} — الدرس: {LESSON['title']} (العلوم، الصف الثالث، الفصل الأول)"])
fill(t1.rows[2].cells[1], [f"{c} {n} ({s}): " + "؛ ".join(f"{sk} {tx}" for sk, tx in subs) for c, n, s, subs in PRIOR])
fill(t1.rows[3].cells[1], ["، ".join(NEW_CONCEPTS)])
fill(t1.rows[4].cells[1], [
    "كتاب الطالب — العلوم للصف الثالث، الجزء الأول (البوابة التعليمية).",
    "الكتاب الإلكتروني التفاعلي (EPUB3) «دانة وبحر المادة».",
    "الاختبار التشخيصي الإلكتروني (موقع الرحلة + داخل الكتاب" + (" + Google Forms" if GFORM else "") + ").",
    "قصة رقمية تفاعلية مصوّتة (المسار المنخفض)، محاكاة مختبر القياس (المتوسط)، بيئة غوص 360°/VR (المرتفع)، نشاط WebAR (للجميع).",
    "بطاقات الواقع المعزز المطبوعة، أجهزة لوحية/جوالات بكاميرا، اتصال بالإنترنت.",
    "أدوات حقيقية داعمة: ميزان ذو كفتين، مخبار مدرج، أجسام (صدفة، حجر، إسفنجة، بالون).",
] + ([f"رابط الموقع: {BASE}"] if BASE != "/" else []))
fill(t1.rows[5].cells[1], ["الاستقصاء العلمي (التوقع، الملاحظة، القياس، الاستنتاج)؛ التفكير الناقد (الحكم على الادعاءات بالأدلة)؛ التعلم الذاتي؛ التعاون؛ المواطنة والهوية (تراث الغوص على اللؤلؤ في البحرين)؛ الثقافة الرقمية."])

# ---------- الجدول 3: المحتوى ----------
t2 = d.tables[2]
tmpl_row = t2.rows[2]._tr
P = PATHS
phases = [
  dict(time="5 د", obj=["يحدد التلميذ مستواه في المهارات والمعارف السابقة (تشخيص)."],
       mat=["الاختبار التشخيصي «فحص الغوّاص» (موقع الرحلة / داخل الكتاب).", "استراتيجية: التقويم التشخيصي الذاتي.",
            "الرابط: " + L("diagnostic/")] + (["رابط Google Forms: " + GFORM] if GFORM else []),
       proc=[("التهيئة والتشخيص:", True), "المعلم: يعرض قصة دانة وسفينة البوم ويثير السؤال: «هل الأكبر دائمًا هو الأثقل؟»، ثم يوجه إلى الاختبار.",
             "التلميذ: يجيب عن 20 سؤالًا (5 درجات لكل سؤال)، ويطّلع على درجته ومساره المقترح."],
       ev=["اختبار اختيار من متعدد آلي التصحيح (100 درجة) يوجه إلى: أقل من 25 ← الساحل؛ 25–75 ← الهِير؛ أكثر من 75 ← الأعماق."]),
]
for key, tm in [("low", "15 د"), ("mid", "15 د"), ("high", "15 د")]:
    A = P[key]["activity"]; a = P[key]["assess"]
    phases.append(dict(time=tm + " (بالتوازي)",
        obj=[{"low": "يصف التلميذ المادة بصفاتها ويقارن بين جسمين في الثقل والسعة (فهم).",
              "mid": "يقيس التلميذ الكتلة بالميزان ذي الكفتين وحجم السائل بالمخبار المدرج بالوحدة الصحيحة (تطبيق).",
              "high": "يستنتج التلميذ حجم جسم صلب غير منتظم بالإزاحة ويفسر الطفو والغوص (تحليل — إثرائي)."}[key]],
        mat=[A["title"], "التقنية: " + A["tech"], "الاستراتيجية: " + A["strategy"],
             "رابط النشاط: " + L({"low": "path1/", "mid": "path2/", "high": "path3/"}[key]), "رابط التقييم: " + L(f"assess/{key}.html")],
        proc=[(P[key]["name"], True), "دور المعلم: " + " • ".join(A["teacher"]), "دور التلميذ: " + " • ".join(A["student"])],
        ev=["سؤال تقييم واحد بتغذية راجعة لكل بديل وتلميح وإعادة محاولة:", a["stem"],
            "التغذية الراجعة: تفسيرية فورية لكل بديل + تلميح بعد محاولتين + رابط مراجعة النشاط + ملخص «جوانب النجاح/للتحسين»."]))
G = GOAL
phases.append(dict(time="20 د", obj=["الهدف التعليمي (تحليل): " + OBJECTIVE],
    mat=[G["title"], "التقنية: " + G["tech"], "الاستراتيجية: " + G["strategy"], "رابط النشاط: " + L("goal/"), "بطاقات الواقع المعزز: " + L("markers/")],
    proc=[("نشاط الهدف التعليمي (للجميع):", True), "دور المعلم: " + " • ".join(G["teacher"]), "دور التلميذ: " + " • ".join(G["student"])],
    ev=["تقويم تكويني أثناء النشاط: جدول المقارنات الخمس (المعيار: 4 من 5 صحيحة من المحاولة الأولى) مع تغذية راجعة فورية تقارن التوقع بالملاحظة."]))
phases.append(dict(time="5 د", obj=["يحكم التلميذ على صحة ادعاء بالاستناد إلى بيانات الكتلة والحجم (تحليل)."],
    mat=["تقييم الهدف الإلكتروني (رابط/داخل الكتاب).", "رابط التقييم: " + L("assess/goal.html"), "ركن الأدوات الحقيقية للدعم العلاجي."],
    proc=[("تقييم الهدف والغلق:", True), "التلميذ: يجيب عن سؤال التقييم ويقرأ التغذية الراجعة ويصحح فهمه.", "المعلم: يدير مشاركة ختامية يلخص فيها التلاميذ: «الكتلة والحجم صفتان مختلفتان نقيس كلًّا منهما بأداته»."],
    ev=["تقييم الهدف: " + G["assess"]["stem"], "تغذية راجعة مفصلة لكل بديل تكشف التصور الخاطئ «الأكبر = الأثقل».",
        ("محك تحقق الهدف:", True), G["criterion"]["rule"],
        ("آلية الدعم لمن لم يحقق الهدف:", True)] + G["support"]))

for i, ph in enumerate(phases):
    tr = tmpl_row if i == 0 else copy.deepcopy(tmpl_row)
    if i > 0: t2.rows[1 + i]._tr.addnext(tr)
for i, ph in enumerate(phases):
    row = t2.rows[2 + i]
    fill(row.cells[0], ph["ev"], 9); fill(row.cells[1], ph["proc"], 9); fill(row.cells[2], ph["mat"], 9)
    fill(row.cells[3], ph["obj"], 9); fill(row.cells[4], [ph["time"]], 9)

# صف TPACK والنقد الذاتي (خلية مدمجة)
tp = t2.rows[2 + len(phases)].cells[0]
answers = {
  "TK": "الواقع المعزز عبر الويب (MindAR + A-Frame)، بيئة VR/360° (A-Frame/WebXR)، محاكاة رقمية (HTML5/JS)، قصة تفاعلية مصوّتة بالتلعيب، كتاب EPUB3 تفاعلي، Google Forms.",
  "PK": "توقّع–لاحظ–فسّر (POE)، الاستقصاء الموجّه، التعلم القائم على المشكلات، التعلم القصصي باللعب مع الدعم التدريجي، التعلم التعاوني في ثنائيات، التعلم المخصص (ITS).",
  "CK": "المادة وخصائصها؛ الكتلة وقياسها بالميزان ذي الكفتين (جم، كجم)؛ الحجم وقياسه بالمخبار المدرج (مل، ل)؛ التمييز بين الكتلة والحجم؛ (إثراء: الإزاحة، الطفو والغوص، الكثافة).",
  "سبب اختيار التقنية": "الواقع المعزز يضع أدوات القياس فوق الأجسام نفسها ويجعل التلميذ يتحكم بالبطاقات بيديه، فيصبح الربط بين الجسم وقراءته محسوسًا؛ ويتيح مقارنة أجسام يصعب إحضارها إلى الصف (حجر غوص، كرة حديد)، ويعمل من المتصفح دون تثبيت أو تسجيل دخول.",
  "سبب اختيار الاستراتيجية": "POE تكشف التصور الخاطئ «الأكبر = الأثقل» حين يتعارض التوقع مع الملاحظة، فيعيد التلميذ بناء فهمه بنفسه، وهو ما يخدم مستوى التحليل في الهدف.",
  "النقد الذاتي": "نقاط القوة: تمايز حقيقي بين المسارات في المحتوى والتقنية والاستراتيجية، وتغذية راجعة مفصلة لكل بديل. نقاط للتحسين: يعتمد WebAR على جودة الكاميرا والإضاءة (أُضيف وضع احتياطي وأدوات حقيقية)، والقيم العددية للأجسام تقريبية تعليمية.",
  "طبيعة محتوى": "معرفي–مهاري: مفاهيم علمية (المادة، الكتلة، الحجم) ومهارات قياس وقراءة تدريج ومقارنة واستنتاج.",
  "موقع التعلم": "داخل الصف (أجهزة لوحية وبطاقات مطبوعة)، ويمكن استكماله في المنزل عبر الكتاب الإلكتروني والروابط.",
  "التقنية المستخدمة": "WebAR (نشاط الهدف)، VR/360° (الأعماق)، محاكاة رقمية (الهِير)، تلعيب وقصة مصوّتة (الساحل).",
  "مخرجات التعلم": "جدول المقارنات الخمس مكتملًا، واستنتاج مكتوب: «الأكبر حجمًا ليس بالضرورة الأكبر كتلة»، ونتائج التقييمات الإلكترونية.",
  "المصادر": "كتاب الطالب — العلوم للصف الثالث (البوابة التعليمية، وزارة التربية والتعليم بمملكة البحرين)؛ نموذج TPACK (Mishra & Koehler, 2006)؛ تصنيف بلوم المعدل (Anderson & Krathwohl, 2001)؛ الكتاب الإلكتروني «دانة وبحر المادة».",
}
for p in tp.paragraphs:
    txt = p.text.strip()
    for k, v in answers.items():
        if k in txt:
            add_run(p, " " + v, False, 9); break

name = os.path.join(OUT, "خطة_الدرس_المادة_وقياسها_إسماعيل_القشار.docx")
d.save(name); print("saved", name)
subprocess.run(["soffice", "--headless", "--convert-to", "pdf", "--outdir", OUT, name], check=True, capture_output=True)
print("pdf done")
