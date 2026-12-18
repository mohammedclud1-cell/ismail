# -*- coding: utf-8 -*-
"""يحوّل الكتاب الإلكتروني إلى ملفي Word: (1) كامل بالنصوص والصور والروابط، (2) نصوص فقط بلا روابط ولا صور.
يضيف أسئلة الاختبار التشخيصي والتقييمات (التي يعرضها الكتاب تفاعليًا) نصًّا كاملًا."""
import os, re, json, sys, subprocess, copy
from bs4 import BeautifulSoup
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EP = os.path.join(ROOT, "dist", "_epub", "OEBPS")
WORK = os.path.join(ROOT, "dist", "_word"); os.makedirs(WORK, exist_ok=True)
OUT = os.path.join(ROOT, "docs")
s = open(os.path.join(EP, "js/data.js"), encoding="utf-8").read()
s = json.loads(s[s.index("=") + 1:].rstrip().rstrip(";")) if "\\u" not in s[:50] else None
if s is None:
    raw = open(os.path.join(EP, "js/data.js"), encoding="utf-8").read(); s = json.loads(raw[raw.index("=") + 1:].rstrip().rstrip(";"))
DATA = s
PAGES = sorted(f for f in os.listdir(os.path.join(EP, "text")) if f.endswith(".xhtml"))
LET = "أبجد"

# ---------- رسم كل SVG إلى PNG بمتصفح Chromium ----------
SVGS = {}
def svg_png(svg_html):
    if svg_html in SVGS: return SVGS[svg_html]
    f = os.path.join(WORK, f"svg_{len(SVGS)+1:02d}.png"); SVGS[svg_html] = f; return f
def render_svgs():
    jobs = [{"svg": k, "out": v} for k, v in SVGS.items() if not os.path.exists(v)]
    if not jobs: return
    jf = os.path.join(WORK, "svg_jobs.json"); json.dump(jobs, open(jf, "w", encoding="utf-8"), ensure_ascii=False)
    js = os.path.join(WORK, "svg_render.js")
    open(js, "w").write("""const {chromium}=require('playwright');const fs=require('fs');
(async()=>{const jobs=JSON.parse(fs.readFileSync(process.argv[2],'utf8'));const b=await chromium.launch();const p=await b.newPage({deviceScaleFactor:2});
for(const j of jobs){await p.setContent('<html dir="rtl"><body style="margin:0;background:#fff;font-family:Tajawal,sans-serif"><div id="w" style="display:inline-block;padding:4px">'+j.svg+'</div></body></html>');
await p.waitForTimeout(80);await (await p.$('#w')).screenshot({path:j.out});}await b.close();})();""")
    subprocess.run(["node", js, jf], check=True, cwd=WORK)

def qhtml(stem, img, opts, extra, full):
    h = f"<p><b>{stem}</b></p>"
    if img and full:
        if img.lstrip().startswith("<svg"): h += f'<p><img src="{svg_png(img)}" width="{re.search(r"width=.(\\d+)", img).group(1) if re.search(r"width=.(\\d+)", img) else 240}"/></p>'
        else: h += img
    elif img and not img.lstrip().startswith("<svg"): h += img  # جدول بيانات السؤال نصّ لا صورة
    h += "<ol type='a'>" if False else ""
    h += "".join(f"<p>{LET[i]}) {o}</p>" for i, o in enumerate(opts))
    return h + extra

def diag_block(full):
    h = "<h2>أسئلة الاختبار التشخيصي «فحص الغوّاص» (20 سؤالًا × 5 درجات = 100)</h2>"
    for q in DATA["questions"]:
        h += f"<h3>السؤال {q['n']} — المهارة {q['skill']} — {q['diff']}</h3>"
        h += qhtml(q["stem"], q["img"], q["options"], f"<p><i>الإجابة الصحيحة: ({q['letter']}) {q['options'][q['correct']]} — {q['why']}</i></p>", full)
    h += "<p><b>التوجيه:</b> أقل من 25 درجة ← المسار المنخفض «الساحل»؛ من 25 إلى 75 ← المسار المتوسط «الهِير»؛ أكثر من 75 ← المسار المرتفع «الأعماق».</p>"
    return h

def assess_block(key, full):
    a = DATA["assess"][key]
    fb = "".join(f"<p>• ({LET[i]}) {'✔ صحيحة' if o['ok'] else '✘ خاطئة'}: {o['fb']}</p>" for i, o in enumerate(a["options"]))
    return ("<h2>سؤال التقييم</h2>" + qhtml(a["stem"], a["img"], [o["t"] for o in a["options"]],
            f"<p><b>تلميح:</b> {a['hint']}</p><p><b>التغذية الراجعة لكل بديل:</b></p>{fb}", full))

URL = re.compile(r"\s*(استُرجع في [^<]*? من\s*)?https?://[^\s<\"']+")
def page_html(fn, full):
    soup = BeautifulSoup(open(os.path.join(EP, "text", fn), encoding="utf-8").read(), "lxml")
    body = soup.body
    for t in body.select("script, button.say, div.nav, div.nav2"): t.decompose()
    q = body.find(id="quiz")
    if q: q.replace_with(BeautifulSoup(diag_block(full), "lxml").body)
    for a in body.select("div.assess"):
        a.replace_with(BeautifulSoup(assess_block(a["data-key"], full), "lxml").body)
    for v in body.find_all("video"):
        v.replace_with(BeautifulSoup("<p><i>[فيديو توضيحي مضمّن في الكتاب: توقّع ← لاحظ ← فسّر، مدته 22 ثانية]</i></p>" if full else "", "lxml").body or "")
    for sv in body.find_all("svg"):
        if full:
            w = sv.get("width", "160"); img = soup.new_tag("img", src=svg_png(str(sv)), width=re.sub(r"\D", "", str(w)) or "160"); sv.replace_with(img)
        else: sv.decompose()
    for im in body.find_all("img"):
        if full:
            src = im.get("src", "")
            if src.startswith("../"): im["src"] = os.path.join(EP, src[3:])
            if "book_" in src or "cover" in src: im["width"] = "420"
            elif "qr_" in src: im["width"] = "130"
            elif "card_" in src: im["width"] = "140"
        else: im.decompose()
    if not full:
        for p in body.select("p.lnk, span.url"): p.decompose()
        for a in body.find_all("a"): a.unwrap()
        for t in body.find_all(string=URL): t.replace_with(URL.sub("", t))
    else:
        for pl in body.select("p.lnk"):
            a = pl.find("a"); u = pl.find("span", class_="url")
            if a and u:
                pl.replace_with(BeautifulSoup(f"<p>{a}</p><p>{u.get_text()}</p>", "lxml").body)
        for td in body.select("td.qr"):
            for u in td.select("p.url"): u.replace_with(BeautifulSoup(f"<p>{u.get_text()}</p>", "lxml").body)
        for a in body.find_all("a"):
            h = a.get("href", "")
            if h.endswith(".xhtml") or ".xhtml#" in h: a["href"] = "#" + h.split("#")[0].replace(".xhtml", "")
    for d in body.select("div.cover"):  # الغلاف صورة: في نسخة النص يُكتب عنوانه
        if not full: d.replace_with(BeautifulSoup("<h1>دانة وبحر المادة</h1><p>رحلة غوص لاكتشاف المادة وقياس كتلتها وحجمها — درس: المادة وقياسها</p>", "lxml").body)
    inner = "".join(str(c) for c in body.contents)
    return f'<div id="{fn.replace(".xhtml", "")}" class="page">{inner}</div>'

def build(full):
    if not full and False: pass
    pages = [p for p in PAGES if full or p != "20_qr.xhtml"]
    html = '<html lang="ar" dir="rtl"><head><meta charset="utf-8"/><title>دانة وبحر المادة</title></head><body>' + "".join(page_html(p, full) for p in pages) + "</body></html>"
    if full: render_svgs()
    name = "الكتاب_كاملًا_بالنصوص_والصور_والروابط" if full else "الكتاب_نصوص_فقط_بلا_روابط_ولا_صور"
    hf = os.path.join(WORK, name + ".html"); open(hf, "w", encoding="utf-8").write(html)
    out = os.path.join(OUT, name + ".docx")
    subprocess.run(["pandoc", hf, "-f", "html", "-t", "docx", "-o", out, "-M", "lang=ar", "-M", "dir=rtl", "-M", "title=دانة وبحر المادة — المادة وقياسها",
                    "--resource-path", EP], check=True)
    post(out, full); return out

ORDER = {
 "pPr": "pStyle keepNext keepLines pageBreakBefore framePr widowControl numPr suppressLineNumbers pBdr shd tabs suppressAutoHyphens kinsoku wordWrap overflowPunct topLinePunct autoSpaceDE autoSpaceDN bidi adjustRightInd snapToGrid spacing ind contextualSpacing mirrorIndents suppressOverlap jc textDirection textAlignment textboxTightWrap outlineLvl divId cnfStyle rPr sectPr pPrChange",
 "rPr": "rStyle rFonts b bCs i iCs caps smallCaps strike dstrike outline shadow emboss imprint noProof snapToGrid vanish webHidden color spacing w kern position sz szCs highlight u effect bdr shd fitText vertAlign rtl cs em lang eastAsianLayout specVanish oMath",
 "tblPr": "tblStyle tblpPr tblOverlap bidiVisual tblStyleRowBandSize tblStyleColBandSize tblW jc tblCellSpacing tblInd tblBorders shd tblLayout tblCellMar tblLook tblCaption tblDescription",
 "tcPr": "cnfStyle tcW gridSpan hMerge vMerge tcBorders shd noWrap tcMar textDirection tcFitText vAlign hideMark"}
def normalize(root):
    from docx.oxml.ns import qn
    for tag, seq in ORDER.items():
        rank = {qn("w:" + n): i for i, n in enumerate(seq.split())}
        for el in root.iter(qn("w:" + tag)):
            kids = list(el); seen = {}
            for k in kids: seen[k.tag] = k  # يُبقي آخر نسخة عند التكرار
            keep = [k for k in kids if seen.get(k.tag) is k]
            for k in kids: el.remove(k)
            for k in sorted(keep, key=lambda k: rank.get(k.tag, 999)): el.append(k)

def post(path, full):
    from docx import Document
    from docx.shared import Pt, Cm, RGBColor
    from docx.oxml.ns import qn
    from docx.oxml import OxmlElement
    from docx.enum.text import WD_BREAK
    d = Document(path)
    sec = d.sections[0]; sec.page_width, sec.page_height = Cm(21), Cm(29.7)
    for s_ in ("left_margin", "right_margin", "top_margin", "bottom_margin"): setattr(sec, s_, Cm(2))
    for st in d.styles:
        try:
            if st.type != 1: continue
            rpr = st.element.get_or_add_rPr(); f = rpr.find(qn("w:rFonts"))
            if f is None: f = OxmlElement("w:rFonts"); rpr.insert(0, f)
            f.set(qn("w:cs"), "Arial"); f.set(qn("w:ascii"), "Arial"); f.set(qn("w:hAnsi"), "Arial")
            for a in ("w:asciiTheme", "w:hAnsiTheme", "w:cstheme", "w:eastAsiaTheme"):
                if f.get(qn(a)) is not None: del f.attrib[qn(a)]
        except Exception: pass
    for nm, sz, col in (("Normal", 12, None), ("Body Text", 12, None), ("First Paragraph", 12, None), ("Compact", 12, None), ("Title", 24, "0B3C5D"), ("Heading 1", 18, "0B3C5D"), ("Heading 2", 15, "1D7A8C"), ("Heading 3", 13, "0B3C5D")):
        try:
            st = d.styles[nm]; st.font.size = Pt(sz); rpr = st.element.get_or_add_rPr()
            e = rpr.find(qn("w:szCs")); e = e if e is not None else OxmlElement("w:szCs"); e.set(qn("w:val"), str(sz * 2)); rpr.append(e)
            if col: st.font.color.rgb = RGBColor.from_string(col)
        except KeyError: pass
    body = d.element.body
    for p in body.iter(qn("w:p")):
        ppr = p.find(qn("w:pPr"))
        if ppr is None: ppr = OxmlElement("w:pPr"); p.insert(0, ppr)
        if ppr.find(qn("w:bidi")) is None: ppr.append(OxmlElement("w:bidi"))
        for r in p.iter(qn("w:r")):
            rpr = r.find(qn("w:rPr"))
            if rpr is None: rpr = OxmlElement("w:rPr"); r.insert(0, rpr)
            if rpr.find(qn("w:rtl")) is None: rpr.append(OxmlElement("w:rtl"))
            if rpr.find(qn("w:b")) is not None and rpr.find(qn("w:bCs")) is None: rpr.append(OxmlElement("w:bCs"))
            if rpr.find(qn("w:i")) is not None and rpr.find(qn("w:iCs")) is None: rpr.append(OxmlElement("w:iCs"))
    for t in d.tables:
        tp = t._tbl.tblPr
        if tp.find(qn("w:bidiVisual")) is None: tp.append(OxmlElement("w:bidiVisual"))
        b = OxmlElement("w:tblBorders")
        for side in ("top", "left", "bottom", "right", "insideH", "insideV"):
            e = OxmlElement(f"w:{side}"); e.set(qn("w:val"), "single"); e.set(qn("w:sz"), "4"); e.set(qn("w:color"), "8FB8BF"); b.append(e)
        old = tp.find(qn("w:tblBorders"))
        if old is not None: tp.remove(old)
        tp.append(b)
        w = tp.find(qn("w:tblW"))
        if w is None: w = OxmlElement("w:tblW"); tp.append(w)
        w.set(qn("w:type"), "pct"); w.set(qn("w:w"), "5000")
        for cell in t.rows[0].cells:
            sh = OxmlElement("w:shd"); sh.set(qn("w:fill"), "DDF0F2"); sh.set(qn("w:val"), "clear"); cell._tc.get_or_add_tcPr().append(sh)
    # الصور: حد أقصى للعرض 15 سم
    from docx.shared import Emu
    for ish in d.inline_shapes:
        mx = Cm(15)
        if ish.width > mx: r = mx / ish.width; ish.width = int(ish.width * r); ish.height = int(ish.height * r)
    # كل صفحة من صفحات الكتاب تبدأ في صفحة جديدة (قبل كل عنوان من المستوى الأول عدا الأول)
    first = True
    for p in d.paragraphs:
        if p.style.name in ("Heading 1",):
            if first: first = False; continue
            p.paragraph_format.page_break_before = True
    # سطر الرابط وحده: من اليسار إلى اليمين حتى لا تنقلب الشرطة
    for p in body.iter(qn("w:p")):
        txt = "".join(t.text or "" for t in p.iter(qn("w:t"))).strip()
        if re.fullmatch(r"https?://\S+", txt):
            ppr = p.find(qn("w:pPr")); b = ppr.find(qn("w:bidi"))
            if b is not None: ppr.remove(b)
            jc = ppr.find(qn("w:jc")); jc = jc if jc is not None else OxmlElement("w:jc")
            if jc.getparent() is None: ppr.append(jc)
            jc.set(qn("w:val"), "left")
            for r in p.iter(qn("w:rtl")): r.getparent().remove(r)
    # سلامة البنية لبرنامج Word: لا صفوف فارغة، وترتيب العناصر حسب مواصفة OOXML
    for tr in list(body.iter(qn("w:tr"))):
        if tr.find(qn("w:tc")) is None: tr.getparent().remove(tr)
    for tb in list(body.iter(qn("w:tbl"))):
        if tb.find(qn("w:tr")) is None: tb.getparent().remove(tb)
    normalize(d.element.body); normalize(d.styles.element)
    # عنوان الملف
    for p in d.paragraphs:
        if p.style.name == "Title": p.alignment = 1
    d.save(path)

if __name__ == "__main__":
    for full in (True, False): print("saved", build(full))
