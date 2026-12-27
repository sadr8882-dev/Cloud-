/* Игра «Пары»: найдите карточки с равными значениями — пример и ответ, дробь и десятичная запись. */
(function (root) {
  'use strict';
  const MS = root.MS;
  const { icon, esc, md, $, fmtTime, sfx, reveal } = MS.ui;
  MS.games = MS.games || {};
  const N = 8;
  const MODES = [['mul', 'Умножение'], ['mix', 'Всё вместе'], ['frac', 'Дроби и проценты'], ['pow', 'Степени и корни']];
  const FRAC = [
    [0.5, ['\\frac{1}{2}', '0,5', '50\\%']], [0.25, ['\\frac{1}{4}', '0,25', '25\\%']], [0.75, ['\\frac{3}{4}', '0,75', '75\\%']],
    [0.2, ['\\frac{1}{5}', '0,2', '20\\%']], [0.4, ['\\frac{2}{5}', '0,4', '40\\%']], [0.1, ['\\frac{1}{10}', '0,1', '10\\%']],
    [0.3, ['\\frac{3}{10}', '0,3', '30\\%']], [0.125, ['\\frac{1}{8}', '0,125', '12,5\\%']], [0.6, ['\\frac{3}{5}', '0,6', '60\\%']],
    [0.05, ['\\frac{1}{20}', '0,05', '5\\%']], [0.8, ['\\frac{4}{5}', '0,8', '80\\%']], [1.5, ['\\frac{3}{2}', '1,5', '150\\%']],
    [0.01, ['\\frac{1}{100}', '0,01', '1\\%']], [0.9, ['\\frac{9}{10}', '0,9', '90\\%']], [0.35, ['\\frac{7}{20}', '0,35', '35\\%']]
  ];
  const shuffle = a => { for (let i = a.length - 1; i > 0; i--) { const j = Math.floor(Math.random() * (i + 1)); [a[i], a[j]] = [a[j], a[i]]; } return a; };

  function deck(mode) {
    const pairs = [], used = new Set();
    const add = (v, a, b) => { if (used.has(v) || a === b) return false; used.add(v); pairs.push([v, a, b]); return true; };
    if (mode === 'frac') {
      for (const [v, reps] of shuffle(FRAC.slice())) { if (pairs.length >= N) break; const r = shuffle(reps.slice()); add(v, '$' + r[0] + '$', '$' + r[1] + '$'); }
    } else if (mode === 'pow') {
      const cand = [];
      for (let k = 2; k <= 15; k++) cand.push([k * k, '$' + k + '^{2}$', String(k * k)]);
      for (let k = 2; k <= 5; k++) cand.push([k * k * k, '$' + k + '^{3}$', String(k * k * k)]);
      for (let n = 5; n <= 10; n++) cand.push([2 ** n, '$2^{' + n + '}$', String(2 ** n)]);
      for (let k = 2; k <= 15; k++) cand.push([k, '$\\sqrt{' + (k * k) + '}$', String(k)]);
      for (const c of shuffle(cand)) { if (pairs.length >= N) break; add(c[0], c[1], c[2]); }
    } else {
      for (let i = 0; i < 200 && pairs.length < N; i++) { const q = MS.gen.quick(mode === 'mul' ? 'mul' : 'mix', mode === 'mul' ? 8 : 5); add(q.answer, q.text, String(q.answer)); }
    }
    const cards = [];
    pairs.forEach(([v, a, b], i) => { cards.push({ v, t: a, id: i }); cards.push({ v, t: b, id: i }); });
    return shuffle(cards);
  }

  function mount(host) {
    let mode = MS.store.get('pairs-mode', 'mul');
    if (!MODES.some(m => m[0] === mode)) mode = 'mul';
    host.innerHTML =
      '<div class="game-shell">' +
        '<div class="game-bar">' +
          '<span class="stat"><b data-moves>0</b><span>ходы</span></span>' +
          '<span class="stat"><b data-found>0 / ' + N + '</b><span>пары</span></span>' +
          '<span class="stat"><b data-time>0:00</b><span>время</span></span><span class="grow"></span>' +
          '<button class="btn sm" data-menu>' + icon('refresh') + 'Заново</button>' +
          '<button class="btn sm icon" data-sound></button>' +
        '</div>' +
        '<div class="pairs-grid" data-grid></div>' +
        '<div class="overlay" data-ov></div>' +
      '</div>';
    const grid = $('[data-grid]', host), ov = $('[data-ov]', host);
    let P = null, timer = 0, lockT = 0;

    function fresh() { return { cards: [], open: [], found: 0, moves: 0, start: 0, lock: false, running: false }; }
    P = fresh();
    function hud() {
      $('[data-moves]', host).textContent = P.moves;
      $('[data-found]', host).textContent = P.found + ' / ' + N;
      $('[data-time]', host).textContent = fmtTime(P.start ? (performance.now() - P.start) / 1000 : 0);
    }
    function draw() {
      grid.innerHTML = P.cards.map((c, i) => '<button class="pcard" data-i="' + i + '" aria-label="Карточка ' + (i + 1) + '"><span class="in">' +
        '<span class="face back-f"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" aria-hidden="true"><path d="M9 9a3 3 0 1 1 4.2 2.8c-.8.4-1.2 1-1.2 1.9V15"/><path d="M12 18.5h.01"/></svg></span>' +
        '<span class="face front">' + md(c.t) + '</span></span></button>').join('');
    }
    function flip(i) {
      if (!P.running || P.lock) return;
      const c = P.cards[i], el = grid.children[i];
      if (c.done || P.open.includes(i)) return;
      if (!P.start) { P.start = performance.now(); timer = setInterval(hud, 500); }
      P.open.push(i); el.classList.add('open'); el.setAttribute('aria-label', 'Открыта: ' + MS.fmt.plain(c.t));
      if (P.open.length < 2) return;
      P.moves++;
      const [a, b] = P.open, ca = P.cards[a], cb = P.cards[b];
      if (Math.abs(ca.v - cb.v) < 1e-9) {
        ca.done = cb.done = true; P.found++; P.open = [];
        [a, b].forEach(k => { grid.children[k].classList.add('done'); grid.children[k].setAttribute('aria-label', 'Найдена пара: ' + MS.fmt.plain(P.cards[k].t)); });
        sfx.ok(); hud();
        if (P.found === N) setTimeout(win, 450);
      } else {
        P.lock = true; sfx.bad();
        [a, b].forEach(k => grid.children[k].classList.add('miss'));
        lockT = setTimeout(() => {
          [a, b].forEach(k => { const e = grid.children[k]; if (e) { e.classList.remove('open', 'miss'); e.setAttribute('aria-label', 'Карточка ' + (k + 1)); } });
          P.open = []; P.lock = false;
        }, 850);
        hud();
      }
    }
    function soundBtn() {
      const m = MS.ui.muted(), label = m ? 'Включить звук' : 'Выключить звук';
      host.querySelectorAll('[data-sound]').forEach(x => { x.innerHTML = icon(m ? 'mute' : 'sound'); x.setAttribute('aria-label', label); x.title = label; });
    }
    function menu() {
      clearInterval(timer); clearTimeout(lockT);
      P = fresh(); P.cards = deck(mode); draw(); hud();
      const best = MS.store.best('pairs-' + mode);
      ov.innerHTML = '<div class="panel"><h2>Пары</h2><p class="muted">Переворачивайте по две карточки. Если значения равны — пара найдена. Найдите все ' + N + ' пар за наименьшее число ходов.</p>' +
        '<div class="chips" role="group" aria-label="Набор карточек">' + MODES.map(m => '<button class="chip" data-mode="' + m[0] + '" aria-pressed="' + (m[0] === mode) + '">' + esc(m[1]) + '</button>').join('') + '</div>' +
        (best ? '<p class="small">Рекорд: <b>' + best + ' ' + MS.gen.plural(best, 'ход', 'хода', 'ходов') + '</b></p>' : '') +
        '<button class="btn primary lg" data-play>' + icon('play') + 'Играть</button></div>';
      ov.classList.remove('hidden'); MS.ui.fitOverlay(ov);
    }
    function play() {
      clearInterval(timer); clearTimeout(lockT);
      P = fresh(); P.cards = deck(mode); P.running = true; draw(); hud();
      MS.store.set('pairs-mode', mode);
      ov.classList.add('hidden'); ov.innerHTML = ''; MS.ui.fitOverlay(ov);
      reveal(host);
      const first = grid.querySelector('button'); if (first) try { first.focus({ preventScroll: true }); } catch (e) { /* нет фокуса */ }
    }
    function win() {
      clearInterval(timer); P.running = false; sfx.level();
      const time = (performance.now() - P.start) / 1000;
      const rec = MS.store.setBest('pairs-' + mode, P.moves, true);
      MS.store.setBest('pairs', P.moves, true);
      ov.innerHTML = '<div class="panel"><h2>Все пары найдены!</h2>' +
        '<div class="score-line"><span class="score-big">' + P.moves + '</span><span class="muted">' + MS.gen.plural(P.moves, 'ход', 'хода', 'ходов') + '</span>' + (rec ? '<span class="badge red">' + icon('trophy') + ' новый рекорд!</span>' : '') + '</div>' +
        '<div class="result-stats"><span>Время: ' + fmtTime(time) + '</span><span>Идеально — ' + N + ' ходов</span></div>' +
        '<div class="row"><button class="btn primary lg" data-play>' + icon('refresh') + 'Ещё раз</button><button class="btn" data-menu>Другой набор</button></div></div>';
      ov.classList.remove('hidden'); MS.ui.fitOverlay(ov);
      if (P.moves <= N + 4) MS.ui.confetti();
    }
    host.addEventListener('click', e => {
      const t = e.target.closest('button');
      if (!t) return;
      if (t.dataset.i !== undefined) flip(+t.dataset.i);
      else if (t.dataset.mode) { mode = t.dataset.mode; menu(); }
      else if (t.hasAttribute('data-play')) play();
      else if (t.hasAttribute('data-menu')) menu();
      else if (t.hasAttribute('data-sound')) { MS.store.set('mute', !MS.ui.muted()); soundBtn(); }
    });
    soundBtn(); menu();
    return { destroy() { clearInterval(timer); clearTimeout(lockT); } };
  }
  MS.games.pairs = { mount, deck };
})(window);
