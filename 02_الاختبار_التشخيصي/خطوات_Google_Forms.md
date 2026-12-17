# إنشاء الاختبار على Google Forms (آليًا)

1. افتح https://script.google.com بحسابك ← **New project**.
2. الصق محتوى `create_diagnostic_form.gs` (في هذا المجلد).
3. عدّل السطر `SITE_URL` إلى رابط الموقع المنشور: `https://mohammedclud1-cell.github.io/ismail/` (لجلب صور الأسئلة 2، 12، 14، 16، 17، 19).
4. اختر الدالة `createDiagnosticForm` ← **Run** ← اسمح بالأذونات.
5. من **Execution log** انسخ رابط النموذج (للتلاميذ) ورابط التحرير.
6. في إعدادات النموذج تأكد من: Make this a quiz = مفعّل • Restrict to users in organization = معطّل • Collect email = معطّل (حتى لا يُطلب تسجيل دخول التلميذ) • Release grade = Immediately.
7. أعد البناء: `GFORM_URL="رابط النموذج" ./build_all.sh https://mohammedclud1-cell.github.io/ismail/`.
8. 📷 التقط لقطتين للتوثيق: النموذج مفتوحًا (سؤال مصوّر)، ونتيجة إرسال تجريبي بحسابك.

**رابط النموذج الحالي:** لم يُنشأ بعد — مطلوب (طلب أستاذ المقرر Google Forms). النسخة الاحتياطية على الموقع: https://mohammedclud1-cell.github.io/ismail/diagnostic/
