# -*- coding: utf-8 -*-
"""قائمة موحّدة بكل روابط المشروع، وتوليد رمز QR لكل رابط (يستعملها الكتاب والتوثيق والخطة)."""
import os
ROOT = os.path.dirname(os.path.abspath(__file__))
EPUB_URL = "https://github.com/mohammedclud1-cell/ismail/raw/main/dist/Dana_Matter_TCIT419_Ismail_Alqashar.epub"
ITEMS = [("", "🏠", "الصفحة الرئيسة للرحلة"), ("diagnostic/", "🤿", "الاختبار التشخيصي (فحص الغوّاص)"),
         ("path1/", "🏖️", "المسار المنخفض: الساحل"), ("path2/", "⚓", "المسار المتوسط: الهِير"), ("path3/", "🐠", "المسار المرتفع: الأعماق 360°/VR"),
         ("goal360/", "🛖", "نشاط الهدف: دكان الطوّاش 360°"), ("goal/", "🔍", "نشاط الهدف: الواقع المعزز WebAR"), ("markers/", "🃏", "بطاقات الواقع المعزز"),
         ("assess/low.html", "📝", "تقييم المسار المنخفض"), ("assess/mid.html", "📝", "تقييم المسار المتوسط"), ("assess/high.html", "📝", "تقييم المسار المرتفع"),
         ("assess/goal.html", "🎯", "تقييم الهدف وخطة الدعم"), ("lesson-plan.pdf", "📄", "خطة الدرس PDF"), ("lesson-plan.docx", "📝", "خطة الدرس Word"), (EPUB_URL, "📚", "تنزيل الكتاب الإلكتروني EPUB")]

def links(base):
    base = base.rstrip("/") + "/"
    return [(p if p.startswith("http") else base + p, ic, t) for p, ic, t in ITEMS]

def make(base, out=os.path.join(ROOT, "assets_build", "qr")):
    """يولّد qr_01.png … ويعيد [(url, icon, title, png_path)]."""
    import segno
    os.makedirs(out, exist_ok=True)
    res = []
    for i, (u, ic, t) in enumerate(links(base)):
        f = os.path.join(out, f"qr_{i+1:02d}.png")
        segno.make(u, error="m", micro=False).save(f, scale=8, border=3, dark="#0B3C5D")
        res.append((u, ic, t, f))
    return res

def docx_table(d, base, title=None, cols=3, img_cm=3.6):
    """يضيف إلى مستند Word صفحة جديدة فيها جدول رموز QR مع اسم كل رابط ورابطه."""
    from docx.shared import Pt, Cm, RGBColor
    from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
    from docx.oxml.ns import qn
    from docx.oxml import OxmlElement
    def _rtl(p):
        pPr = p._p.get_or_add_pPr()
        if pPr.find(qn("w:bidi")) is None: pPr.append(OxmlElement("w:bidi"))
    def _run(p, t, bold=False, size=10, color=None, rtl=True):
        r = p.add_run(t); r.bold = bold; r.font.size = Pt(size)
        r.font.name = "Calibri"; r._element.get_or_add_rPr().get_or_add_rFonts().set(qn("w:cs"), "Sakkal Majalla")
        if rtl: r._element.get_or_add_rPr().append(OxmlElement("w:rtl"))
        if bold: r._element.get_or_add_rPr().append(OxmlElement("w:bCs"))
        r._element.get_or_add_rPr().append(_sz(size))
        if color: r.font.color.rgb = RGBColor.from_string(color)
        return r
    def _sz(size):
        e = OxmlElement("w:szCs"); e.set(qn("w:val"), str(int(size * 2))); return e
    pb = d.add_paragraph(); pb.add_run().add_break(WD_BREAK.PAGE)
    if title:
        h = d.add_paragraph(); _rtl(h); h.alignment = WD_ALIGN_PARAGRAPH.CENTER; _run(h, title, True, 15, "0B3C5D")
        n = d.add_paragraph(); _rtl(n); n.alignment = WD_ALIGN_PARAGRAPH.CENTER
        _run(n, "وجّه كاميرا الجوال إلى الرمز لفتح الرابط مباشرة. الروابط مجانية ولا تحتاج إلى تسجيل دخول.", False, 10, "47657A")
    items = make(base)
    rows = (len(items) + cols - 1) // cols
    tb = d.add_table(rows=rows, cols=cols); tb.style = "Table Grid"
    tp = tb._tbl.tblPr; bv = OxmlElement("w:bidiVisual"); tp.append(bv)
    for i, (u, ic, t, f) in enumerate(items):
        c = tb.rows[i // cols].cells[i % cols]
        p = c.paragraphs[0]; p.alignment = WD_ALIGN_PARAGRAPH.CENTER; p.add_run().add_picture(f, width=Cm(img_cm))
        q = c.add_paragraph(); _rtl(q); q.alignment = WD_ALIGN_PARAGRAPH.CENTER; _run(q, f"{i+1}. {t}", True, 9.5)
        q.paragraph_format.space_after = Pt(0)
        l = c.add_paragraph(); l.alignment = WD_ALIGN_PARAGRAPH.CENTER; _run(l, u, False, 7, "1D7A8C", rtl=False)
    return tb
