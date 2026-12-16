# -*- coding: utf-8 -*-
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from content import diagnostic, PRIOR
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
qs = diagnostic()
os.makedirs(f"{ROOT}/site/assets/img", exist_ok=True)
# صفحات HTML صغيرة لتحويل صور الأسئلة إلى PNG
for q in qs:
    if q["img"]:
        open(f"{ROOT}/site/assets/img/q{q['n']}.html", "w", encoding="utf-8").write(f'<html><body style="margin:0;background:#fff;display:inline-block">{q["img"]}</body></html>')
data = [dict(n=q["n"], skill=q["skill"], diff=q["diff"], stem=q["stem"], options=q["options"], correct=q["correct"], why=q["why"], img=bool(q["img"])) for q in qs]
gs = r'''/**
 * إنشاء الاختبار التشخيصي «فحص الغوّاص» تلقائيًا في Google Forms
 * مشروع «دانة وبحر المادة» — TCIT419
 * الخطوات: script.google.com ← مشروع جديد ← الصق هذا الكود ← عدّل SITE_URL ← اختر createDiagnosticForm ← تشغيل ← امنح الأذونات.
 * سيظهر في السجل (Execution log) رابط النموذج للتلاميذ ورابط التحرير.
 */
const SITE_URL = 'https://ضع-رابط-موقعك-هنا/'; // مثال: https://USERNAME.github.io/dana-matter/  (لصور الأسئلة وروابط المسارات)
const QUESTIONS = __DATA__;

function createDiagnosticForm() {
  const form = FormApp.create('🤿 فحص الغوّاص — الاختبار التشخيصي | المادة وقياسها (الصف الثالث)');
  form.setIsQuiz(true);
  form.setDescription('قبل أن نغوص مع دانة… أجب عن 20 سؤالًا. لكل سؤال 5 درجات (المجموع 100).\n' +
    'بعد الإرسال اضغط «عرض النتيجة» لتعرف درجتك، ثم ادخل المسار المناسب:\n' +
    '🏖️ أقل من 25 درجة ← مسار الساحل: ' + SITE_URL + 'path1/\n' +
    '⚓ من 25 إلى 75 درجة ← مسار الهِير: ' + SITE_URL + 'path2/\n' +
    '🐠 أكثر من 75 درجة ← مسار الأعماق: ' + SITE_URL + 'path3/');
  form.setCollectEmail(false);
  form.setLimitOneResponsePerUser(false);
  form.setShowLinkToRespondAgain(true);
  form.setProgressBar(true);
  form.setPublishingSummary(false);
  form.setConfirmationMessage('شكرًا يا غوّاص! 🌊 اضغط «عرض النتيجة» لمعرفة درجتك.\n' +
    '🏖️ أقل من 25 ← ' + SITE_URL + 'path1/\n⚓ من 25 إلى 75 ← ' + SITE_URL + 'path2/\n🐠 أكثر من 75 ← ' + SITE_URL + 'path3/');
  form.addTextItem().setTitle('اسمك (اختياري)').setRequired(false);
  const letters = ['أ', 'ب', 'ج', 'د'];
  QUESTIONS.forEach(q => {
    if (q.img && SITE_URL.indexOf('ضع') === -1) {
      try {
        const blob = UrlFetchApp.fetch(SITE_URL + 'assets/img/q' + q.n + '.png').getBlob();
        form.addImageItem().setImage(blob).setTitle('صورة السؤال ' + q.n);
      } catch (e) { Logger.log('تعذر جلب صورة السؤال ' + q.n + ': ' + e); }
    }
    const item = form.addMultipleChoiceItem();
    item.setTitle(q.n + ') ' + q.stem).setPoints(5).setRequired(true);
    item.setChoices(q.options.map((o, k) => item.createChoice(letters[k] + ') ' + o, k === q.correct)));
    item.setFeedbackForCorrect(FormApp.createFeedback().setText('✔️ أحسنت! ' + q.why).build());
    item.setFeedbackForIncorrect(FormApp.createFeedback().setText('💡 ' + q.why).build());
    item.setHelpText('المهارة الفرعية ' + q.skill + ' • المستوى: ' + q.diff);
  });
  try { if (form.setPublished) form.setPublished(true); } catch (e) { Logger.log('انشر النموذج يدويًا من زر Publish: ' + e); }
  Logger.log('رابط الاختبار للتلاميذ: ' + form.getPublishedUrl());
  Logger.log('رابط التحرير: ' + form.getEditUrl());
}
'''.replace("__DATA__", json.dumps(data, ensure_ascii=False, indent=1))
BASE = (sys.argv[1] if len(sys.argv) > 1 else "").strip().rstrip("/")
if BASE: gs = gs.replace("https://ضع-رابط-موقعك-هنا/", BASE + "/")
open(f"{ROOT}/google-forms/create_diagnostic_form.gs", "w", encoding="utf-8").write(gs)
print("gas written,", sum(1 for q in qs if q["img"]), "image questions")
