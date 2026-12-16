# -*- coding: utf-8 -*-
"""يولّد ملفات البيانات وصفحات التقييم للموقع من content.py"""
import json, os, html
from content import diagnostic, PATHS, GOAL, AR_OBJECTS, AR_MISSIONS, ROUTES, PRIOR

ROOT = os.path.dirname(os.path.abspath(__file__))
SITE = os.path.join(ROOT, "site")

def esc(s): return html.escape(s, quote=True)

# 1) بيانات الاختبار التشخيصي
skills = {sk: txt for _, _, _, subs in PRIOR for sk, txt in subs}
data = dict(
    questions=[{k: v for k, v in q.items()} for q in diagnostic()],
    skills=skills,
    routes=[dict(id=r[0], name=r[1], range=r[2], href=r[3]) for r in ROUTES],
    ar_objects=[dict(id=a, name=n, mass=m, vol=v, color=c) for a, n, m, v, c in AR_OBJECTS],
    ar_missions=AR_MISSIONS,
)
with open(os.path.join(SITE, "assets/js/data.js"), "w", encoding="utf-8") as f:
    f.write("window.DANA_DATA = " + json.dumps(data, ensure_ascii=False) + ";\n")

# 2) صفحات التقييم: assess/low.html, mid.html, high.html, goal.html
os.makedirs(os.path.join(SITE, "assess"), exist_ok=True)
NEXT = {
    "low": ("../path2/", "🌊 تابع إلى مسار «الهِير»", "../path1/", "↩️ راجع رحلة الساحل"),
    "mid": ("../goal360/", "🔍 انطلق إلى نشاط الهدف: دكان الطوّاش 360°", "../path2/", "↩️ راجع مختبر السفينة"),
    "high": ("../goal360/", "🔍 انطلق إلى نشاط الهدف: دكان الطوّاش 360°", "../path3/", "↩️ راجع أعماق الهِير"),
    "goal": ("../", "🏝️ عُد إلى سفينة البوم — أكملت الرحلة!", "../goal/", "↩️ راجع ميزان الطوّاش"),
}
TITLES = {"low": "تقييم مسار «الساحل»", "mid": "تقييم مسار «الهِير»", "high": "تقييم مسار «الأعماق»", "goal": "تقييم الهدف التعليمي"}
PILL = {"low": "low", "mid": "mid", "high": "high", "goal": "mid"}

def table_html(rows):
    return ('<table class="t"><tr><th>الجسم</th><th>الكتلة</th><th>الحجم</th></tr>' +
            "".join(f"<tr><td>{a}</td><td>{b}</td><td>{c}</td></tr>" for a, b, c in rows) + "</table>")

for key in ["low", "mid", "high", "goal"]:
    a = GOAL["assess"] if key == "goal" else PATHS[key]["assess"]
    img = a.get("img") or (table_html(a["table"]) if a.get("table") else "")
    q = dict(stem=a["stem"], img=img,
             options=[dict(t=t, ok=ok, fb=fb) for t, ok, fb in a["options"]],
             hint=a["hint"],
             next=dict(href=NEXT[key][0], label=NEXT[key][1]),
             review=dict(href=NEXT[key][2], label=NEXT[key][3]))
    # ترتيب ثابت للبدائل بحيث لا تكون الصحيحة أولًا
    order = {"low": [1, 0, 3, 2], "mid": [2, 1, 0, 3], "high": [1, 2, 0, 3], "goal": [1, 3, 0, 2]}[key]
    q["options"] = [q["options"][i] for i in order]
    VERDICT = ""
    if key == "goal":
        sup = "".join(f"<li>{x}</li>" for x in GOAL["support"])
        VERDICT = ("if (r.correct) { const act = DANA.store.get().goal_activity; const okAct = act && act.correct >= 4; const okQ = r.tries <= 2;"
          " const lvl = (okAct && act.correct === 5 && r.tries === 1) ? '🏆 حققت الهدف بتميّز' : (okAct && okQ) ? '✅ حققت الهدف' : (!act ? 'ℹ️ أكمل نشاط ميزان الطوّاش أولًا ليُحكم على الهدف' : '🔁 لم تحقق الهدف بعد — لنتدرّب معًا');"
          " box.innerHTML += '<hr><p><b>محك تحقق الهدف:</b> 4 من 5 مقارنات صحيحة في نشاط الواقع المعزز + إجابة صحيحة عن هذا السؤال خلال محاولتين.</p><p>نتيجتك في النشاط: <b>' + (act ? act.correct + ' / ' + act.total : 'لم يُسجَّل بعد') + '</b> — محاولاتك هنا: <b>' + r.tries + '</b></p><p class=\"big\"><b>' + lvl + '</b></p>'"
          " + ((okAct && okQ) ? '' : '<details open><summary><b>خطة الدعم</b></summary><ol>" + sup.replace("'", "\\'") + "</ol><p><a class=\"btn ghost small\" href=\"../goal360/\">🛖 أعد جولة الدكان 360°</a> <a class=\"btn ghost small\" href=\"../goal/\">🔍 أعد مهام الواقع المعزز</a></p></details>'); }")
    page = f"""<!DOCTYPE html>
<html lang="ar" dir="rtl"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{TITLES[key]} — دانة وبحر المادة</title>
<link rel="stylesheet" href="../assets/css/theme.css"></head>
<body>
<header class="topbar"><div class="row"><a class="brand" href="../">🐚 دانة وبحر المادة</a><span class="pill {PILL[key]}">{TITLES[key]}</span></div></header>
<main class="wrap">
  <div id="dana"></div>
  <div id="q"></div>
  <div class="card foam" id="result" hidden></div>
  <nav class="nav-paths">
    <a class="btn ghost small" href="../path1/">🏖️ الساحل</a><a class="btn ghost small" href="../path2/">⚓ الهِير</a>
    <a class="btn ghost small" href="../path3/">🐠 الأعماق</a><a class="btn ghost small" href="../goal360/">🔍 نشاط الهدف</a>
  </nav>
</main>
<footer class="footer">TCIT419 — دانة وبحر المادة</footer>
<script src="../assets/js/ui.js"></script>
<script>
const Q = {json.dumps(q, ensure_ascii=False)};
DANA.danaSays(document.getElementById('dana'), 'سؤال واحد فقط! اقرأه جيدًا، ولك أن تحاول أكثر من مرة. بعد كل إجابة سأخبرك <b>لماذا</b>.');
DANA.mcq(document.getElementById('q'), Q, r => {{
  const box = document.getElementById('result'); box.hidden = false;
  const rec = DANA.store.get()['assess_{key}'] || {{tries:0}};
  rec.tries++; if (r.correct) rec.passed = true; DANA.store.set('assess_{key}', rec);
  box.innerHTML = r.correct
    ? '<b>جوانب النجاح:</b> وصلت إلى الإجابة الصحيحة' + (r.tries===1 ? ' من المحاولة الأولى 🌟🌟🌟' : (' في المحاولة رقم ' + r.tries + ' 🌟🌟')) + '.<br><b>للتحسين:</b> ' + (r.tries===1 ? 'استمر! جرّب أن تشرح السبب لزميلك.' : 'راجع التغذية الراجعة للبدائل التي اخترتها سابقًا لتتأكد من فهم سبب خطئها.')
    : '<b>تحتاج إلى تحسين:</b> اقرأ التغذية الراجعة جيدًا ثم حاول مجددًا.' + (r.tries>=2 ? ' يمكنك أيضًا مراجعة النشاط من الزر أدناه.' : '');
  {VERDICT}
}});
</script>
</body></html>"""
    with open(os.path.join(SITE, "assess", key + ".html"), "w", encoding="utf-8") as f:
        f.write(page)
print("site data + assess pages built")
