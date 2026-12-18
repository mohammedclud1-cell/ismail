# -*- coding: utf-8 -*-
"""فحص التطابق: الهدف ← المهارات ← التشخيص ← المسارات ← التقييمات ← الخطة ← الكتاب ← التوثيق"""
import sys, os, glob, zipfile, re, subprocess
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from content import *
from docx import Document
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ok = lambda c, m: print(("✅ " if c else "❌ ") + m) or c
qs = diagnostic(); subs = [sk for _, _, _, ss in PRIOR for sk, _ in ss]
res = []
res.append(ok(len(qs) == 20 and sum(q["points"] for q in qs) == 100, "التشخيص: 20 سؤالًا ومجموع 100"))
res.append(ok(all(sum(q["skill"] == s for q in qs) == 2 for s in subs) and len(subs) == 10, "كل مهارة فرعية (10) لها سؤالان"))
res.append(ok(all(len(q["options"]) == 4 for q in qs), "كل أسئلة التشخيص بأربعة بدائل"))
order = {"سهل": 0, "متوسط": 1, "صعب": 2}; ds = [order.get(q["diff"], 1) for q in qs]
res.append(ok(ds == sorted(ds), "الأسئلة مرتبة من السهل إلى الصعب"))
A = [PATHS[k]["assess"] for k in ["low", "mid", "high"]] + [GOAL["assess"]]
res.append(ok(all(len(a["options"]) == 4 and sum(o[1] for o in a["options"]) == 1 for a in A), "4 تقييمات (سؤال واحد لكل مسار + الهدف) بأربعة بدائل وإجابة صحيحة واحدة"))
res.append(ok(all(o[2] for a in A for o in a["options"]), "تغذية راجعة لكل بديل في كل تقييم"))
res.append(ok(len(AR_MISSIONS) == 5 and "4" in GOAL["criterion"]["rule"] and "5" in GOAL["criterion"]["rule"] and "صحيحة" in OBJECTIVE, "محك الهدف (4 من 5) = مهام WebAR الخمس"))
res.append(ok("كتلة" in GOAL["assess"]["stem"] or "أثقل" in GOAL["assess"]["stem"], "سؤال الهدف يقيس فعل الهدف (الحكم على الكتلة مقابل الحجم)"))
res.append(ok(OBJECTIVE.startswith("أن يقارن") and OBJECTIVE.count("ويستنتج") == 0 and OBJECTIVE.count(" أن ي") == 0, "هدف واحد بفعل واحد (يقارن) من مستوى التحليل"))
res.append(ok("التحليل" in OBJECTIVE_LEVEL and "360" in GOAL["tech"] and "الواقع المعزز" in GOAL["tech"] and "التجربة" in OBJECTIVE, "الهدف مبني على التجربة بتقنية غامرة 360° + الواقع المعزز"))
codes = {sk for _, _, _, ss in PRIOR for sk, _ in ss}
res.append(ok(all(any(c in x for c in codes) for k in ["low", "mid"] for x in PATHS[k]["skills"]), "مهارات المسارين المنخفض والمتوسط من المهارات السابقة فقط (قبل الدرس)"))
p2 = open(R + "/site/path2/index.html", encoding="utf-8").read()
res.append(ok(not re.search(r"\bجم\b|\bمل\b|كجم|المخبار المدرج", p2), "المسار المتوسط لا يدرّس وحدات الكتلة والحجم (محتوى الدرس)"))
res.append(ok(all("tpack" in PATHS[k] and len(PATHS[k]["tpack"]) == 6 for k in PATHS) and len(DIAG_TPACK) == 6 and len(GOAL["tpack"]) == 6, "TPACK للتشخيص ولكل مسار وللهدف"))
res.append(ok(os.path.exists(R + "/site/goal360/index.html") and "goal360/" in open(R + "/site/index.html", encoding="utf-8").read(), "صفحة الدكان 360° موجودة ومربوطة"))
plan = "\n".join(c.text for t in Document(glob.glob(R + "/docs/خطة_الدرس_*.docx")[0]).tables for r in t.rows for c in r.cells)
for need, m in [(OBJECTIVE[:40], "الهدف"), ("محك تحقق الهدف", "محك الهدف"), ("آلية الدعم", "آلية الدعم"), ("رابط النشاط", "روابط الأنشطة"), ("أقل من 25", "قاعدة التوجيه")] + [(PATHS[k]["activity"]["title"][:20], "نشاط " + k) for k in PATHS]:
    res.append(ok(need in plan, "الخطة تتضمن: " + m))
ep = sorted(glob.glob(R + "/dist/*.epub"), key=os.path.getmtime)[-1]; z = zipfile.ZipFile(ep)
txt = "\n".join(z.read(n).decode("utf-8") for n in z.namelist() if n.endswith(".xhtml"))
res.append(ok(len([n for n in z.namelist() if n.startswith("OEBPS/text/")]) == 20, "الكتاب: 20 صفحة (19 وفق الترتيب المطلوب + ملحق رموز QR)"))
for need, m in [(html_ := OBJECTIVE[:40], "الهدف"), ("محك الحكم على تحقق الهدف", "المحك"), ("آلية دعم التلميذ", "آلية الدعم"), ("assess/low.html", "رابط تقييم المنخفض"), ("assess/goal.html", "رابط تقييم الهدف"), ("goal_demo.mp4", "الفيديو"), ("goal360/", "رابط الجولة 360°"), ("تطبيق TPACK على الاختبار التشخيصي", "TPACK التشخيص"), ("banner acad", "تمييز أكاديمي"), ("banner stu", "تمييز التلميذ"), ("APA 7", "المراجع")]:
    res.append(ok(need in txt, "الكتاب يتضمن: " + m))
res.append(ok("مطابقة المحتوى مع كتاب الطالب" in txt and "book_1.jpg" in txt and len(BOOK_ALIGN) == 8, "الكتاب يتضمن مطابقة صفحات الدرس (ص 72–79) وصورها"))
res.append(ok(os.path.getsize(ep) < 10 * 1024 * 1024, f"حجم الكتاب {os.path.getsize(ep)/1024/1024:.2f} م.ب < 10"))
doc = "\n".join(p.text for p in Document(glob.glob(R + "/docs/ملف_التوثيق_*.docx")[0]).paragraphs)
for n in range(1, 17): res.append(ok(f"{n}. " in doc, f"التوثيق: القسم {n}"))
print(f"\nالنتيجة: {sum(res)}/{len(res)}")
