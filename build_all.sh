#!/usr/bin/env bash
# يعيد بناء كل المخرجات وينظمها في المجلدات 00–13.
# الاستخدام: [GFORM_URL="رابط نموذج Google"] ./build_all.sh https://USER.github.io/REPO/
set -e
cd "$(dirname "$0")"
BASE="${1:-}"
if [ -z "${GFORM_URL:-}" ] && [ -f gform_url.txt ]; then export GFORM_URL="$(tr -d '[:space:]' < gform_url.txt)"; fi
TPL="00_تعليمات_المشروع_وقائمة_التحقق/نموذج_خطة_الدرس_الأصلي.docx"
python3 build_site.py
python3 tools/build_gas.py "$BASE"
python3 build_plan.py "$TPL" "$BASE"
cp docs/خطة_الدرس_*.pdf site/lesson-plan.pdf
cp docs/خطة_الدرس_*.docx site/lesson-plan.docx
pdftoppm -r 80 -png -f 1 -l 1 -singlefile docs/خطة_الدرس_*.pdf docs/screens/15_plan
rm -f dist/*.epub
python3 build_epub.py "$BASE"
python3 tools/book_to_word.py 2>/dev/null | grep saved
python3 build_docs.py "$BASE"
python3 organize.py "$BASE"
(cd 12_التحكيم_الذاتي && pandoc تقرير_التحكيم_الذاتي.md -o تقرير_التحكيم_الذاتي.docx)
python3 tools/consistency.py | tail -1
ls -la dist/*.epub docs/*.docx docs/*.pdf
