/* أدوات مشتركة لكل وسائل مشروع «دانة وبحر المادة» */
(function () {
  "use strict";

  // شخصية «دانة»: لؤلؤة صغيرة داخل محارة، تضع «الفطام» (مشبك أنف الغوّاص البحريني)
  const DANA_SVG = `
<svg viewBox="0 0 120 120" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="دانة">
  <defs>
    <radialGradient id="pg" cx="38%" cy="32%" r="70%"><stop offset="0" stop-color="#fff"/><stop offset=".6" stop-color="#f1ece2"/><stop offset="1" stop-color="#cfc4ad"/></radialGradient>
    <linearGradient id="sh" x1="0" x2="0" y1="0" y2="1"><stop offset="0" stop-color="#9fd7dc"/><stop offset="1" stop-color="#1D7A8C"/></linearGradient>
  </defs>
  <path d="M10 78 Q60 128 110 78 Q60 96 10 78Z" fill="url(#sh)" stroke="#0B3C5D" stroke-width="3"/>
  <path d="M14 74 Q60 6 106 74" fill="none" stroke="#0B3C5D" stroke-width="3" opacity=".35"/>
  <circle cx="60" cy="58" r="30" fill="url(#pg)" stroke="#0B3C5D" stroke-width="3"/>
  <circle cx="49" cy="54" r="4.5" fill="#0B3C5D"/><circle cx="71" cy="54" r="4.5" fill="#0B3C5D"/>
  <circle cx="50.5" cy="52.5" r="1.4" fill="#fff"/><circle cx="72.5" cy="52.5" r="1.4" fill="#fff"/>
  <path d="M50 70 Q60 78 70 70" fill="none" stroke="#0B3C5D" stroke-width="3" stroke-linecap="round"/>
  <rect x="55" y="58" width="10" height="6" rx="3" fill="#8A5A3B" stroke="#0B3C5D" stroke-width="1.5"/>
  <circle cx="42" cy="64" r="4" fill="#FF7A59" opacity=".45"/><circle cx="78" cy="64" r="4" fill="#FF7A59" opacity=".45"/>
</svg>`;

  // ---------- الصوت: نطق عربي عبر المتصفح + مؤثرات بسيطة ----------
  let arVoice = null;
  function pickVoice() {
    if (!("speechSynthesis" in window)) return;
    const vs = speechSynthesis.getVoices();
    arVoice = vs.find(v => /^ar/i.test(v.lang)) || null;
  }
  if ("speechSynthesis" in window) { pickVoice(); speechSynthesis.onvoiceschanged = pickVoice; }

  function say(text) {
    if (!("speechSynthesis" in window)) return false;
    try {
      speechSynthesis.cancel();
      const u = new SpeechSynthesisUtterance(text);
      u.lang = arVoice ? arVoice.lang : "ar-SA";
      if (arVoice) u.voice = arVoice;
      u.rate = 0.9; u.pitch = 1.15;
      speechSynthesis.speak(u);
      return true;
    } catch (e) { return false; }
  }

  let actx = null;
  function tone(freq, dur, type = "sine", when = 0, vol = 0.15) {
    try {
      actx = actx || new (window.AudioContext || window.webkitAudioContext)();
      const o = actx.createOscillator(), g = actx.createGain();
      o.type = type; o.frequency.value = freq;
      g.gain.setValueAtTime(vol, actx.currentTime + when);
      g.gain.exponentialRampToValueAtTime(0.001, actx.currentTime + when + dur);
      o.connect(g).connect(actx.destination);
      o.start(actx.currentTime + when); o.stop(actx.currentTime + when + dur);
    } catch (e) {}
  }
  const sfx = {
    ok() { tone(660, .15, "triangle"); tone(880, .2, "triangle", .12); tone(1175, .25, "triangle", .24); },
    no() { tone(220, .25, "sawtooth", 0, .08); },
    pop() { tone(900, .08, "sine"); },
    splash() { for (let i = 0; i < 6; i++) tone(300 + Math.random() * 500, .12, "sine", i * .03, .05); },
    clink() { tone(1500, .1, "triangle"); tone(1900, .08, "triangle", .05); }
  };

  function confetti(n = 60) {
    const box = document.createElement("div"); box.className = "confetti";
    const cols = ["#E8B53A", "#FF7A59", "#4FB3BF", "#fff", "#1D7A8C"];
    for (let i = 0; i < n; i++) {
      const s = document.createElement("i");
      s.style.left = Math.random() * 100 + "vw";
      s.style.background = cols[i % cols.length];
      s.style.animationDelay = Math.random() * .6 + "s";
      box.appendChild(s);
    }
    document.body.appendChild(box); setTimeout(() => box.remove(), 2600);
  }

  // ---------- فقاعة دانة مع زر الاستماع ----------
  function danaSays(el, html, plain) {
    el.innerHTML = `<div class="dana"><div class="avatar">${DANA_SVG}</div>
      <div class="bubble"><button class="speak say" type="button" aria-label="استمع">🔊</button><div class="txt">${html}</div></div></div>`;
    const t = plain || el.querySelector(".txt").textContent;
    el.querySelector(".speak").onclick = () => say(t);
  }

  // ---------- حفظ التقدم محليًا (بدون تسجيل دخول) ----------
  const KEY = "dana_matter_progress_v1";
  const store = {
    get() { try { return JSON.parse(localStorage.getItem(KEY)) || {}; } catch (e) { return {}; } },
    set(k, v) { const s = store.get(); s[k] = v; try { localStorage.setItem(KEY, JSON.stringify(s)); } catch (e) {} }
  };

  // ---------- سؤال اختيار من متعدد بتغذية راجعة مفصلة لكل بديل ----------
  // q = {stem, img?, options:[{t, ok, fb}], hint, review?:{href,label}}
  function mcq(container, q, onDone) {
    let tries = 0, done = false;
    container.innerHTML = `
      <div class="card">
        <h3>${q.stem}</h3>${q.img ? `<div class="center">${q.img}</div>` : ""}
        <div class="opts">${q.options.map((o, i) => `<button class="opt" data-i="${i}" type="button">${o.t}</button>`).join("")}</div>
        <div class="fb"></div>
        <div class="after hidden" style="margin-top:10px;display:flex;gap:8px;flex-wrap:wrap"></div>
      </div>`;
    const fb = container.querySelector(".fb"), after = container.querySelector(".after");
    container.querySelectorAll(".opt").forEach(b => b.onclick = () => {
      if (done) return;
      const o = q.options[+b.dataset.i]; tries++;
      if (o.ok) {
        done = true; b.classList.add("right"); sfx.ok(); confetti();
        fb.className = "fb ok show";
        fb.innerHTML = "✔️ أحسنت! " + o.fb + (tries > 1 ? "<br><small>وصلت للإجابة بعد محاولة جديدة — هذا هو التعلّم الحقيقي 💪</small>" : "");
        after.classList.remove("hidden");
        after.innerHTML = q.next ? `<a class="btn gold" href="${q.next.href}">${q.next.label}</a>` : "";
        onDone && onDone({ correct: true, tries });
      } else {
        b.classList.add("wrong"); b.disabled = true; sfx.no();
        fb.className = "fb " + (tries >= 2 ? "hint" : "no") + " show";
        fb.innerHTML = "✖️ " + o.fb + (tries >= 2 && q.hint ? `<br>💡 تلميح: ${q.hint}` : "<br>حاول مرة أخرى.");
        if (tries >= 2 && q.review) {
          after.classList.remove("hidden");
          after.innerHTML = `<a class="btn ghost small" href="${q.review.href}">${q.review.label}</a>`;
        }
        onDone && onDone({ correct: false, tries });
      }
    });
  }

  window.DANA = { DANA_SVG, say, sfx, confetti, danaSays, store, mcq };
})();
