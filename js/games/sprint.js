/* Игра «Верно или неверно»: 60 секунд, оцените как можно больше равенств. */
(function (root) {
  'use strict';
  const MS = root.MS;
  const { icon, esc, $, sfx, reveal } = MS.ui;
  MS.games = MS.games || {};
  const MODES = [['add', '+', 'сложение'], ['sub', '−', 'вычитание'], ['mul', '×', 'умножение'], ['div', ':', 'деление'], ['mix', '+ − × :', 'всё вместе'], ['eq', 'x', 'уравнения'], ['sq', 'x²', 'квадраты и корни']];
  const DURATION = 60;

  function mount(host) {
    let mode = MS.store.get('sprint-mode', 'mul');
    if (!MODES.some(m => m[0] === mode)) mode = 'mul';
    host.innerHTML =
      '<div class="game-shell">' +
        '<div class="game-bar">' +
          '<span class="stat"><b data-score>0</b><span>очки</span></span>' +
          '<span class="stat"><b data-streak>0</b><span>серия</span></span>' +
          '<span class="stat"><b data-time>60</b><span>секунд</span></span><span class="grow"></span>' +
          '<button class="btn sm icon" data-sound></button>' +
        '</div>' +
        '<div class="time-bar" data-tbar><i data-tfill></i></div>' +
        '<div class="sprint-stage"><div><div class="sprint-q" data-q aria-live="polite">6 × 7 = 42</div><p class="muted small mt" data-sub>Это равенство верное?</p></div></div>' +
        '<div class="sprint-btns"><button class="btn no" data-ans="0">' + icon('x') + 'Неверно <kbd>←</kbd></button><button class="btn yes" data-ans="1">' + icon('check') + 'Верно <kbd>→</kbd></button></div>' +
        '<div class="overlay" data-ov></div>' +
      '</div>';
    const ov = $('[data-ov]', host), qEl = $('[data-q]', host);
    let S = null, timer = 0, flashT = 0;

    function fresh() { return { running: false, score: 0, streak: 0, best: 0, right: 0, wrong: 0, start: 0, cur: null, mistakes: [] }; }
    S = fresh();
    const mult = () => 1 + Math.min(4, Math.floor(S.streak / 5));
    const left = () => Math.max(0, DURATION - (performance.now() - S.start) / 1000);

    function next() {
      const level = 1 + Math.min(9, Math.floor(S.right / 6));
      let st;
      do { st = MS.gen.statement(mode, level); } while (S.cur && st.text === S.cur.text);
      S.cur = st; qEl.textContent = st.text;
    }
    function answer(v) {
      if (!S.running) return;
      const good = (v === 1) === S.cur.truth;
      if (good) { S.right++; S.streak++; S.best = Math.max(S.best, S.streak); S.score += 10 * mult(); sfx.ok(); }
      else { S.wrong++; S.streak = 0; if (S.mistakes.length < 12) S.mistakes.push(S.cur); sfx.bad(); }
      const st = $('.sprint-stage', host);
      st.classList.remove('flash-ok', 'flash-bad'); void st.offsetWidth;
      st.classList.add(good ? 'flash-ok' : 'flash-bad');
      clearTimeout(flashT); flashT = setTimeout(() => st.classList.remove('flash-ok', 'flash-bad'), 300);
      hud(); next();
    }
    function hud() {
      $('[data-score]', host).textContent = S.score;
      $('[data-streak]', host).textContent = S.streak + (mult() > 1 ? ' ×' + mult() : '');
      const l = S.running ? left() : DURATION;
      $('[data-time]', host).textContent = Math.ceil(l);
      $('[data-tfill]', host).style.width = (l / DURATION * 100) + '%';
      $('[data-tbar]', host).classList.toggle('low', l <= 10);
    }
    function tick() {
      if (!S.running) return;
      const l = left();
      hud();
      if (l <= 0) over();
    }
    function soundBtn() {
      const m = MS.ui.muted(), label = m ? 'Включить звук' : 'Выключить звук';
      host.querySelectorAll('[data-sound]').forEach(x => { x.innerHTML = icon(m ? 'mute' : 'sound'); x.setAttribute('aria-label', label); x.title = label; });
    }
    function menu() {
      S.running = false; clearInterval(timer);
      const best = MS.store.best('sprint-' + mode);
      ov.innerHTML = '<div class="panel"><h2>Верно или неверно</h2>' +
        '<p class="muted">За 60 секунд оцените как можно больше равенств. Каждые 5 верных ответов подряд увеличивают множитель очков.</p>' +
        '<div class="chips" role="group" aria-label="Режим">' + MODES.map(m => '<button class="chip" data-mode="' + m[0] + '" aria-pressed="' + (m[0] === mode) + '" title="' + m[2] + '">' + esc(m[1]) + '</button>').join('') + '</div>' +
        '<p class="small"><b>' + esc(MODES.find(m => m[0] === mode)[2].replace(/^./, c => c.toUpperCase())) + '</b>' + (best ? ' · рекорд: ' + best : '') + '</p>' +
        '<button class="btn primary lg" data-play>' + icon('play') + 'Старт</button>' +
        '<p class="small muted">Клавиши: <kbd>←</kbd> — неверно, <kbd>→</kbd> — верно.</p></div>';
      ov.classList.remove('hidden'); MS.ui.fitOverlay(ov);
      hud();
    }
    function play() {
      S = fresh(); S.running = true; S.start = performance.now();
      MS.store.set('sprint-mode', mode);
      ov.classList.add('hidden'); ov.innerHTML = ''; MS.ui.fitOverlay(ov);
      next(); hud(); reveal(host);
      clearInterval(timer); timer = setInterval(tick, 200);
      const b = $('[data-ans="1"]', host); if (b) try { b.focus({ preventScroll: true }); } catch (e) { /* нет фокуса */ }
    }
    function over() {
      S.running = false; clearInterval(timer); sfx.over();
      const rec = MS.store.setBest('sprint-' + mode, S.score);
      MS.store.setBest('sprint', S.score);
      const acc = S.right + S.wrong ? Math.round(S.right / (S.right + S.wrong) * 100) : 0;
      ov.innerHTML = '<div class="panel"><h2>Время вышло!</h2>' +
        '<div class="score-line"><span class="score-big">' + S.score + '</span><span class="muted">' + MS.gen.plural(S.score, 'очко', 'очка', 'очков') + '</span>' + (rec && S.score ? '<span class="badge red">' + icon('trophy') + ' новый рекорд!</span>' : '') + '</div>' +
        '<div class="result-stats"><span>Верно: ' + S.right + '</span><span>Ошибок: ' + S.wrong + '</span><span>Точность: ' + acc + '%</span><span>Лучшая серия: ' + S.best + '</span></div>' +
        (S.mistakes.length ? '<div class="missed"><b>Где ошиблись — правильно так:</b>' + S.mistakes.map(m => '<div><span>' + esc(m.text) + '</span><b>' + (m.truth ? 'верно' : esc(m.correct)) + '</b></div>').join('') + '</div>' : '') +
        '<div class="row"><button class="btn primary lg" data-play>' + icon('refresh') + 'Ещё раз</button><button class="btn" data-menu>Другой режим</button></div></div>';
      ov.classList.remove('hidden'); MS.ui.fitOverlay(ov);
      hud();
    }

    host.addEventListener('click', e => {
      const t = e.target.closest('button');
      if (!t) return;
      if (t.dataset.ans !== undefined) answer(+t.dataset.ans);
      else if (t.dataset.mode) { mode = t.dataset.mode; menu(); }
      else if (t.hasAttribute('data-play')) play();
      else if (t.hasAttribute('data-menu')) menu();
      else if (t.hasAttribute('data-sound')) { MS.store.set('mute', !MS.ui.muted()); soundBtn(); }
    });
    function onKey(e) {
      if (root.document.querySelector('.modal-back') || e.ctrlKey || e.metaKey || e.altKey) return;
      if (e.target && /^(INPUT|TEXTAREA|SELECT)$/.test(e.target.tagName)) return;
      if (S.running) {
        if (e.key === 'ArrowLeft' || e.key === 'n' || e.key === 'т') { e.preventDefault(); answer(0); }
        else if (e.key === 'ArrowRight' || e.key === 'y' || e.key === 'н') { e.preventDefault(); answer(1); }
        else if (e.key === 'Enter' || e.key === ' ') e.preventDefault();
      } else if (e.key === 'Enter' && e.target.tagName !== 'BUTTON' && ov.querySelector('[data-play]')) { e.preventDefault(); play(); }
    }
    root.document.addEventListener('keydown', onKey);
    soundBtn(); menu();
    return { destroy() { clearInterval(timer); clearTimeout(flashT); root.document.removeEventListener('keydown', onKey); } };
  }
  MS.games.sprint = { mount };
})(window);
