/* Прохождение теста: стартовый экран, вопросы, таймер, проверка, результат и разбор. */
(function (root) {
  'use strict';
  const MS = root.MS;
  const { icon, esc, md, $, fmtTime, plural, gradeWord, pct, markSvg, ring, toast, modal, confirm, copy } = MS.ui;
  const LET = ['А', 'Б', 'В', 'Г', 'Д', 'Е', 'Ж', 'З'];

  let el = null, spec = null, A = null, view = 'start', last = null, timerId = 0;

  const empty = v => v === null || v === undefined || String(v).trim() === '';
  const okAt = (at, i) => !empty(at.answers[i]) && MS.gen.check(at.questions[i], at.answers[i]);
  const save = () => { if (A) MS.store.saveAttempt(A); };
  const elapsed = at => Math.round((Date.now() - at.started) / 1000);
  const remaining = at => (at.limit ? at.limit - elapsed(at) : Infinity);

  function routeFor(src) {
    if (!src) return 'tests';
    if (src.kind === 'bank') return 'test-' + src.id;
    if (src.kind === 'own') return 'test-u-' + src.id;
    return 't-' + src.code;
  }
  function bestFor(key) {
    let best = null;
    for (const r of MS.store.results()) if (r.testKey === key) { const p = pct(r.score, r.max); if (best === null || p > best) best = p; }
    return best;
  }
  function ansHtml(a) {
    const t = String(a).trim();
    let m = t.match(/^(-?)(\d+)\/(\d+)$/);
    if (m) return md('$' + m[1] + '\\frac{' + m[2] + '}{' + m[3] + '}$');
    m = t.match(/^(-?\d+)\s+(\d+)\/(\d+)$/);
    if (m) return md('$' + m[1] + '\\frac{' + m[2] + '}{' + m[3] + '}$');
    if (/^-?\d[\d\s]*([.,]\d+)?$/.test(t)) return md('$' + t.replace(/\s/g, '') + '$');
    return md(t);
  }
  const correctHtml = q => (q.type === 'choice' ? md(q.options[q.correct]) : ansHtml(q.answer));
  const yourHtml = (q, v) => (empty(v) ? '<i class="muted">нет ответа</i>' : q.type === 'choice' ? md(q.options[v]) : esc(v));

  /* ---------- запуск ---------- */
  function open(container, s) {
    destroy();
    el = container; spec = s; last = null;
    const at = MS.store.attempt();
    A = null; view = 'start';
    el.addEventListener('click', onClick);
    el.addEventListener('input', onInput);
    root.document.addEventListener('keydown', onKey);
    render();
    if (at && at.key === s.key && s.resume) resume(at);
  }
  function destroy() {
    stopTimer();
    if (el) { el.removeEventListener('click', onClick); el.removeEventListener('input', onInput); }
    root.document.removeEventListener('keydown', onKey);
    el = null; A = null;
  }
  function resume(at) {
    A = at; view = 'run';
    if (remaining(A) <= 0) { finish(true); return; }
    render(true); startTimer();
  }
  function begin(mode) {
    const name = ($('#st-name', el).value || '').trim().slice(0, 60), group = ($('#st-group', el).value || '').trim().slice(0, 20);
    MS.store.saveStudent({ name, group });
    const seed = MS.gen.newSeed();
    const questions = MS.bank.build(spec.test, seed);
    if (!questions.length) { toast('В этом тесте нет заданий', 'alert'); return; }
    A = {
      key: spec.key, title: spec.title, src: spec.src, mode, name, group, seed, started: Date.now(),
      limit: mode === 'exam' && spec.minutes ? spec.minutes * 60 : 0, questions,
      answers: questions.map(() => null), checked: questions.map(() => false), hints: questions.map(() => false), cur: 0
    };
    save(); view = 'run'; render(true); startTimer();
    root.scrollTo(0, 0);
  }

  /* ---------- таймер ---------- */
  function startTimer() { stopTimer(); timerId = setInterval(tick, 500); tick(); }
  function stopTimer() { if (timerId) clearInterval(timerId); timerId = 0; }
  function tick() {
    if (!A || view !== 'run' || !el) return;
    const t = $('.timer', el);
    if (A.limit) {
      const left = remaining(A);
      if (t) { t.querySelector('span').textContent = fmtTime(left); t.classList.toggle('low', left <= 60); }
      if (left <= 0) { toast('Время вышло — тест завершён', 'clock'); finish(true); }
    } else if (t) t.querySelector('span').textContent = fmtTime(elapsed(A));
  }

  /* ---------- отрисовка ---------- */
  function render(focus) {
    if (!el) return;
    if (view === 'start') el.innerHTML = startHtml();
    else if (view === 'run') el.innerHTML = runHtml();
    else el.innerHTML = resultHtml();
    el.querySelectorAll('[data-w]').forEach(x => { x.style.width = x.dataset.w + '%'; });
    if (view === 'run') {
      tick();
      if (focus) {
        const inp = $('#ans', el);
        if (inp && !inp.readOnly) try { inp.focus({ preventScroll: true }); } catch (e) { /* нет фокуса */ }
      }
    }
    if (view === 'result') {
      requestAnimationFrame(() => requestAnimationFrame(() => { const c = $('.ring .fg', el); if (c) c.setAttribute('stroke-dashoffset', c.dataset.off); }));
    }
  }

  function startHtml() {
    const st = MS.store.student(), at = MS.store.attempt();
    const best = bestFor(spec.key);
    const forced = spec.mode === 'exam';
    const resumeBox = at && at.key === spec.key && at.questions ? '<div class="note warn row"><span class="grow">' + icon('info') + ' У вас есть незаконченная попытка: отвечено ' +
      at.answers.filter(v => !empty(v)).length + ' из ' + at.questions.length + (at.limit ? ', осталось ' + fmtTime(Math.max(0, remaining(at))) : '') + '.</span>' +
      '<button class="btn sm primary" data-resume>Продолжить</button></div>' : '';
    const otherBox = at && at.key !== spec.key && at.questions ? '<div class="note">' + icon('info') + ' Незаконченный тест «' + esc(at.title) + '» будет сброшен, если начать этот. <a href="#' + esc(routeFor(at.src)) + '">Вернуться к нему</a></div>' : '';
    return '<div class="quiz">' +
      '<a class="back" href="#' + (spec.back || 'tests') + '">' + icon('arrowL') + (spec.backLabel || 'Все тесты') + '</a>' +
      '<section class="card sheet grid start-card">' +
        '<div><div class="kicker">' + esc(spec.kicker || '') + '</div><h1>' + esc(spec.title) + '</h1>' + (spec.desc ? '<p class="muted desc">' + esc(spec.desc) + '</p>' : '') + '</div>' +
        resumeBox + otherBox +
        '<div class="start-facts"><span>' + icon('tests') + spec.count + ' ' + plural(spec.count, 'задание', 'задания', 'заданий') + '</span>' +
          (spec.minutes ? '<span>' + icon('clock') + spec.minutes + ' мин на контрольную</span>' : '<span>' + icon('clock') + 'Без ограничения времени</span>') +
          (spec.generated ? '<span>' + icon('refresh') + 'Каждый раз новые числа</span>' : '') +
          (best !== null ? '<span class="red">' + icon('trophy') + 'Ваш лучший результат: ' + best + '%</span>' : '') + '</div>' +
        '<div class="form-grid">' +
          '<label class="field"><span>Имя и фамилия</span><input type="text" id="st-name" maxlength="60" autocomplete="name" placeholder="Например, Алина Каримова" value="' + esc(st.name) + '"></label>' +
          '<label class="field"><span>Класс</span><input type="text" id="st-group" maxlength="20" placeholder="Например, 7Б" value="' + esc(st.group) + '"></label>' +
        '</div>' +
        (forced ? '<div class="note">' + icon('lock') + ' Учитель настроил этот тест как <b>контрольную</b>: правильные ответы и разбор появятся после завершения.</div>'
          : '<div class="mode-pick" role="radiogroup" aria-label="Режим">' +
            '<label><input type="radio" name="mode" value="exam" checked><span><b>Контрольная</b><small>' + (spec.minutes ? 'Таймер ' + spec.minutes + ' мин. ' : '') + 'Ответы и разбор — в конце. Можно отправить результат учителю.</small></span></label>' +
            '<label><input type="radio" name="mode" value="train"><span><b>Тренировка</b><small>Без таймера. Проверка и объяснение сразу после каждого ответа.</small></span></label>' +
          '</div>') +
        '<div class="row"><button class="btn primary lg" data-start>Начать ' + icon('arrowR') + '</button></div>' +
      '</section></div>';
  }

  function runHtml() {
    const n = A.questions.length, i = A.cur, q = A.questions[i];
    const train = A.mode === 'train', checked = train && A.checked[i];
    const done = A.answers.filter(v => !empty(v)).length;
    const dots = A.questions.map((_, k) => {
      let c = 'dot';
      if (train && A.checked[k]) c += okAt(A, k) ? ' ok' : ' bad';
      else if (!empty(A.answers[k])) c += ' done';
      if (k === i) c += ' cur';
      return '<button class="' + c + '" data-go="' + k + '" aria-label="Задание ' + (k + 1) + '"' + (k === i ? ' aria-current="step"' : '') + '>' + (k + 1) + '</button>';
    }).join('');

    let body = '';
    if (q.type === 'choice') {
      const short = q.options.length === 4 && q.options.every(o => MS.fmt.plain(o).length <= 16);
      body = '<div class="opts' + (short ? ' two' : '') + '" role="group" aria-label="Варианты ответа">' + q.options.map((o, k) => {
        let c = 'opt';
        if (checked) c += k === q.correct ? ' right' : (k === A.answers[i] ? ' wrong' : '');
        else if (A.answers[i] === k) c += ' sel';
        return '<button class="' + c + '" data-opt="' + k + '" aria-pressed="' + (A.answers[i] === k) + '"' + (checked ? ' disabled' : '') + '><span class="let">' + LET[k] + '</span><span>' + md(o) + '</span></button>';
      }).join('') + '</div>';
    } else {
      const v = empty(A.answers[i]) ? '' : A.answers[i];
      const c = checked ? (okAt(A, i) ? 'right' : 'wrong') : '';
      body = '<div class="inp-row"><input type="text" id="ans" class="' + c + '" value="' + esc(v) + '" placeholder="Ваш ответ" aria-label="Ваш ответ" autocomplete="off" autocapitalize="off" autocorrect="off" spellcheck="false" enterkeyhint="next"' + (checked ? ' readonly' : '') + '>' +
        (train && !checked ? '<button class="btn primary" data-check>' + icon('check') + 'Проверить</button>' : '') +
        (train && !checked && q.hint && !A.hints[i] ? '<button class="btn ghost" data-hint>' + icon('bulb') + 'Подсказка</button>' : '') + '</div>' +
        (A.hints[i] && q.hint ? '<div class="note">' + icon('bulb') + ' ' + md(q.hint) + '</div>' : '') +
        '<p class="inp-hint">Дробь пишите через косую черту (3/4), десятичную — через запятую (2,5).</p>';
    }
    let fb = '';
    if (checked) {
      const good = okAt(A, i);
      fb = '<div class="fb ' + (good ? 'ok' : 'bad') + '" role="status"><b>' + icon(good ? 'check' : 'x') + (good ? 'Верно!' : 'Неверно') + '</b>' +
        (good ? '' : '<div>Правильный ответ: ' + correctHtml(q) + '</div>') + (q.explain ? '<div class="exp">' + md(q.explain) + '</div>' : '') + '</div>';
    }
    const lastQ = i === n - 1;
    let next;
    if (train && !checked) next = '<button class="btn" data-next>' + (lastQ ? 'Завершить' : 'Пропустить') + icon('arrowR') + '</button>';
    else next = '<button class="btn primary" data-next>' + (lastQ ? 'Завершить тест' : 'Дальше') + icon('arrowR') + '</button>';

    return '<div class="quiz">' +
      '<div class="qbar"><div class="row1"><span class="title">' + esc(A.title) + '</span>' +
        '<span class="timer" title="' + (A.limit ? 'Осталось времени' : 'Прошло времени') + '">' + icon('clock') + '<span>0:00</span></span>' +
        '<button class="btn sm" data-finish>Завершить</button></div>' +
        '<div class="bar" role="progressbar" aria-valuemin="0" aria-valuemax="' + n + '" aria-valuenow="' + done + '" aria-label="Отвечено"><i data-w="' + pct(done, n) + '"></i></div></div>' +
      '<div class="dots">' + dots + '</div>' +
      '<article class="card sheet grid qcard" aria-live="polite">' +
        '<div class="qnum">Задание ' + (i + 1) + '<small>' + (i + 1) + ' из ' + n + (q.topic ? ' · ' + esc(q.topic) : '') + (train ? ' · тренировка' : '') + '</small></div>' +
        '<div class="qtext">' + md(q.q) + '</div>' + (q.fig || '') + body + fb +
      '</article>' +
      '<div class="qnav"><button class="btn" data-prev' + (i === 0 ? ' disabled' : '') + '>' + icon('arrowL') + 'Назад</button><span class="grow"></span>' + next + '</div>' +
      '<p class="kbd-hint">Клавиатура: <kbd>1</kbd>–<kbd>' + Math.max(2, q.options ? q.options.length : 4) + '</kbd> — выбрать ответ, <kbd>Enter</kbd> — дальше, <kbd>←</kbd> <kbd>→</kbd> — между заданиями.</p>' +
    '</div>';
  }

  function resultHtml() {
    const r = last.result, p = pct(r.score, r.max), g = MS.store.grade(p);
    const review = last.questions.map((q, i) => {
      const good = r.marks[i] === '1';
      return '<div class="rv ' + (good ? 'ok' : 'bad') + '"><span class="n">' + (i + 1) + '</span><div>' +
        '<div class="q">' + md(q.q) + '</div>' + (q.fig || '') +
        '<div class="a"><span>Ваш ответ: <span class="yours' + (good ? '' : ' bad') + '">' + yourHtml(q, last.answers[i]) + '</span></span>' +
        (good ? '<span class="right">' + icon('check') + ' верно</span>' : '<span>Правильно: <span class="right">' + correctHtml(q) + '</span></span>') + '</div>' +
        (q.explain ? '<div class="exp">' + md(q.explain) + '</div>' : '') + '</div></div>';
    }).join('');
    const wrong = r.max - r.score;
    return '<div class="quiz">' +
      '<a class="back" href="#' + (spec.back || 'tests') + '">' + icon('arrowL') + (spec.backLabel || 'Все тесты') + '</a>' +
      '<section class="card sheet result-card">' +
        markSvg(g, 'corner') +
        '<div class="result-head">' + ring(p) + '<div>' +
          '<div class="kicker">' + esc(r.title) + '</div><h2>' + gradeWord(g) + '</h2>' +
          '<div class="result-stats"><span>Верно: ' + r.score + ' из ' + r.max + '</span><span>Оценка: ' + g + '</span><span>' + icon('clock') + ' ' + fmtTime(r.time) + '</span>' +
            '<span>' + (r.mode === 'train' ? 'Тренировка' : 'Контрольная') + '</span></div>' +
          (r.name ? '<p class="muted small who">' + esc(r.name) + (r.group ? ', ' + esc(r.group) : '') + '</p>' : '') +
          '<div class="row actions-row">' +
            '<button class="btn primary" data-send>' + icon('send') + 'Отправить учителю</button>' +
            '<button class="btn" data-again>' + icon('refresh') + 'Ещё раз</button>' +
          '</div>' +
        '</div></div>' +
      '</section>' +
      '<section class="card sec"><div class="sec-head"><h2 class="sec-title">Разбор заданий</h2><span class="muted">' +
        (wrong ? 'Ошибок: ' + wrong + ' — посмотрите объяснения' : 'Без единой ошибки!') + '</span></div>' +
        '<div class="review">' + review + '</div></section>' +
    '</div>';
  }

  /* ---------- действия ---------- */
  function go(k) {
    if (!A) return;
    A.cur = Math.max(0, Math.min(A.questions.length - 1, k));
    save(); render(true);
    const card = $('.qcard', el);
    if (card && card.getBoundingClientRect().top < 60) root.scrollTo({ top: root.scrollY + card.getBoundingClientRect().top - 150, behavior: 'smooth' });
  }
  function checkCur() {
    const i = A.cur;
    if (empty(A.answers[i])) { const inp = $('#ans', el); if (inp) inp.focus(); toast('Сначала введите ответ', 'info'); return; }
    A.checked[i] = true; save(); render(false);
    const nb = $('[data-next]', el); if (nb) try { nb.focus({ preventScroll: true }); } catch (e) { /* нет фокуса */ }
  }
  function primary() {
    const i = A.cur, q = A.questions[i];
    if (A.mode === 'train' && !A.checked[i] && q.type === 'input' && !empty(A.answers[i])) { checkCur(); return; }
    if (i < A.questions.length - 1) go(i + 1); else finish(false);
  }
  async function finish(auto) {
    if (!A) return;
    if (!auto) {
      const left = A.answers.filter(empty).length;
      const msg = left ? 'Без ответа ' + plural(left, 'осталось', 'осталось', 'осталось') + ' ' + left + ' ' + plural(left, 'задание', 'задания', 'заданий') + ' — они будут засчитаны как неверные.' : 'Проверим ответы и поставим оценку.';
      if (!(await confirm('Завершить тест?', msg, 'Завершить'))) return;
      if (!A) return;
    }
    stopTimer();
    const at = A;
    const marks = at.questions.map((q, i) => (okAt(at, i) ? '1' : '0')).join('');
    const score = marks.split('').filter(x => x === '1').length;
    let time = elapsed(at); if (at.limit) time = Math.min(time, at.limit);
    const r = MS.store.addResult({ name: at.name, group: at.group, title: at.title, testKey: at.key, score, max: at.questions.length, date: Date.now(), time, marks, mode: at.mode, source: 'local' });
    last = { result: r, questions: at.questions, answers: at.answers };
    MS.store.saveAttempt(null);
    A = null; view = 'result';
    render(); root.scrollTo(0, 0);
    if (MS.store.grade(pct(score, at.questions.length)) === 5) setTimeout(MS.ui.confetti, 450);
  }

  async function sendToTeacher() {
    const r = last.result;
    if (!r.name) {
      const name = await modal({
        title: 'Как вас зовут?', html: '<p>Учитель должен понять, чей это результат.</p><label class="field"><span>Имя и фамилия</span><input type="text" id="nm" maxlength="60" autofocus></label>',
        actions: [{ label: 'Отмена', value: null }, { label: 'Готово', cls: 'primary', onClick: box => { const v = $('#nm', box).value.trim(); if (!v) { $('#nm', box).focus(); return false; } r.name = v; return true; } }]
      });
      if (!name || !r.name) return;
      const st = MS.store.student(); st.name = r.name; MS.store.saveStudent(st);
      const all = MS.store.results(); const x = all.find(y => y.id === r.id); if (x) { x.name = r.name; MS.store.saveResults(all); }
      render();
    }
    const code = await MS.share.resultCode(r);
    const p = pct(r.score, r.max), g = MS.store.grade(p);
    const s = MS.store.settings();
    const summary = r.name + (r.group ? ' (' + r.group + ')' : '') + ' — «' + r.title + '»: ' + r.score + ' из ' + r.max + ' (' + p + '%), оценка ' + g + '.';
    const url = MS.share.baseUrl();
    const tg = url ? MS.share.telegram(summary + '\nКод для журнала: ' + code, url) : MS.share.telegram(summary, code);
    const tgUser = (s.telegram || '').replace(/^@/, '').replace(/[^A-Za-z0-9_]/g, '');
    modal({
      title: 'Отправить учителю',
      html: '<p>Скопируйте код и отправьте его учителю — в Telegram или любом мессенджере. Учитель вставит код в журнал на этом сайте.</p>' +
        '<div class="codebox" id="rcode">' + esc(code) + '</div>' +
        '<div class="row"><button class="btn primary" data-copy>' + icon('copy') + 'Скопировать код</button>' +
        '<a class="btn" href="' + esc(tg) + '" target="_blank" rel="noopener">' + icon('send') + 'Поделиться в Telegram</a></div>' +
        (tgUser ? '<p class="small muted">Telegram учителя: <a href="https://t.me/' + esc(tgUser) + '" target="_blank" rel="noopener">@' + esc(tgUser) + '</a></p>' : '') +
        '<p class="small muted">В коде: имя, класс, тест, баллы и какие задания решены верно. Код защищён от исправлений: изменённый код учитель увидит как подозрительный.</p>',
      onOpen: box => box.addEventListener('click', e => { if (e.target.closest('[data-copy]')) copy(code, 'Код скопирован'); })
    });
  }

  function onClick(e) {
    const t = e.target.closest('button, a');
    if (!t || !el.contains(t)) return;
    if (t.hasAttribute('data-start')) {
      const mode = spec.mode === 'exam' ? 'exam' : ((el.querySelector('input[name=mode]:checked') || {}).value || 'exam');
      const at = MS.store.attempt();
      if (at && at.questions && at.key !== spec.key) {
        confirm('Начать новый тест?', 'Незаконченный тест «' + at.title + '» будет сброшен.', 'Начать').then(y => { if (y) begin(mode); });
      } else begin(mode);
    } else if (t.hasAttribute('data-resume')) { const at = MS.store.attempt(); if (at) resume(at); }
    else if (!A && view === 'result') {
      if (t.hasAttribute('data-send')) sendToTeacher();
      else if (t.hasAttribute('data-again')) { view = 'start'; render(); root.scrollTo(0, 0); }
    } else if (A) {
      if (t.dataset.opt !== undefined) choose(+t.dataset.opt);
      else if (t.dataset.go !== undefined) go(+t.dataset.go);
      else if (t.hasAttribute('data-prev')) go(A.cur - 1);
      else if (t.hasAttribute('data-next')) { if (A.cur < A.questions.length - 1) go(A.cur + 1); else finish(false); }
      else if (t.hasAttribute('data-check')) checkCur();
      else if (t.hasAttribute('data-hint')) { A.hints[A.cur] = true; save(); render(false); }
      else if (t.hasAttribute('data-finish')) finish(false);
    }
  }
  function choose(k) {
    const i = A.cur, q = A.questions[i];
    if (q.type !== 'choice' || k >= q.options.length) return;
    if (A.mode === 'train' && A.checked[i]) return;
    A.answers[i] = k;
    if (A.mode === 'train') A.checked[i] = true;
    save(); render(false);
    const nb = $('[data-next]', el); if (nb) try { nb.focus({ preventScroll: true }); } catch (e) { /* нет фокуса */ }
  }
  function onInput(e) {
    if (!A || e.target.id !== 'ans') return;
    A.answers[A.cur] = e.target.value.slice(0, 80);
    save();
    const dot = el.querySelector('[data-go="' + A.cur + '"]');
    if (dot && A.mode !== 'train') dot.classList.toggle('done', !empty(A.answers[A.cur]));
    const done = A.answers.filter(v => !empty(v)).length, bar = $('.bar > i', el);
    if (bar) bar.style.width = pct(done, A.questions.length) + '%';
  }
  function onKey(e) {
    if (!A || view !== 'run' || !el || root.document.querySelector('.modal-back')) return;
    if (e.ctrlKey || e.metaKey || e.altKey) return;
    const inField = e.target && /^(INPUT|TEXTAREA|SELECT)$/.test(e.target.tagName);
    if (e.key === 'Enter') {
      if (e.target && e.target.tagName === 'BUTTON' && !e.target.hasAttribute('data-next')) return;
      e.preventDefault(); primary(); return;
    }
    if (inField) return;
    if (/^[1-8]$/.test(e.key)) { e.preventDefault(); choose(+e.key - 1); }
    else if (e.key === 'ArrowRight') { e.preventDefault(); go(A.cur + 1); }
    else if (e.key === 'ArrowLeft') { e.preventDefault(); go(A.cur - 1); }
  }

  MS.quiz = { open, destroy, routeFor, bestFor, ansHtml, correctHtml };
})(window);
