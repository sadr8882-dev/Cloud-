/* Общие элементы интерфейса: иконки, окна, уведомления, копирование, конфетти, звук. */
(function (root) {
  'use strict';
  const MS = root.MS = root.MS || {};
  const doc = root.document;
  const esc = MS.fmt.esc;
  const md = s => MS.fmt.html(String(s == null ? '' : s));

  const P = {
    home: '<path d="M3 10.5 12 3l9 7.5"/><path d="M5 9.5V21h14V9.5"/><path d="M9.5 21v-6h5v6"/>',
    tests: '<rect x="5" y="4" width="14" height="17" rx="2.5"/><path d="M9 4V2.8h6V4"/><path d="m8.5 12.5 2.2 2.2 4.8-4.8"/>',
    games: '<path d="M7 8h10a5 5 0 0 1 4.9 6l-.6 3a2.6 2.6 0 0 1-4.5 1.2L15 16H9l-1.8 2.2a2.6 2.6 0 0 1-4.5-1.2l-.6-3A5 5 0 0 1 7 8z"/><path d="M8 10.5v4M6 12.5h4"/><path d="M15.5 11.5h.01M17.5 13.5h.01" stroke-width="2.6"/>',
    teacher: '<rect x="3" y="4" width="18" height="12" rx="1.5"/><path d="M12 16v4M8 20h8"/><path d="m7 12 3-3 2.5 2.5L17 7"/>',
    arrowL: '<path d="M19 12H5"/><path d="m11 6-6 6 6 6"/>',
    arrowR: '<path d="M5 12h14"/><path d="m13 6 6 6-6 6"/>',
    clock: '<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/>',
    check: '<path d="m5 12.5 4.5 4.5L19 7.5"/>',
    x: '<path d="M6 6l12 12M18 6 6 18"/>',
    copy: '<rect x="8" y="8" width="12" height="12" rx="2"/><path d="M16 8V6a2 2 0 0 0-2-2H6a2 2 0 0 0-2 2v8a2 2 0 0 0 2 2h2"/>',
    send: '<path d="M21 3 3 10.5l7 2.5 2.5 7L21 3z"/><path d="m10 13 4.5-4.5"/>',
    qr: '<rect x="4" y="4" width="6" height="6" rx="1"/><rect x="14" y="4" width="6" height="6" rx="1"/><rect x="4" y="14" width="6" height="6" rx="1"/><path d="M14 14h2v2h-2zM18 14h2M14 18h2M18 18h2v2"/>',
    print: '<path d="M7 9V3h10v6"/><rect x="3" y="9" width="18" height="8" rx="2"/><path d="M7 14h10v7H7z"/>',
    trash: '<path d="M4 7h16"/><path d="M9 7V4h6v3"/><path d="M6 7l1 13h10l1-13"/>',
    edit: '<path d="M4 20h4L19 9l-4-4L4 16v4z"/><path d="m13.5 6.5 4 4"/>',
    plus: '<path d="M12 5v14M5 12h14"/>',
    up: '<path d="m6 15 6-6 6 6"/>',
    down: '<path d="m6 9 6 6 6-6"/>',
    play: '<path d="M7 4.5v15l12-7.5z"/>',
    pause: '<path d="M8 5v14M16 5v14"/>',
    sound: '<path d="M4 9.5h3.5L12 5.5v13l-4.5-4H4z"/><path d="M15.5 9a4 4 0 0 1 0 6M18 6.5a7.5 7.5 0 0 1 0 11"/>',
    mute: '<path d="M4 9.5h3.5L12 5.5v13l-4.5-4H4z"/><path d="m16 9.5 5 5M21 9.5l-5 5"/>',
    heart: '<path d="M12 20s-7.5-4.6-9-9.3C2 7.4 4.2 4.5 7.3 4.5c2 0 3.6 1.2 4.7 2.9 1.1-1.7 2.7-2.9 4.7-2.9 3.1 0 5.3 2.9 4.3 6.2-1.5 4.7-9 9.3-9 9.3z"/>',
    star: '<path d="m12 3.5 2.6 5.4 5.9.8-4.3 4.1 1 5.8-5.2-2.8-5.2 2.8 1-5.8-4.3-4.1 5.9-.8z"/>',
    trophy: '<path d="M8 4h8v6a4 4 0 0 1-8 0z"/><path d="M8 6H4.5a3 3 0 0 0 3.5 4M16 6h3.5a3 3 0 0 1-3.5 4"/><path d="M12 14v3M9.5 20.5h5M10 17h4l.5 3.5h-5z"/>',
    refresh: '<path d="M20 11a8 8 0 1 0-2.3 5.7"/><path d="M20 4v7h-7"/>',
    share: '<circle cx="18" cy="5.5" r="2.5"/><circle cx="6" cy="12" r="2.5"/><circle cx="18" cy="18.5" r="2.5"/><path d="m8.2 10.8 7.6-4.1M8.2 13.2l7.6 4.1"/>',
    download: '<path d="M12 4v11"/><path d="m7 10.5 5 5 5-5"/><path d="M5 20h14"/>',
    upload: '<path d="M12 16V5"/><path d="m7 9.5 5-5 5 5"/><path d="M5 20h14"/>',
    lock: '<rect x="5" y="10.5" width="14" height="10" rx="2"/><path d="M8 10.5V7.5a4 4 0 0 1 8 0v3"/>',
    search: '<circle cx="11" cy="11" r="6.5"/><path d="m16 16 4.5 4.5"/>',
    eye: '<path d="M2.5 12S6 5.5 12 5.5 21.5 12 21.5 12 18 18.5 12 18.5 2.5 12 2.5 12z"/><circle cx="12" cy="12" r="3"/>',
    list: '<path d="M9 6h11M9 12h11M9 18h11"/><path d="M4.5 6h.01M4.5 12h.01M4.5 18h.01" stroke-width="2.8"/>',
    user: '<circle cx="12" cy="8" r="4"/><path d="M4 20.5c1.2-4 4.3-6 8-6s6.8 2 8 6"/>',
    bulb: '<path d="M9 18h6M10 21h4"/><path d="M12 3a6 6 0 0 0-3.5 10.9c.6.5 1 1.2 1 2.1h5c0-.9.4-1.6 1-2.1A6 6 0 0 0 12 3z"/>',
    flame: '<path d="M12 21c-3.9 0-7-2.8-7-6.6 0-3.3 2.3-5.3 3.6-7.6.3 1.6 1.1 2.7 2.4 3.2C11 6.8 12.6 4.3 15 3c-.4 3 1 4.8 2.4 6.6 1 1.4 1.6 2.9 1.6 4.8 0 3.8-3.1 6.6-7 6.6z"/>',
    sheets: '<rect x="4" y="3" width="13" height="16" rx="2"/><path d="M8 21h10a2 2 0 0 0 2-2V7"/><path d="M8 8h5M8 12h5"/>',
    info: '<circle cx="12" cy="12" r="9"/><path d="M12 11v5M12 8h.01"/>',
    alert: '<path d="M12 3.5 2.5 20h19z"/><path d="M12 10v4.5M12 17.5h.01"/>',
    shield: '<path d="M12 3 4.5 6v5.5c0 4.5 3.2 8.2 7.5 9.5 4.3-1.3 7.5-5 7.5-9.5V6z"/><path d="m8.8 12 2.3 2.3 4.3-4.3"/>',
    link: '<path d="M10 14a4.5 4.5 0 0 0 6.4 0l3.2-3.2a4.5 4.5 0 0 0-6.4-6.4l-1.1 1.1"/><path d="M14 10a4.5 4.5 0 0 0-6.4 0l-3.2 3.2a4.5 4.5 0 0 0 6.4 6.4l1.1-1.1"/>',
    phone: '<path d="M5 3.5h3.5l1.5 4.5-2.2 1.4a11 11 0 0 0 4.8 4.8l1.4-2.2 4.5 1.5V17a2.5 2.5 0 0 1-2.7 2.5A15.5 15.5 0 0 1 2.5 6.2 2.5 2.5 0 0 1 5 3.5z"/>',
    mail: '<rect x="3" y="5" width="18" height="14" rx="2"/><path d="m3.5 6.5 8.5 6.5 8.5-6.5"/>',
    school: '<path d="M2.5 9 12 4.5 21.5 9 12 13.5z"/><path d="M6.5 11v5c1.5 1.6 3.5 2.5 5.5 2.5s4-.9 5.5-2.5v-5"/><path d="M21.5 9v5.5"/>',
    backspace: '<path d="M8.5 5H20a1 1 0 0 1 1 1v12a1 1 0 0 1-1 1H8.5L3 12z"/><path d="m11.5 9.5 5 5M16.5 9.5l-5 5"/>',
    copyplus: '<rect x="8" y="8" width="12" height="12" rx="2"/><path d="M16 8V6a2 2 0 0 0-2-2H6a2 2 0 0 0-2 2v8a2 2 0 0 0 2 2h2"/><path d="M14 11v6M11 14h6"/>'
  };
  const icon = (name, cls) => '<svg class="ico' + (cls ? ' ' + cls : '') + '" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">' + (P[name] || '') + '</svg>';

  /* ---------- служебное ---------- */
  const $ = (sel, el) => (el || doc).querySelector(sel);
  const $$ = (sel, el) => Array.from((el || doc).querySelectorAll(sel));
  const framed = (() => { try { return root.self !== root.top; } catch (e) { return true; } })();
  const reduced = () => !!(root.matchMedia && root.matchMedia('(prefers-reduced-motion: reduce)').matches);
  const isDark = () => {
    const t = doc.documentElement.getAttribute('data-theme');
    if (t === 'dark') return true;
    if (t === 'light') return false;
    return !!(root.matchMedia && root.matchMedia('(prefers-color-scheme: dark)').matches);
  };
  let probe;
  function cssColor(v) {
    if (!probe) { probe = doc.createElement('span'); probe.style.display = 'none'; doc.body.appendChild(probe); }
    probe.style.color = ''; probe.style.color = 'var(' + v + ')';
    return getComputedStyle(probe).color;
  }
  const pad = n => (n < 10 ? '0' : '') + n;
  const fmtTime = sec => { sec = Math.max(0, Math.round(sec)); const h = Math.floor(sec / 3600), m = Math.floor(sec / 60) % 60, s = sec % 60; return (h ? h + ':' + pad(m) : m) + ':' + pad(s); };
  const fmtDate = ts => { const d = new Date(ts); return pad(d.getDate()) + '.' + pad(d.getMonth() + 1) + '.' + d.getFullYear() + ', ' + pad(d.getHours()) + ':' + pad(d.getMinutes()); };
  const fmtDay = ts => { const d = new Date(ts); return pad(d.getDate()) + '.' + pad(d.getMonth() + 1) + '.' + d.getFullYear(); };
  const plural = MS.gen.plural;
  const gradeWord = g => ({ 5: 'Отлично!', 4: 'Хорошо!', 3: 'Удовлетворительно', 2: 'Нужно повторить' })[g] || '';
  const pct = (a, b) => (b ? Math.round(a / b * 100) : 0);

  /* ---------- отметка красной ручкой ---------- */
  function markSvg(g, cls) {
    return '<svg class="mark' + (cls ? ' ' + cls : '') + '" viewBox="0 0 100 100" role="img" aria-label="Оценка ' + g + '">' +
      '<path d="M50 9C26 7 9 25 11 51c2 25 21 40 44 38 24-2 37-21 35-43C88 22 70 8 44 12" />' +
      '<text x="50" y="69" text-anchor="middle" font-size="62">' + esc(g) + '</text></svg>';
  }
  function ring(p) {
    const r = 54, c = 2 * Math.PI * r;
    return '<div class="ring"><svg viewBox="0 0 128 128" aria-hidden="true"><circle class="bg" cx="64" cy="64" r="' + r + '"/>' +
      '<circle class="fg" cx="64" cy="64" r="' + r + '" stroke-dasharray="' + c.toFixed(1) + '" stroke-dashoffset="' + c.toFixed(1) + '" data-off="' + (c * (1 - p / 100)).toFixed(1) + '"/></svg>' +
      '<div class="val"><div><b>' + p + '%</b><span>верно</span></div></div></div>';
  }

  /* ---------- уведомления ---------- */
  function toast(msg, ic) {
    const box = $('.toasts'); if (!box) return;
    const t = doc.createElement('div');
    t.className = 'toast'; t.innerHTML = (ic ? icon(ic) : '') + '<span>' + esc(msg) + '</span>';
    box.appendChild(t);
    setTimeout(() => { t.style.transition = 'opacity .3s'; t.style.opacity = '0'; setTimeout(() => t.remove(), 320); }, 2600);
  }

  /* ---------- модальные окна ---------- */
  const FOCUSABLE = 'a[href], button:not([disabled]), input:not([disabled]), select:not([disabled]), textarea:not([disabled]), [tabindex]:not([tabindex="-1"])';
  function modal(o) {
    return new Promise(resolve => {
      const prev = doc.activeElement;
      const back = doc.createElement('div');
      back.className = 'modal-back';
      back.innerHTML = '<div class="modal' + (o.wide ? ' wide' : '') + '" role="dialog" aria-modal="true" aria-labelledby="mdl-t">' +
        '<button class="btn ghost icon sm x" data-close aria-label="Закрыть">' + icon('x') + '</button>' +
        '<h2 id="mdl-t">' + esc(o.title || '') + '</h2><div class="modal-body">' + (o.html || '') + '</div>' +
        ((o.actions && o.actions.length) ? '<div class="actions">' + o.actions.map((a, i) => '<button class="btn ' + (a.cls || '') + '" data-act="' + i + '">' + (a.icon ? icon(a.icon) : '') + esc(a.label) + '</button>').join('') + '</div>' : '') +
        '</div>';
      doc.body.appendChild(back);
      const box = back.firstChild;
      let done = false;
      const close = v => {
        if (done) return; done = true;
        doc.removeEventListener('keydown', onKey, true);
        back.remove();
        if (o.onClose) o.onClose(v);
        if (prev && prev.focus && doc.contains(prev)) try { prev.focus({ preventScroll: true }); } catch (e) { /* нет фокуса */ }
        resolve(v);
      };
      const onKey = e => {
        if (e.key === 'Escape' && o.dismiss !== false) { e.preventDefault(); e.stopPropagation(); close(null); }
        else if (e.key === 'Tab') {
          const f = $$(FOCUSABLE, box).filter(x => x.offsetParent !== null);
          if (!f.length) return;
          if (e.shiftKey && doc.activeElement === f[0]) { e.preventDefault(); f[f.length - 1].focus(); }
          else if (!e.shiftKey && doc.activeElement === f[f.length - 1]) { e.preventDefault(); f[0].focus(); }
        }
      };
      doc.addEventListener('keydown', onKey, true);
      back.addEventListener('mousedown', e => { if (e.target === back && o.dismiss !== false) close(null); });
      box.addEventListener('click', async e => {
        if (e.target.closest('[data-close]')) { close(null); return; }
        const b = e.target.closest('[data-act]');
        if (!b) return;
        const a = o.actions[+b.dataset.act];
        if (a.onClick) { const r = await a.onClick(box, close); if (r === false) return; }
        if (a.keep) return;
        close(a.value !== undefined ? a.value : true);
      });
      if (o.onOpen) o.onOpen(box, close);
      const first = $(o.focus || '[autofocus]', box) || $$(FOCUSABLE, box).find(x => !x.hasAttribute('data-close')) || box;
      setTimeout(() => { try { first.focus({ preventScroll: true }); } catch (e) { /* нет фокуса */ } }, 30);
    });
  }
  const confirm = (title, text, ok, danger) => modal({
    title, html: '<p>' + esc(text) + '</p>',
    actions: [{ label: 'Отмена', value: false }, { label: ok || 'Да', cls: danger ? 'danger' : 'primary', value: true }]
  }).then(v => v === true);

  /* ---------- копирование и файлы ---------- */
  async function copy(text, okMsg) {
    let ok = false;
    try { if (root.navigator.clipboard && root.isSecureContext) { await root.navigator.clipboard.writeText(text); ok = true; } } catch (e) { ok = false; }
    if (!ok) {
      const ta = doc.createElement('textarea');
      ta.value = text; ta.setAttribute('readonly', ''); ta.style.cssText = 'position:fixed;top:0;left:0;opacity:0;width:1px;height:1px';
      doc.body.appendChild(ta); ta.select();
      try { ok = doc.execCommand('copy'); } catch (e) { ok = false; }
      ta.remove();
    }
    toast(ok ? (okMsg || 'Скопировано') : 'Не получилось скопировать — выделите текст и скопируйте вручную', ok ? 'check' : 'info');
    return ok;
  }
  function download(name, text, mime) {
    if (framed) return false;
    try {
      const url = URL.createObjectURL(new Blob([text], { type: mime || 'text/plain;charset=utf-8' }));
      const a = doc.createElement('a'); a.href = url; a.download = name; doc.body.appendChild(a); a.click(); a.remove();
      setTimeout(() => URL.revokeObjectURL(url), 2000);
      return true;
    } catch (e) { return false; }
  }

  /* ---------- конфетти ---------- */
  function confetti() {
    if (reduced()) return;
    const cv = doc.createElement('canvas'); cv.className = 'confetti'; doc.body.appendChild(cv);
    const dpr = Math.min(2, root.devicePixelRatio || 1), W = root.innerWidth, H = root.innerHeight;
    cv.width = W * dpr; cv.height = H * dpr;
    const ctx = cv.getContext('2d'); ctx.scale(dpr, dpr);
    const colors = ['--ink', '--red', '--ok', '--gold'].map(cssColor);
    const parts = Array.from({ length: 140 }, (_, i) => ({
      x: W / 2 + (Math.random() - .5) * W * .3, y: H * .35, vx: (Math.random() - .5) * 13, vy: -Math.random() * 13 - 4,
      s: 5 + Math.random() * 6, r: Math.random() * 6, vr: (Math.random() - .5) * .35, c: colors[i % colors.length], sq: Math.random() < .5
    }));
    const t0 = performance.now();
    (function frame(t) {
      const k = (t - t0) / 2600;
      ctx.clearRect(0, 0, W, H);
      for (const p of parts) {
        p.vy += .32; p.vx *= .99; p.x += p.vx; p.y += p.vy; p.r += p.vr;
        ctx.save(); ctx.globalAlpha = Math.max(0, 1 - k * k); ctx.translate(p.x, p.y); ctx.rotate(p.r); ctx.fillStyle = p.c;
        if (p.sq) ctx.fillRect(-p.s / 2, -p.s / 4, p.s, p.s / 2); else { ctx.beginPath(); ctx.arc(0, 0, p.s / 2.6, 0, 7); ctx.fill(); }
        ctx.restore();
      }
      if (k < 1) requestAnimationFrame(frame); else cv.remove();
    })(t0);
  }

  /* ---------- звук ---------- */
  let actx = null;
  const muted = () => !!MS.store.get('mute', false);
  function tone(freq, dur, type, vol, delay) {
    if (muted()) return;
    try {
      if (!actx) { const C = root.AudioContext || root.webkitAudioContext; if (!C) return; actx = new C(); }
      if (actx.state === 'suspended') actx.resume();
      const t = actx.currentTime + (delay || 0), o = actx.createOscillator(), g = actx.createGain();
      o.type = type || 'sine'; o.frequency.setValueAtTime(freq, t);
      g.gain.setValueAtTime(0.0001, t); g.gain.exponentialRampToValueAtTime(vol || .12, t + .015); g.gain.exponentialRampToValueAtTime(0.0001, t + dur);
      o.connect(g); g.connect(actx.destination); o.start(t); o.stop(t + dur + .03);
    } catch (e) { /* звук недоступен */ }
  }
  const sfx = {
    ok() { tone(660, .12, 'triangle', .13); tone(990, .16, 'triangle', .1, .07); },
    bad() { tone(200, .22, 'square', .05); },
    boom() { tone(140, .35, 'sawtooth', .06); tone(90, .4, 'sine', .12, .02); },
    level() { [523, 659, 784, 1047].forEach((f, i) => tone(f, .16, 'triangle', .1, i * .09)); },
    bonus() { [784, 988, 1175].forEach((f, i) => tone(f, .12, 'sine', .11, i * .06)); },
    tick() { tone(1200, .04, 'square', .025); },
    over() { [392, 330, 262].forEach((f, i) => tone(f, .25, 'triangle', .1, i * .16)); }
  };

  /* делегирование событий: on(el, 'click', '[data-x]', fn) */
  function on(el, type, sel, fn) {
    el.addEventListener(type, e => { const t = e.target.closest(sel); if (t && el.contains(t)) fn(e, t); });
  }

  /* прокрутить так, чтобы игровое поле целиком попало на экран */
  // окно меню/паузы поверх игры: если поле ниже окна, вытягиваем поле, чтобы кнопки не обрезались
  function fitOverlay(ov) {
    const shell = ov.parentElement; shell.style.minHeight = '';
    const panel = ov.firstElementChild;
    if (ov.classList.contains('hidden') || !panel) return;
    const need = panel.offsetHeight + 40;
    if (shell.offsetHeight < need) shell.style.minHeight = need + 'px';
  }

  // прокручивает так, чтобы элемент целиком был виден между шапкой и нижним меню (на телефоне)
  function reveal(el) {
    const r = el.getBoundingClientRect(), top = parseInt(getComputedStyle(doc.documentElement).getPropertyValue('--header-h'), 10) || 64;
    const bar = doc.querySelector('[data-tabbar]'), bottom = root.innerHeight - (bar ? bar.getBoundingClientRect().height : 0);
    if (r.top < top || r.bottom > bottom) root.scrollTo({ top: Math.max(0, root.scrollY + r.top - top - 8), behavior: reduced() ? 'auto' : 'smooth' });
  }

  MS.ui = { reveal, fitOverlay, icon, esc, md, $, $$, framed, reduced, isDark, cssColor, fmtTime, fmtDate, fmtDay, plural, gradeWord, pct, markSvg, ring, toast, modal, confirm, copy, download, confetti, tone, sfx, muted, on };
})(window);
