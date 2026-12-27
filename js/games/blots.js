/* Игра «Кляксы»: примеры падают на тетрадный лист чернильными кляксами.
   Введите ответ — клякса стирается. Долетела до красной линии полей — минус жизнь. */
(function (root) {
  'use strict';
  const MS = root.MS;
  const { icon, esc, $, cssColor, reduced, sfx, reveal } = MS.ui;
  MS.games = MS.games || {};

  const MODES = [['add', '+', 'сложение'], ['sub', '−', 'вычитание'], ['mul', '×', 'умножение'], ['div', ':', 'деление'], ['mix', '+ − × :', 'всё вместе'], ['eq', 'x', 'уравнения'], ['sq', 'x²', 'квадраты и корни']];
  const BONUS = { freeze: 'замедление', erase: 'ластик', life: '+1 жизнь' };
  const FONT = 'Nunito, system-ui, sans-serif';

  function mount(host) {
    let mode = MS.store.get('blots-mode', 'mix');
    if (!MODES.some(m => m[0] === mode)) mode = 'mix';
    host.innerHTML =
      '<div class="game-shell">' +
        '<div class="game-bar">' +
          '<span class="stat"><b data-score>0</b><span>очки</span></span>' +
          '<span class="stat"><b data-level>1</b><span>уровень</span></span>' +
          '<span class="stat"><b data-combo>×1</b><span>серия</span></span>' +
          '<span class="lives" data-lives role="img" aria-label="Жизни"></span><span class="grow"></span>' +
          '<button class="btn sm icon hide-xs" data-sound></button>' +
          '<button class="btn sm icon" data-pause aria-label="Пауза" title="Пауза (Esc)">' + icon('pause') + '</button>' +
        '</div>' +
        '<canvas class="game-canvas" role="img" aria-label="Игровое поле: тетрадный лист с падающими примерами"></canvas>' +
        '<div class="answer-line"><div class="answer-box" data-ans data-ph="Введите ответ…" aria-live="polite"></div></div>' +
        '<div class="numpad">' + [1, 2, 3, 4, 5, 6, 7, 8, 9, 0].map(d => '<button data-d="' + d + '">' + d + '</button>').join('') +
          '<button data-bs aria-label="Стереть">' + icon('backspace') + '</button><button class="go" data-ok>OK</button></div>' +
        '<div class="overlay" data-ov></div>' +
      '</div>';

    const cv = $('canvas', host), ctx = cv.getContext('2d'), ov = $('[data-ov]', host), ansBox = $('[data-ans]', host);
    let W = 0, H = 0, pal = {}, raf = 0, lastT = 0, dead = false;
    let G = fresh();

    function fresh() {
      return { running: false, paused: false, score: 0, level: 1, solved: 0, wrong: 0, combo: 0, maxCombo: 0, lives: 3, blots: [], parts: [], floats: [], splats: [], input: '', spawnT: 0.6, slowT: 0, shakeT: 0, missed: [], t: 0, spawned: 0, nextBonus: 7 };
    }
    const lineY = () => H - 26;
    const fs = () => (W < 520 ? 18 : 22);
    const speed = () => (20 + G.level * 5.5) * Math.max(0.75, H / 480);
    const interval = () => Math.max(1.0, 3.1 - G.level * 0.2);

    function palette() {
      pal = { paper: cssColor('--card'), grid: cssColor('--grid-strong'), ink: cssColor('--ink'), onInk: cssColor('--on-ink'), red: cssColor('--red'), gold: cssColor('--gold'), ok: cssColor('--ok'), text: cssColor('--text'), muted: cssColor('--muted') };
    }
    function resize() {
      const r = cv.getBoundingClientRect();
      if (!r.width) return;
      const dpr = Math.min(2, root.devicePixelRatio || 1);
      W = r.width; H = r.height;
      cv.width = Math.round(W * dpr); cv.height = Math.round(H * dpr);
      ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
      palette(); draw();
    }
    const ro = typeof ResizeObserver !== 'undefined' ? new ResizeObserver(resize) : null;
    if (ro) ro.observe(cv); else root.addEventListener('resize', resize);
    const mq = root.matchMedia ? root.matchMedia('(prefers-color-scheme: dark)') : null;
    const onScheme = () => setTimeout(() => { palette(); draw(); }, 30);
    if (mq && mq.addEventListener) mq.addEventListener('change', onScheme);

    /* ---------- форма кляксы ---------- */
    function shape() {
      const n = 10, k = [];
      for (let i = 0; i < n; i++) k.push(0.86 + Math.random() * 0.24);
      const drops = Array.from({ length: 2 + Math.floor(Math.random() * 3) }, () => ({ a: Math.random() * Math.PI * 2, d: 1.12 + Math.random() * 0.3, s: 0.06 + Math.random() * 0.07 }));
      return { k, drops };
    }
    function blobPath(x, y, r, sh, squash) {
      const n = sh.k.length, pts = [];
      for (let i = 0; i < n; i++) { const a = i / n * Math.PI * 2; pts.push([x + Math.cos(a) * r * sh.k[i], y + Math.sin(a) * r * sh.k[i] * (squash || 0.9)]); }
      ctx.beginPath();
      ctx.moveTo((pts[0][0] + pts[n - 1][0]) / 2, (pts[0][1] + pts[n - 1][1]) / 2);
      for (let i = 0; i < n; i++) { const p = pts[i], q = pts[(i + 1) % n]; ctx.quadraticCurveTo(p[0], p[1], (p[0] + q[0]) / 2, (p[1] + q[1]) / 2); }
      ctx.closePath();
    }

    /* ---------- игровая логика ---------- */
    function spawn() {
      const live = G.blots.length, max = Math.min(7, 3 + Math.floor(G.level / 2));
      if (live >= max) return;
      let p = null;
      for (let i = 0; i < 25; i++) { const c = MS.gen.quick(mode, Math.min(10, G.level)); if (!G.blots.some(b => b.answer === c.answer)) { p = c; break; } }
      if (!p) return;
      ctx.font = '800 ' + fs() + 'px ' + FONT;
      const r = Math.max(W < 520 ? 30 : 36, ctx.measureText(p.text).width / 2 + 16);
      let x = W / 2;
      for (let k = 0; k < 14; k++) {
        x = r + 8 + Math.random() * Math.max(1, W - 2 * r - 16);
        if (G.blots.every(b => Math.abs(b.x - x) > b.r + r + 8 || b.y > r * 3)) break;
      }
      let bonus = null;
      if (G.spawned >= G.nextBonus && !G.blots.some(b => b.bonus)) {
        const opts = ['freeze', 'erase'].concat(G.lives < 5 ? ['life'] : []);
        bonus = opts[Math.floor(Math.random() * opts.length)];
        G.nextBonus = G.spawned + 9 + Math.floor(Math.random() * 6);
      }
      G.blots.push({ text: p.text, answer: p.answer, x, y: -r, r, vy: speed() * (0.85 + Math.random() * 0.3), phase: Math.random() * 6, sh: shape(), bonus });
      G.spawned++;
    }
    function burst(x, y, color, n, up) {
      if (reduced()) n = Math.min(n, 5);
      for (let i = 0; i < n; i++) {
        const a = up ? -Math.PI * (0.1 + Math.random() * 0.8) : Math.random() * Math.PI * 2, v = 90 + Math.random() * 190;
        G.parts.push({ x, y, vx: Math.cos(a) * v, vy: Math.sin(a) * v - 40, r: 2 + Math.random() * 4.5, life: 0.7 + Math.random() * 0.3, c: color });
      }
    }
    const float = (x, y, text, color, big) => G.floats.push({ x, y, text, c: color, life: 1.1, big: !!big });

    function fire(b, chain) {
      b.dead = true; G.solved++; G.combo++; G.maxCombo = Math.max(G.maxCombo, G.combo);
      const mult = 1 + Math.min(3, Math.floor(G.combo / 5));
      const pts = 10 * G.level * mult;
      G.score += pts;
      burst(b.x, b.y, b.bonus ? pal.gold : pal.ink, 16);
      float(b.x, b.y - b.r * 0.4, '+' + pts, b.bonus ? pal.gold : pal.ok);
      if (!chain) sfx.ok();
      if (b.bonus) bonus(b.bonus, b);
      if (G.solved % 8 === 0) { G.level = Math.min(15, G.level + 1); float(W / 2, H * 0.42, 'Уровень ' + G.level, pal.red, true); sfx.level(); }
      G.blots = G.blots.filter(x => !x.dead);
      hud();
    }
    function bonus(kind) {
      sfx.bonus();
      if (kind === 'freeze') { G.slowT = 6; float(W / 2, H * 0.3, 'Замедление!', pal.ink, true); }
      if (kind === 'life') { G.lives = Math.min(5, G.lives + 1); float(W / 2, H * 0.3, '+1 жизнь', pal.red, true); }
      if (kind === 'erase') { float(W / 2, H * 0.3, 'Ластик!', pal.gold, true); G.blots.filter(x => !x.dead).forEach(x => fire(x, true)); }
    }
    function miss(b) {
      b.dead = true; G.lives--; G.combo = 0;
      if (!G.missed.some(m => m.text === b.text)) G.missed.push({ text: b.text, answer: b.answer });
      G.splats.push({ x: b.x, y: lineY() - 4, r: b.r * 0.8, sh: shape(), t: 0 });
      burst(b.x, lineY(), pal.ink, 12, true);
      G.shakeT = reduced() ? 0 : 0.35;
      sfx.boom();
      hud();
      if (G.lives <= 0) over();
    }
    function digit(d) {
      if (!G.running || G.paused) return;
      if (G.input.length >= 4) return;
      G.input += d; showInput(); evaluate(false);
    }
    function evaluate(enter) {
      const v = G.input;
      if (!v || !G.running || G.paused) return;
      const exact = G.blots.find(b => String(b.answer) === v);
      const longer = G.blots.some(b => String(b.answer).length > v.length && String(b.answer).startsWith(v));
      if (exact && (!longer || enter)) { fire(exact); G.input = ''; showInput(); return; }
      if (!exact && (!longer || enter)) wrongInput();
    }
    function wrongInput() {
      G.wrong++; G.combo = 0; sfx.bad(); hud();
      ansBox.classList.remove('shake'); void ansBox.offsetWidth; ansBox.classList.add('shake');
      setTimeout(() => { G.input = ''; showInput(); ansBox.classList.remove('shake'); }, 280);
    }
    const showInput = () => { ansBox.textContent = G.input; };

    function update(dt) {
      const k = G.slowT > 0 ? 0.35 : 1;
      G.slowT = Math.max(0, G.slowT - dt);
      G.t += dt;
      G.spawnT -= dt * k;
      if (G.spawnT <= 0) { spawn(); G.spawnT = interval(); }
      const ly = lineY();
      for (const b of G.blots) {
        if (b.dead) continue;
        b.y += b.vy * dt * k;
        if (b.y + b.r * 0.72 >= ly) { miss(b); if (!G.running) break; }
      }
      G.blots = G.blots.filter(b => !b.dead);
      for (const p of G.parts) { p.vy += 620 * dt; p.x += p.vx * dt; p.y += p.vy * dt; p.life -= dt * 1.4; }
      G.parts = G.parts.filter(p => p.life > 0);
      for (const f of G.floats) { f.y -= 38 * dt; f.life -= dt; }
      G.floats = G.floats.filter(f => f.life > 0);
      for (const s of G.splats) s.t += dt;
      G.splats = G.splats.filter(s => s.t < 9);
      G.shakeT = Math.max(0, G.shakeT - dt);
    }

    function draw() {
      if (!W || dead) return;
      ctx.save();
      if (G.shakeT > 0) ctx.translate((Math.random() - 0.5) * 10 * G.shakeT, (Math.random() - 0.5) * 8 * G.shakeT);
      ctx.fillStyle = pal.paper; ctx.fillRect(-12, -12, W + 24, H + 24);
      ctx.strokeStyle = pal.grid; ctx.lineWidth = 1; ctx.beginPath();
      for (let x = 12.5; x < W; x += 24) { ctx.moveTo(x, 0); ctx.lineTo(x, H); }
      for (let y = 12.5; y < H; y += 24) { ctx.moveTo(0, y); ctx.lineTo(W, y); }
      ctx.stroke();
      const ly = lineY();
      ctx.globalAlpha = 0.75; ctx.strokeStyle = pal.red; ctx.lineWidth = 2; ctx.beginPath(); ctx.moveTo(0, ly); ctx.lineTo(W, ly); ctx.stroke(); ctx.globalAlpha = 1;
      for (const s of G.splats) { ctx.globalAlpha = Math.max(0, 0.4 * (1 - s.t / 9)); ctx.fillStyle = pal.ink; blobPath(s.x, s.y, s.r, s.sh, 0.45); ctx.fill(); }
      ctx.globalAlpha = 1;
      if (G.slowT > 0) { ctx.globalAlpha = 0.07 + 0.03 * Math.sin(G.t * 6); ctx.fillStyle = pal.ink; ctx.fillRect(0, 0, W, H); ctx.globalAlpha = 1; }
      const f = fs();
      for (const b of G.blots) {
        const x = b.x + Math.sin(G.t * 1.8 + b.phase) * 3, y = b.y;
        ctx.fillStyle = b.bonus ? pal.gold : pal.ink;
        blobPath(x, y, b.r, b.sh); ctx.fill();
        for (const d of b.sh.drops) { ctx.beginPath(); ctx.arc(x + Math.cos(d.a) * b.r * d.d, y + Math.sin(d.a) * b.r * d.d * 0.9, b.r * d.s, 0, Math.PI * 2); ctx.fill(); }
        if (G.input && String(b.answer).startsWith(G.input)) {
          ctx.save(); ctx.strokeStyle = pal.red; ctx.lineWidth = 2.5; ctx.setLineDash([6, 5]);
          ctx.beginPath(); ctx.arc(x, y, b.r * 1.22, 0, Math.PI * 2); ctx.stroke(); ctx.restore();
        }
        ctx.fillStyle = pal.onInk; ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
        ctx.font = '800 ' + f + 'px ' + FONT; ctx.fillText(b.text, x, y + (b.bonus ? -4 : 1));
        if (b.bonus) { ctx.font = '800 11px ' + FONT; ctx.fillText(BONUS[b.bonus], x, y + f * 0.72); }
      }
      for (const p of G.parts) { ctx.globalAlpha = Math.max(0, Math.min(1, p.life)); ctx.fillStyle = p.c; ctx.beginPath(); ctx.arc(p.x, p.y, p.r, 0, Math.PI * 2); ctx.fill(); }
      ctx.globalAlpha = 1;
      for (const fl of G.floats) {
        ctx.globalAlpha = Math.max(0, Math.min(1, fl.life * 1.5)); ctx.fillStyle = fl.c; ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
        ctx.font = (fl.big ? '700 40px Caveat, ' : '800 20px ') + FONT; ctx.fillText(fl.text, fl.x, fl.y);
      }
      ctx.globalAlpha = 1;
      ctx.restore();
    }
    function frame(t) {
      if (dead) return;
      raf = requestAnimationFrame(frame);
      const dt = Math.min(0.05, (t - (lastT || t)) / 1000);
      lastT = t;
      if (G.running && !G.paused) update(dt);
      draw();
    }

    /* ---------- интерфейс ---------- */
    function hud() {
      $('[data-score]', host).textContent = G.score;
      $('[data-level]', host).textContent = G.level;
      $('[data-combo]', host).textContent = '×' + (1 + Math.min(3, Math.floor(G.combo / 5)));
      const L = $('[data-lives]', host);
      L.setAttribute('aria-label', 'Жизни: ' + G.lives);
      L.innerHTML = Array.from({ length: Math.max(3, G.lives) }, (_, i) => '<svg viewBox="0 0 24 24" class="' + (i < G.lives ? '' : 'lost') + '" aria-hidden="true"><path fill="currentColor" d="M12 20s-7.5-4.6-9-9.3C2 7.4 4.2 4.5 7.3 4.5c2 0 3.6 1.2 4.7 2.9 1.1-1.7 2.7-2.9 4.7-2.9 3.1 0 5.3 2.9 4.3 6.2-1.5 4.7-9 9.3-9 9.3z"/></svg>').join('');
    }
    function soundBtn() {
      const m = MS.ui.muted(), label = m ? 'Включить звук' : 'Выключить звук';
      host.querySelectorAll('[data-sound]').forEach(b => {
        b.innerHTML = icon(m ? 'mute' : 'sound') + (b.dataset.sound === 'text' ? (m ? 'Звук выключен' : 'Звук включён') : '');
        b.setAttribute('aria-label', label); b.title = label;
      });
    }
    function menu() {
      G.running = false;
      const best = MS.store.best('blots-' + mode);
      ov.innerHTML = '<div class="panel"><h2>Кляксы</h2>' +
        '<p class="muted">Решайте примеры и вводите ответы — клякса сотрётся. Не дайте кляксам упасть на красную линию полей!</p>' +
        '<div class="chips" role="group" aria-label="Режим">' + MODES.map(m => '<button class="chip" data-mode="' + m[0] + '" aria-pressed="' + (m[0] === mode) + '" title="' + m[2] + '">' + esc(m[1]) + '</button>').join('') + '</div>' +
        '<p class="small"><b>' + esc(MODES.find(m => m[0] === mode)[2].replace(/^./, c => c.toUpperCase())) + '</b>' + (best ? ' · рекорд: ' + best : '') + '</p>' +
        '<button class="btn primary lg" data-play>' + icon('play') + 'Играть</button>' +
        '<p class="small muted">Золотые кляксы дают бонус: замедление, ластик или жизнь. Каждые 5 верных ответов подряд увеличивают множитель очков.</p>' +
        '<button class="btn sm ghost" data-sound="text"></button></div>';
      ov.classList.remove('hidden'); MS.ui.fitOverlay(ov); soundBtn();
    }
    function play() {
      G = fresh(); G.running = true;
      palette(); hud(); showInput();
      ov.classList.add('hidden'); ov.innerHTML = ''; MS.ui.fitOverlay(ov);
      MS.store.set('blots-mode', mode);
      lastT = 0;
      reveal(host);
    }
    function pause() {
      if (!G.running || G.paused) return;
      G.paused = true;
      ov.innerHTML = '<div class="panel"><h2>Пауза</h2><p class="muted">Очки: ' + G.score + ' · уровень ' + G.level + '</p><div class="row"><button class="btn primary lg" data-resume>' + icon('play') + 'Продолжить</button><button class="btn" data-menu>В меню</button></div><button class="btn sm ghost" data-sound="text"></button></div>';
      ov.classList.remove('hidden'); MS.ui.fitOverlay(ov); soundBtn();
    }
    function resumeGame() { if (!G.paused) return; G.paused = false; lastT = 0; ov.classList.add('hidden'); ov.innerHTML = ''; MS.ui.fitOverlay(ov); }
    function over() {
      G.running = false;
      sfx.over();
      const rec = MS.store.setBest('blots-' + mode, G.score);
      MS.store.setBest('blots', G.score);
      const acc = G.solved + G.wrong ? Math.round(G.solved / (G.solved + G.wrong) * 100) + '%' : '—';
      ov.innerHTML = '<div class="panel"><h2>Игра окончена</h2>' +
        '<div class="score-line"><span class="score-big">' + G.score + '</span><span class="muted">' + MS.gen.plural(G.score, 'очко', 'очка', 'очков') + '</span>' + (rec && G.score ? '<span class="badge red">' + icon('trophy') + ' новый рекорд!</span>' : '') + '</div>' +
        '<div class="result-stats"><span>Решено: ' + G.solved + '</span><span>Уровень: ' + G.level + '</span><span>Точность: ' + acc + '%</span><span>Лучшая серия: ' + G.maxCombo + '</span></div>' +
        (G.missed.length ? '<div class="missed"><b>Упавшие кляксы — повторите:</b>' + G.missed.slice(0, 12).map(m => '<div><span>' + esc(m.text) + '</span><b>' + esc(/x/.test(m.text) ? 'x = ' + m.answer : m.answer) + '</b></div>').join('') + '</div>' : '') +
        '<div class="row"><button class="btn primary lg" data-play>' + icon('refresh') + 'Ещё раз</button><button class="btn" data-menu>Другой режим</button></div></div>';
      ov.classList.remove('hidden'); MS.ui.fitOverlay(ov);
    }

    host.addEventListener('click', e => {
      const t = e.target.closest('button');
      if (!t) return;
      if (t.dataset.d !== undefined) digit(t.dataset.d);
      else if (t.hasAttribute('data-bs')) { G.input = G.input.slice(0, -1); showInput(); }
      else if (t.hasAttribute('data-ok')) evaluate(true);
      else if (t.dataset.mode) { mode = t.dataset.mode; menu(); }
      else if (t.hasAttribute('data-play')) play();
      else if (t.hasAttribute('data-pause')) { if (G.paused) resumeGame(); else pause(); }
      else if (t.hasAttribute('data-resume')) resumeGame();
      else if (t.hasAttribute('data-menu')) menu();
      else if (t.hasAttribute('data-sound')) { MS.store.set('mute', !MS.ui.muted()); soundBtn(); }
    });
    host.querySelector('.numpad').addEventListener('pointerdown', e => { if (e.target.closest('button')) e.preventDefault(); });
    function onKey(e) {
      if (root.document.querySelector('.modal-back') || e.ctrlKey || e.metaKey || e.altKey) return;
      if (e.target && /^(INPUT|TEXTAREA|SELECT)$/.test(e.target.tagName)) return;
      if (/^[0-9]$/.test(e.key)) { if (G.running && !G.paused) { e.preventDefault(); digit(e.key); } }
      else if (e.key === 'Backspace') { if (G.running) { e.preventDefault(); G.input = G.input.slice(0, -1); showInput(); } }
      else if (e.key === 'Enter') {
        if (G.running && !G.paused) { e.preventDefault(); evaluate(true); }
        else if (!G.running && e.target.tagName !== 'BUTTON' && ov.querySelector('[data-play]')) { e.preventDefault(); play(); }
      } else if (e.key === 'Escape' || e.key === 'p' || e.key === 'з') {
        if (G.running) { e.preventDefault(); if (G.paused) resumeGame(); else pause(); }
      }
    }
    const onHide = () => { if (root.document.hidden) pause(); };
    const onBlur = () => pause();
    root.document.addEventListener('keydown', onKey);
    root.document.addEventListener('visibilitychange', onHide);
    root.addEventListener('blur', onBlur);

    soundBtn(); hud(); menu();
    resize();
    if (root.document.fonts && root.document.fonts.load) root.document.fonts.load('800 20px Nunito').then(draw, () => {});
    raf = requestAnimationFrame(frame);

    return {
      destroy() {
        dead = true; cancelAnimationFrame(raf);
        if (ro) ro.disconnect(); else root.removeEventListener('resize', resize);
        if (mq && mq.removeEventListener) mq.removeEventListener('change', onScheme);
        root.document.removeEventListener('keydown', onKey);
        root.document.removeEventListener('visibilitychange', onHide);
        root.removeEventListener('blur', onBlur);
      }
    };
  }

  MS.games.blots = { mount };
})(window);
