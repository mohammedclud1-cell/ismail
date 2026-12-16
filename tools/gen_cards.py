# -*- coding: utf-8 -*-
"""يولّد بطاقات الواقع المعزز الأربع بصيغة SVG (غنية بالتفاصيل ليسهل تتبعها بالكاميرا)."""
import random, os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from content import AR_OBJECTS

OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "site", "markers", "cards")
os.makedirs(OUT, exist_ok=True)
W, H = 600, 840
PAL = ["#0B3C5D", "#1D7A8C", "#4FB3BF", "#FF7A59", "#E8B53A", "#8A5A3B", "#16324A", "#F4E4C1"]

ILL = {
 "balloon": '''<ellipse cx="300" cy="380" rx="120" ry="150" fill="#FF7A59" stroke="#16324A" stroke-width="8"/>
   <ellipse cx="255" cy="320" rx="28" ry="50" fill="#fff" opacity=".7" transform="rotate(-20 255 320)"/>
   <path d="M288 528 l12 -14 l12 14 z" fill="#d85f42" stroke="#16324A" stroke-width="5"/>
   <path d="M300 530 C270 580 330 610 290 660" stroke="#16324A" stroke-width="6" fill="none"/>''',
 "sponge": '''<rect x="160" y="250" width="280" height="260" rx="40" fill="#E8B53A" stroke="#16324A" stroke-width="8"/>
   ''' + "".join(f'<ellipse cx="{x}" cy="{y}" rx="{r}" ry="{int(r*0.8)}" fill="#b58717"/>' for x, y, r in
                 [(210,300,18),(270,290,10),(340,310,22),(400,290,12),(220,380,12),(300,360,26),(390,380,16),(240,450,22),(330,450,12),(400,460,20),(290,420,9),(360,420,8)]),
 "stone": '''<path d="M170 420 L200 300 L290 250 L400 270 L450 360 L430 470 L330 520 L220 500 Z" fill="#7d8790" stroke="#16324A" stroke-width="8"/>
   <path d="M250 320 L300 380 L280 440 M350 300 L380 380 L420 400" stroke="#4d565e" stroke-width="6" fill="none"/>
   ''' + "".join(f'<circle cx="{x}" cy="{y}" r="5" fill="#5a636b"/>' for x, y in [(230,360),(330,330),(370,450),(260,470),(410,330),(310,480)]) +
   '<path d="M290 250 C300 200 330 190 340 170" stroke="#d6c59a" stroke-width="8" fill="none"/>',
 "iron": '''<defs><radialGradient id="ig" cx="35%" cy="30%" r="70%"><stop offset="0" stop-color="#e5e9ec"/><stop offset=".45" stop-color="#7a8892"/><stop offset="1" stop-color="#2c353c"/></radialGradient></defs>
   <circle cx="300" cy="390" r="95" fill="url(#ig)" stroke="#16324A" stroke-width="8"/>
   <ellipse cx="268" cy="350" rx="22" ry="14" fill="#fff" opacity=".8"/>''',
}

def card(oid, name, idx, seed):
    rnd = random.Random(seed)
    parts = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">',
             f'<rect width="{W}" height="{H}" fill="#FFFBF2"/>']
    # خلفية نقشية عشوائية (تختلف لكل بطاقة) تعطي نقاط تتبع كثيرة
    for _ in range(170):
        x, y = rnd.randint(30, W - 30), rnd.randint(130, H - 150)
        c = rnd.choice(PAL); s = rnd.randint(8, 26); k = rnd.random()
        if k < .35:
            parts.append(f'<polygon points="{x},{y-s} {x+s},{y+s} {x-s},{y+s}" fill="{c}" opacity=".85" transform="rotate({rnd.randint(0,359)} {x} {y})"/>')
        elif k < .65:
            parts.append(f'<circle cx="{x}" cy="{y}" r="{s//2+3}" fill="{c}" opacity=".8"/>')
        else:
            parts.append(f'<rect x="{x}" y="{y}" width="{s}" height="{s//2+4}" fill="{c}" opacity=".85" transform="rotate({rnd.randint(0,89)} {x} {y})"/>')
    # هالة بيضاء خلف الرسم
    parts.append('<circle cx="300" cy="390" r="215" fill="#FFFBF2" opacity=".72"/>')
    parts.append(ILL[oid])
    # إطار وزخرفة
    parts.append(f'<rect x="10" y="10" width="{W-20}" height="{H-20}" rx="28" fill="none" stroke="#0B3C5D" stroke-width="14"/>')
    parts.append(f'<rect x="10" y="10" width="{W-20}" height="110" rx="28" fill="#0B3C5D"/>')
    parts.append('<text x="300" y="80" font-family="Baloo Bhaijaan 2, Tajawal" font-weight="800" font-size="46" fill="#FFFBF2" text-anchor="middle" direction="rtl">ميزان الطوّاش السحري</text>')
    parts.append(f'<rect x="40" y="{H-140}" width="{W-80}" height="100" rx="24" fill="#E8B53A" stroke="#16324A" stroke-width="5"/>')
    parts.append(f'<text x="300" y="{H-75}" font-family="Baloo Bhaijaan 2, Tajawal" font-weight="800" font-size="50" fill="#0B3C5D" text-anchor="middle" direction="rtl">{name}</text>')
    parts.append(f'<circle cx="75" cy="{H-90}" r="34" fill="#0B3C5D"/><text x="75" y="{H-76}" font-family="Tajawal" font-weight="700" font-size="40" fill="#fff" text-anchor="middle">{idx}</text>')
    parts.append('</svg>')
    return "\n".join(parts)

for i, (oid, name, m, v, col) in enumerate(AR_OBJECTS, 1):
    with open(os.path.join(OUT, f"{i}_{oid}.svg"), "w", encoding="utf-8") as f:
        f.write(card(oid, name, i, 1000 + i * 77))
print("cards:", sorted(os.listdir(OUT)))
