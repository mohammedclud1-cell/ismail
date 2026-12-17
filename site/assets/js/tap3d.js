/* لمس الأجسام ثلاثية الأبعاد على الجوال (iPhone/Android) دون الاعتماد على مؤشر A-Frame.
   يحسب الشعاع من نقطة اللمس مباشرة، ويرسل حدث click إلى الجسم الذي تحت الإصبع. */
(function () {
  const touch = ('ontouchstart' in window) || navigator.maxTouchPoints > 0;
  if (!touch) return;
  const SKIP = 'button, a, select, input, textarea, label, #panel, #intro, header, .hud, .chips, .a-enter-vr, .a-modal, .a-dialog';
  function shown(o) { for (; o; o = o.parent) if (!o.visible) return false; return true; }
  function init(scene) {
    const THREE = AFRAME.THREE;
    scene.removeAttribute('cursor'); // نمنع مؤشر الفأرة/التحديق في الوضع العادي حتى لا يتكرر الحدث
    let sx = null, sy = 0, st = 0, last = 0;
    const pt = e => (e.changedTouches && e.changedTouches[0]) || e;
    function down(e) { if (e.target.closest && e.target.closest(SKIP)) { sx = null; return; } const p = pt(e); sx = p.clientX; sy = p.clientY; st = Date.now(); }
    function up(e) {
      if (sx === null) return; const p = pt(e);
      const moved = Math.hypot(p.clientX - sx, p.clientY - sy); sx = null;
      if (moved > 15 || Date.now() - st > 900 || Date.now() - last < 350) return;
      if (scene.is('vr-mode')) return;
      const r = scene.canvas.getBoundingClientRect();
      const v = new THREE.Vector2(((p.clientX - r.left) / r.width) * 2 - 1, -((p.clientY - r.top) / r.height) * 2 + 1);
      const ray = new THREE.Raycaster(); ray.setFromCamera(v, scene.camera);
      const objs = []; scene.querySelectorAll('.clickable').forEach(el => { if (el.object3D && shown(el.object3D)) objs.push(el.object3D); });
      for (const h of ray.intersectObjects(objs, true)) {
        let o = h.object; while (o && !(o.el && o.el.classList && o.el.classList.contains('clickable'))) o = o.parent;
        if (o) { last = Date.now(); o.el.emit('click', { intersection: h }); return; }
      }
    }
    window.addEventListener('touchstart', down, { passive: true });
    window.addEventListener('touchend', up, { passive: true });
  }
  function boot() {
    const scene = document.querySelector('a-scene'); if (!scene) return;
    scene.hasLoaded ? init(scene) : scene.addEventListener('loaded', () => init(scene));
  }
  document.readyState === 'loading' ? document.addEventListener('DOMContentLoaded', boot) : boot();
})();
