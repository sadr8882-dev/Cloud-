/* Каркас сайта: навигация, главная, каталог тестов, игры, запуск. */
(function (root) {
  'use strict';
  const MS = root.MS;
  const doc = root.document;
  const { icon, esc, md, $, $$, plural, pct, toast, gradeWord } = MS.ui;
  const SITE = 'Математика с Diyor';
  const MONTHS = ['января', 'февраля', 'марта', 'апреля', 'мая', 'июня', 'июля', 'августа', 'сентября', 'октября', 'ноября', 'декабря'];
  const GAMES = [
    { id: 'blots', title: 'Кляксы', desc: 'Примеры падают на тетрадь чернильными кляксами. Решай, пока они не долетели до полей!', best: 'blots', unit: 'очков' },
    { id: 'sprint', title: 'Верно или неверно', desc: '60 секунд: оцени как можно больше равенств. Чем длиннее серия, тем больше очков.', best: 'sprint', unit: 'очков' },
    { id: 'pairs', title: 'Пары', desc: 'Переворачивай карточки и находи пары: пример и его ответ. Память плюс устный счёт.', best: 'pairs', unit: 'ходов', lower: true }
  ];

  let current = null;
  const state = { grade: 0, q: '' };

  /* ---------- навигация ---------- */
  const NAV = [['home', 'Главная', 'home'], ['tests', 'Тесты', 'tests'], ['games', 'Игры', 'games'], ['teacher', 'Учителю', 'teacher']];
  function drawNav() {
    const html = NAV.map(([h, t, ic]) => '<a href="#' + h + '" data-sec="' + h + '">' + icon(ic) + '<span>' + t + '</span></a>').join('');
    $('[data-nav]').innerHTML = html;
    $('[data-tabbar]').innerHTML = html;
  }
  function markNav(sec) {
    $$('[data-sec]').forEach(a => { if (a.dataset.sec === sec) a.setAttribute('aria-current', 'page'); else a.removeAttribute('aria-current'); });
  }
  function applyTeacherName() {
    const n = MS.store.settings().name || 'Diyor';
    $$('[data-teacher-name]').forEach(x => { x.textContent = n; });
    $$('[data-year]').forEach(x => { x.textContent = new Date().getFullYear(); });
  }

  /* ---------- маршруты ---------- */
  function route() {
    let h = root.location.hash.slice(1);
    try { h = decodeURIComponent(h); } catch (e) { /* оставим как есть */ }
    if (!h) h = 'home';
    if (current && current.destroy) try { current.destroy(); } catch (e) { /* уже остановлено */ }
    current = null;
    MS.quiz.destroy();
    const main = $('#app');
    main.innerHTML = '<div class="wrap" data-page></div>';
    const page = $('[data-page]', main);
    let m, sec = 'home', title = '';

    if (h === 'home') { homePage(page); title = ''; }
    else if ((m = h.match(/^tests(?:-(\d{1,2}))?$/))) { sec = 'tests'; state.grade = m[1] ? +m[1] : (h === 'tests' ? state.grade : 0); testsPage(page); title = 'Тесты'; }
    else if ((m = h.match(/^test-u-([A-Za-z0-9]+)$/))) { sec = 'tests'; title = ownTest(page, m[1]); }
    else if ((m = h.match(/^test-([a-z0-9]+)$/))) { sec = 'tests'; title = bankTest(page, m[1]); }
    else if ((m = h.match(/^t-(T1[zp][A-Za-z0-9-]+)$/))) { sec = 'tests'; title = 'Тест от учителя'; codeTest(page, m[1]); }
    else if (h === 'games') { sec = 'games'; gamesPage(page); title = 'Игры'; }
    else if ((m = h.match(/^game-(blots|sprint|pairs)$/))) { sec = 'games'; title = gamePage(page, m[1]); }
    else if ((m = h.match(/^teacher(?:-(.+))?$/))) { sec = 'teacher'; title = 'Кабинет учителя'; current = MS.teacher.render(page, m[1] || ''); }
    else { root.location.replace('#home'); return; }

    markNav(sec);
    doc.title = title ? title + ' — ' + SITE : SITE + ' — тесты, тренажёры и игры';
    if (!route.keepScroll) root.scrollTo(0, 0);
    route.keepScroll = false;
  }

  /* ---------- главная ---------- */
  function heroSvg() {
    const d = new Date(), date = d.getDate() + ' ' + MONTHS[d.getMonth()];
    return '<svg class="hero-svg" viewBox="0 0 560 480" role="img" aria-label="Тетрадный лист: формулы, прямоугольный треугольник, график параболы и оценка пять">' +
      '<defs><pattern id="hgrid" width="20" height="20" patternUnits="userSpaceOnUse"><path class="gl" d="M20 0H0V20" fill="none"/></pattern>' +
      '<clipPath id="hclip"><rect x="40" y="34" width="450" height="404" rx="10"/></clipPath></defs>' +
      '<rect class="shadow" x="70" y="56" width="450" height="404" rx="10" transform="rotate(4 295 258)"/>' +
      '<rect class="paper" x="66" y="48" width="450" height="404" rx="10" transform="rotate(3.2 291 250)"/>' +
      '<g transform="rotate(-2.4 265 236)">' +
        '<rect class="shadow" x="44" y="40" width="450" height="404" rx="10"/>' +
        '<rect class="paper" x="40" y="34" width="450" height="404" rx="10"/>' +
        '<rect x="40" y="34" width="450" height="404" rx="10" fill="url(#hgrid)" clip-path="url(#hclip)"/>' +
        '<line class="margin" x1="420" y1="34" x2="420" y2="438"/>' +
        '<text class="ink-t" x="230" y="80" font-size="25" text-anchor="middle">' + esc(date) + '</text>' +
        '<text class="ink-t" x="230" y="108" font-size="25" text-anchor="middle">Классная работа</text>' +
        '<text class="ink-t" x="66" y="156" font-size="36">a² + b² = c²</text>' +
        '<path class="shade" d="M82 290 L82 192 L206 290 Z"/>' +
        '<path class="ink-s draw" d="M82 290 L82 192 L206 290 Z"/>' +
        '<path class="ink-s" d="M82 274 h16 v16" stroke-width="2.2"/>' +
        '<text class="ink-t" x="60" y="248" font-size="27">a</text><text class="ink-t" x="138" y="318" font-size="27">b</text><text class="ink-t" x="150" y="234" font-size="27">c</text>' +
        '<path class="ink-s" d="M258 296 H404 M396 290 l8 6 -8 6 M330 316 V164 M324 172 l6 -8 6 8" stroke-width="2.2"/>' +
        '<path class="red-s draw" d="M276 176 Q330 380 384 176"/>' +
        '<text class="ink-t" x="266" y="206" font-size="25" text-anchor="end">y = x²</text>' +
        '<path class="ink-s" d="M64 360 l8 -3 8 18 12 -36 h56" stroke-width="2.6"/>' +
        '<text class="ink-t" x="96" y="372" font-size="34">144 = 12</text>' +
        '<path class="red-s draw" d="M236 352 l9 11 l19 -26"/>' +
        '<text class="ink-t" x="64" y="420" font-size="31">(a + b)² = a² + 2ab + b²</text>' +
        '<g class="pop"><path class="red-s" d="M457 352c-21-2-33 13-31 32 2 18 17 28 33 26 17-2 26-16 24-31-2-15-15-26-33-23"/>' +
        '<text class="red-t" x="456" y="402" font-size="52" text-anchor="middle">5</text></g>' +
        '<text class="red-t" x="452" y="200" font-size="25" text-anchor="middle" transform="rotate(-8 452 200)">молодец!</text>' +
      '</g>' +
      '<g transform="translate(330 462) rotate(-24)">' +
        '<rect class="shadow" x="4" y="6" width="214" height="20" rx="3"/>' +
        '<rect class="eraser" x="196" y="0" width="22" height="20" rx="4"/><rect class="ferrule" x="186" y="0" width="12" height="20"/>' +
        '<rect class="pencil-body" x="30" y="0" width="158" height="20"/><rect class="pencil-edge" x="30" y="13" width="158" height="7"/>' +
        '<path class="wood" d="M30 0 L0 10 L30 20 Z"/><path class="lead-t" d="M9 7 L0 10 L9 13 Z"/>' +
      '</g>' +
      '<g transform="translate(2 352) rotate(-84)">' +
        '<rect class="ruler" x="0" y="0" width="230" height="36" rx="4"/>' +
        Array.from({ length: 22 }, (_, i) => '<line class="tick" x1="' + (10 + i * 10) + '" y1="0" x2="' + (10 + i * 10) + '" y2="' + (i % 5 === 0 ? 14 : 8) + '"/>').join('') +
      '</g></svg>';
  }

  function dailyState() { return MS.store.get('daily', { solved: {}, shown: {} }); }
  function streak(ds, today) {
    let d = ds.solved[today] ? today : today - 1, k = 0;
    while (ds.solved[d]) { k++; d--; }
    return k;
  }
  function dailyHtml() {
    const p = MS.bank.todayProblem(), ds = dailyState();
    const solved = !!ds.solved[p.day], shown = !!ds.shown[p.day], st = streak(ds, p.day);
    return '<section class="card sheet grid daily" data-daily>' +
      '<div class="row between"><div class="kicker">Задача дня</div>' + (st ? '<span class="streak" title="Дней подряд">' + icon('flame') + st + ' ' + plural(st, 'день', 'дня', 'дней') + ' подряд</span>' : '') + '</div>' +
      '<p class="q">' + md(p.q) + '</p>' +
      (solved || shown ? '' : '<div class="ans-row"><input type="text" id="daily-ans" placeholder="Ответ" aria-label="Ответ на задачу дня" autocomplete="off" enterkeyhint="done"><button class="btn primary" data-daily-check>Проверить</button><button class="btn ghost" data-daily-show>Показать решение</button></div>') +
      (solved ? '<div class="fb ok"><b>' + icon('check') + 'Решено! Ответ: ' + esc(MS.gen.num(p.a)).replace(/\\,/g, ' ') + '</b><div class="exp">' + md(p.s) + '</div></div>' : '') +
      (shown && !solved ? '<div class="sol"><b>Ответ: ' + esc(String(p.a)) + '.</b> ' + md(p.s) + '<p class="small muted mt">Завтра будет новая задача — попробуйте решить её сами.</p></div>' : '') +
      '</section>';
  }
  function progressHtml() {
    const rs = MS.store.results().filter(r => r.source !== 'code');
    if (!rs.length) {
      return '<section class="card progress-card"><div class="kicker">Мой прогресс</div><p class="big hand mt-s">Пока пусто</p>' +
        '<p class="muted">Пройдите любой тест — здесь появятся ваши результаты, средний балл и рекорды в играх.</p>' +
        '<p class="mt"><a class="btn primary" href="#tests">Выбрать тест</a></p></section>';
    }
    const avg = Math.round(rs.reduce((s, r) => s + pct(r.score, r.max), 0) / rs.length);
    const fives = rs.filter(r => MS.store.grade(pct(r.score, r.max)) === 5).length;
    const lastR = rs[0];
    return '<section class="card progress-card"><div class="kicker">Мой прогресс</div>' +
      '<div class="mini-stats"><div><b>' + rs.length + '</b><span>' + plural(rs.length, 'тест', 'теста', 'тестов') + '</span></div><div><b>' + avg + '%</b><span>в среднем</span></div><div><b>' + fives + '</b><span>' + plural(fives, 'пятёрка', 'пятёрки', 'пятёрок') + '</span></div></div>' +
      '<p class="small muted mt">Последний: «' + esc(lastR.title) + '» — ' + lastR.score + ' из ' + lastR.max + ', оценка ' + MS.store.grade(pct(lastR.score, lastR.max)) + '</p>' +
      '<div class="hub-best">' + GAMES.map(g => { const b = MS.store.best(g.best); return b ? '<span>' + esc(g.title) + ': <b>' + b + '</b></span>' : ''; }).join('') + '</div>' +
      '</section>';
  }
  function codeStripHtml() {
    return '<form class="card code-strip" data-code-form><div class="lbl">' + icon('link') + ' Код от учителя<small>Вставьте код или ссылку на тест</small></div>' +
      '<input type="text" name="code" placeholder="Например, T1z…" aria-label="Код теста" autocomplete="off" spellcheck="false">' +
      '<button class="btn primary" type="submit">Открыть тест</button></form>';
  }
  function teacherCardHtml() {
    const s = MS.store.settings();
    const bio = s.bio || 'Здесь собраны тесты для самопроверки, тренажёры и математические игры. Решайте, ошибайтесь, разбирайтесь — и присылайте мне результаты: так я увижу, какие темы стоит повторить на уроке.';
    const tg = (s.telegram || '').replace(/^@/, '').replace(/[^A-Za-z0-9_]/g, '');
    const contacts = [
      tg ? '<a class="btn" href="https://t.me/' + esc(tg) + '" target="_blank" rel="noopener">' + icon('send') + '@' + esc(tg) + '</a>' : '',
      s.phone ? '<a class="btn" href="tel:' + esc(s.phone.replace(/[^\d+]/g, '')) + '">' + icon('phone') + esc(s.phone) + '</a>' : '',
      s.email ? '<a class="btn" href="mailto:' + esc(s.email) + '">' + icon('mail') + esc(s.email) + '</a>' : ''
    ].join('');
    return '<section class="card teacher-card sec" id="about">' +
      (s.photo ? '<img class="avatar" src="' + esc(s.photo) + '" alt="' + esc(s.name) + '">' : '<div class="avatar" aria-hidden="true"><span>' + esc((s.name || 'D').trim().charAt(0).toUpperCase()) + '</span></div>') +
      '<div><div class="kicker">Об учителе</div><h3>' + esc(s.name || 'Diyor') + '</h3><div class="role">' + esc(s.role || 'Учитель математики') + (s.school ? ' · ' + esc(s.school) : '') + '</div>' +
      '<p class="bio">' + esc(bio) + '</p>' + (contacts ? '<div class="contacts">' + contacts + '</div>' : '') + '</div></section>';
  }
  function gameArt(id) {
    if (id === 'blots') {
      const blot = (x, y, r, t, gold) => '<g><path class="' + (gold ? 'red-f' : 'ink-f') + '" d="' + blobPath(x, y, r) + '"/><text class="t" x="' + x + '" y="' + (y + 6) + '" font-size="17" text-anchor="middle">' + t + '</text></g>';
      return '<svg class="art-svg" viewBox="0 0 320 180" aria-hidden="true"><rect class="bg" width="320" height="180"/>' + gridLines(320, 180) +
        '<line x1="0" y1="160" x2="320" y2="160" class="red-s" stroke-dasharray="2 0"/>' +
        blot(70, 52, 30, '7 · 8', false) + blot(170, 98, 32, '45 : 9', false) + blot(258, 46, 30, '13 + 9', true) +
        '<circle class="ink-f" cx="118" cy="30" r="5"/><circle class="ink-f" cx="215" cy="130" r="4"/><circle class="red-f" cx="292" cy="80" r="4"/></svg>';
    }
    if (id === 'sprint') {
      return '<svg class="art-svg" viewBox="0 0 320 180" aria-hidden="true"><rect class="bg" width="320" height="180"/>' + gridLines(320, 180) +
        '<text class="t2" x="160" y="84" font-size="40" text-anchor="middle">6 × 7 = 42</text>' +
        '<circle class="ok-f" cx="118" cy="132" r="22"/><path d="M107 132 l8 8 l15 -16" stroke="#fff" stroke-width="4" fill="none" stroke-linecap="round" stroke-linejoin="round"/>' +
        '<circle class="red-f" cx="202" cy="132" r="22"/><path d="M194 124 l16 16 M210 124 l-16 16" stroke="#fff" stroke-width="4" fill="none" stroke-linecap="round"/>' +
        '<rect class="ink-f" x="40" y="20" width="160" height="6" rx="3"/><rect class="card-f" x="200" y="20" width="80" height="6" rx="3"/></svg>';
    }
    const card = (x, y, t, open) => open
      ? '<g><rect class="card-f" x="' + x + '" y="' + y + '" width="56" height="44" rx="8"/><text class="t2" x="' + (x + 28) + '" y="' + (y + 29) + '" font-size="19" text-anchor="middle">' + t + '</text></g>'
      : '<rect class="ink-f" x="' + x + '" y="' + y + '" width="56" height="44" rx="8"/>';
    let s = '<svg class="art-svg" viewBox="0 0 320 180" aria-hidden="true"><rect class="bg" width="320" height="180"/>' + gridLines(320, 180);
    const open = { 1: '3²', 6: '9' };
    for (let i = 0; i < 8; i++) s += card(30 + (i % 4) * 68, 32 + Math.floor(i / 4) * 62, open[i] || '', !!open[i]);
    return s + '<path class="red-s" d="M118 98 q52 -24 104 30" stroke-dasharray="5 6"/></svg>';
  }
  function gridLines(w, h) { let s = ''; for (let x = 20; x < w; x += 20) s += '<line class="gl" x1="' + x + '" y1="0" x2="' + x + '" y2="' + h + '"/>'; for (let y = 20; y < h; y += 20) s += '<line class="gl" x1="0" y1="' + y + '" x2="' + w + '" y2="' + y + '"/>'; return s; }
  function blobPath(cx, cy, r) {
    const n = 9, pts = [];
    for (let i = 0; i < n; i++) { const a = i / n * Math.PI * 2, k = r * (0.86 + 0.2 * Math.abs(Math.sin(i * 2.7 + cx))); pts.push([cx + Math.cos(a) * k, cy + Math.sin(a) * k * 0.9]); }
    let d = 'M' + ((pts[0][0] + pts[n - 1][0]) / 2).toFixed(1) + ' ' + ((pts[0][1] + pts[n - 1][1]) / 2).toFixed(1);
    for (let i = 0; i < n; i++) { const p = pts[i], q = pts[(i + 1) % n]; d += 'Q' + p[0].toFixed(1) + ' ' + p[1].toFixed(1) + ' ' + ((p[0] + q[0]) / 2).toFixed(1) + ' ' + ((p[1] + q[1]) / 2).toFixed(1); }
    return d + 'Z';
  }
  function gameCardsHtml() {
    return '<div class="game-cards">' + GAMES.map(g => {
      const b = MS.store.best(g.best);
      return '<a class="card game-card" href="#game-' + g.id + '"><span class="art">' + gameArt(g.id) + '</span><span class="body"><h3>' + esc(g.title) + '</h3><p>' + esc(g.desc) + '</p>' +
        (b ? '<span class="best">' + icon('trophy') + ' Рекорд: ' + b + ' ' + g.unit + '</span>' : '') + '</span></a>';
    }).join('') + '</div>';
  }
  function resumeHtml() {
    const at = MS.store.attempt();
    if (!at || !at.questions) return '';
    const done = at.answers.filter(v => v !== null && String(v).trim() !== '').length;
    return '<div class="card resume"><span class="grow"><b>Незаконченный тест: «' + esc(at.title) + '»</b><span class="muted small">Отвечено ' + done + ' из ' + at.questions.length + '</span></span>' +
      '<a class="btn primary" href="#' + esc(MS.quiz.routeFor(at.src)) + '">Продолжить ' + icon('arrowR') + '</a></div>';
  }

  function homePage(page) {
    const s = MS.store.settings();
    const nGen = MS.gen.list().length;
    const grades = [5, 6, 7, 8, 9, 10, 11].map(g => {
      const n = MS.bank.tests.filter(t => t.grades[0] <= g && g <= t.grades[1]).length;
      return '<a class="grade-tile" href="#tests-' + g + '"><b>' + g + '</b><span>класс</span><small>' + n + ' ' + plural(n, 'тест', 'теста', 'тестов') + '</small></a>';
    }).join('');
    page.innerHTML =
      '<section class="hero">' +
        '<div><div class="kicker">' + esc(s.role || 'Учитель математики') + '</div>' +
          '<h1>Математика<br>с <span class="name">' + esc(s.name || 'Diyor') + '<svg viewBox="0 0 200 20" preserveAspectRatio="none" aria-hidden="true"><path class="u-line" d="M3 13 C 50 4, 120 4, 197 10" /></svg></span></h1>' +
          '<p class="lead">Тесты с мгновенной проверкой и разбором, задача дня и математические игры для 5–11 классов. Числа в заданиях каждый раз новые — списать не получится, а научиться можно.</p>' +
          '<div class="row cta"><a class="btn primary lg" href="#tests">' + icon('tests') + 'Выбрать тест</a><a class="btn lg" href="#games">' + icon('games') + 'Играть</a></div>' +
          '<div class="facts"><div class="fact"><b>' + MS.bank.tests.length + '</b><span>готовых тестов</span></div><div class="fact"><b>' + nGen + '</b><span>типов задач</span></div><div class="fact"><b>' + GAMES.length + '</b><span>игры</span></div><div class="fact"><b>5–11</b><span>классы</span></div></div>' +
        '</div>' +
        '<div class="hero-art">' + heroSvg() + '</div>' +
      '</section>' +
      resumeHtml() +
      codeStripHtml() +
      '<div class="home-grid sec">' + dailyHtml() + progressHtml() + '</div>' +
      '<section class="sec"><div class="sec-head"><h2 class="sec-title">Тесты по классам</h2><a href="#tests">Все тесты ' + icon('arrowR') + '</a></div><div class="grades">' + grades + '</div></section>' +
      '<section class="sec"><div class="sec-head"><h2 class="sec-title">Игры</h2><a href="#games">Все игры ' + icon('arrowR') + '</a></div>' + gameCardsHtml() + '</section>' +
      teacherCardHtml();
    bindCodeForm(page);
    bindDaily(page);
  }

  function bindCodeForm(page) {
    const f = $('[data-code-form]', page);
    if (!f) return;
    f.addEventListener('submit', async e => {
      e.preventDefault();
      const v = f.code.value.trim();
      if (!v) { f.code.focus(); return; }
      if (/R1[zp][A-Za-z0-9-]{8,}/.test(v) && !/T1[zp]/.test(v)) { toast('Это код результата — его вставляют в журнал учителя', 'info'); return; }
      const m = v.match(/T1[zp][A-Za-z0-9-]+/);
      if (!m) { toast('Не похоже на код теста. Проверьте, что скопировали его целиком', 'alert'); return; }
      try { await MS.share.readTest(m[0]); root.location.hash = 't-' + m[0]; }
      catch (err) { toast('Код повреждён — попросите учителя прислать его ещё раз', 'alert'); }
    });
  }
  function bindDaily(page) {
    const box = $('[data-daily]', page);
    if (!box) return;
    const p = MS.bank.todayProblem();
    const redraw = () => { box.outerHTML = dailyHtml(); bindDaily(page); };
    const check = () => {
      const inp = $('#daily-ans', box), v = inp.value.trim();
      if (!v) { inp.focus(); return; }
      if (MS.gen.check({ type: 'input', answer: String(p.a) }, v)) {
        const ds = dailyState(); ds.solved[p.day] = true; MS.store.set('daily', ds);
        MS.ui.sfx.ok(); toast('Верно! Так держать', 'check'); redraw();
      } else {
        MS.ui.sfx.bad(); inp.classList.add('wrong'); toast('Пока неверно — попробуйте ещё раз', 'x');
        setTimeout(() => inp.classList.remove('wrong'), 900); inp.select();
      }
    };
    box.addEventListener('click', e => {
      if (e.target.closest('[data-daily-check]')) check();
      else if (e.target.closest('[data-daily-show]')) { const ds = dailyState(); ds.shown[p.day] = true; MS.store.set('daily', ds); redraw(); }
    });
    box.addEventListener('keydown', e => { if (e.key === 'Enter' && e.target.id === 'daily-ans') { e.preventDefault(); check(); } });
  }

  /* ---------- каталог ---------- */
  function testCard(t) {
    const n = MS.bank.count(t), best = MS.quiz.bestFor('b:' + t.id);
    return '<article class="card test-card"><div class="row between"><span class="badge">' + MS.bank.gradeLabel(t.grades) + '</span>' +
      (best !== null ? '<span class="best-mark" title="Ваш лучший результат">' + icon('trophy') + best + '%</span>' : '') + '</div>' +
      '<h3>' + esc(t.title) + '</h3><p>' + esc(t.desc) + '</p>' +
      '<div class="meta"><span>' + icon('tests') + n + ' ' + plural(n, 'задание', 'задания', 'заданий') + '</span><span>' + icon('clock') + t.minutes + ' мин</span></div>' +
      '<a class="btn primary block" href="#test-' + t.id + '">Начать</a></article>';
  }
  function ownCard(t, href, extra) {
    const n = (t.questions || []).length, best = MS.quiz.bestFor(t.key || ('u:' + t.id));
    return '<article class="card test-card"><div class="row between"><span class="badge red">' + esc(t.grade || 'Тест учителя') + '</span>' +
      (best !== null ? '<span class="best-mark">' + icon('trophy') + best + '%</span>' : '') + '</div>' +
      '<h3>' + esc(t.title) + '</h3>' + (t.desc ? '<p>' + esc(t.desc) + '</p>' : '') +
      '<div class="meta"><span>' + icon('tests') + n + ' ' + plural(n, 'задание', 'задания', 'заданий') + '</span><span>' + icon('clock') + (t.minutes ? t.minutes + ' мин' : 'без лимита') + '</span></div>' +
      '<div class="row"><a class="btn primary grow" href="#' + href + '">Начать</a>' + (extra || '') + '</div></article>';
  }
  function testsPage(page) {
    const own = MS.store.tests(), recv = MS.store.get('received', []);
    page.innerHTML =
      '<div class="page-head"><div><h1 class="page-title">Тесты</h1><p class="page-sub">Выберите класс или тему. В каждом тесте — новые числа при каждом запуске, проверка и подробный разбор ошибок.</p></div></div>' +
      codeStripHtml() +
      (own.length ? '<section class="sec"><div class="sec-head"><h2 class="sec-title">Тесты учителя</h2></div><div class="cards">' + own.map(t => ownCard(t, 'test-u-' + t.id)).join('') + '</div></section>' : '') +
      (recv.length ? '<section class="sec"><div class="sec-head"><h2 class="sec-title">Полученные по коду</h2></div><div class="cards">' +
        recv.map(t => ownCard(t, 't-' + t.code, '<button class="btn icon" data-forget="' + esc(t.key) + '" aria-label="Убрать из списка" title="Убрать из списка">' + icon('trash') + '</button>')).join('') + '</div></section>' : '') +
      '<section class="sec"><div class="filters"><div class="chips" role="group" aria-label="Класс">' +
        [0, 5, 6, 7, 8, 9, 10, 11].map(g => '<button class="chip" data-grade="' + g + '" aria-pressed="' + (state.grade === g) + '">' + (g ? g + ' класс' : 'Все') + '</button>').join('') +
      '</div><label class="search">' + icon('search') + '<input type="search" placeholder="Поиск по темам" aria-label="Поиск по темам" value="' + esc(state.q) + '" data-q></label></div>' +
      '<div class="cards" data-list></div></section>';
    const list = $('[data-list]', page);
    const draw = () => {
      const q = state.q.trim().toLowerCase();
      const items = MS.bank.tests.filter(t => (!state.grade || (t.grades[0] <= state.grade && state.grade <= t.grades[1])) &&
        (!q || (t.title + ' ' + t.desc).toLowerCase().includes(q)));
      list.innerHTML = items.length ? items.map(testCard).join('') : '<div class="empty card flat span-all">Ничего не нашлось. Попробуйте другой запрос или выберите «Все».</div>';
    };
    draw();
    page.addEventListener('click', e => {
      const c = e.target.closest('[data-grade]');
      if (c) {
        state.grade = +c.dataset.grade;
        $$('[data-grade]', page).forEach(b => b.setAttribute('aria-pressed', String(+b.dataset.grade === state.grade)));
        draw();
        try { root.history.replaceState(null, '', '#tests' + (state.grade ? '-' + state.grade : '')); } catch (err) { /* без истории */ }
      }
      const f = e.target.closest('[data-forget]');
      if (f) { MS.store.set('received', MS.store.get('received', []).filter(x => x.key !== f.dataset.forget)); route.keepScroll = true; route(); }
    });
    $('[data-q]', page).addEventListener('input', e => { state.q = e.target.value; draw(); });
    bindCodeForm(page);
  }

  /* ---------- запуск тестов ---------- */
  function bankTest(page, id) {
    const t = MS.bank.byId(id);
    if (!t) { notFound(page, 'Такого теста нет'); return 'Тест не найден'; }
    MS.quiz.open(page, {
      key: 'b:' + t.id, title: t.title, kicker: MS.bank.gradeLabel(t.grades), desc: t.desc, minutes: t.minutes, count: MS.bank.count(t),
      generated: true, test: t, src: { kind: 'bank', id: t.id }, mode: 'any', resume: route.resume
    });
    route.resume = false;
    return t.title;
  }
  function ownTest(page, id) {
    const t = MS.store.test(id);
    if (!t) { notFound(page, 'Тест не найден на этом устройстве'); return 'Тест не найден'; }
    MS.quiz.open(page, {
      key: 'u:' + t.id, title: t.title, kicker: t.grade || 'Тест учителя', desc: t.desc, minutes: t.minutes, count: (t.questions || []).length,
      generated: (t.questions || []).some(q => q.type === 'gen'), test: t, src: { kind: 'own', id: t.id }, mode: t.mode, resume: route.resume
    });
    route.resume = false;
    return t.title;
  }
  async function codeTest(page, code) {
    page.innerHTML = '<p class="muted">Открываем тест…</p>';
    let t;
    try { t = await MS.share.readTest(code); } catch (e) { notFound(page, 'Код теста повреждён. Попросите учителя прислать ссылку ещё раз.'); return; }
    if (!page.isConnected) return;
    if (!t.questions.length) { notFound(page, 'В этом тесте нет заданий'); return; }
    const recv = MS.store.get('received', []).filter(x => x.key !== t.key);
    recv.unshift({ key: t.key, code, title: t.title, grade: t.grade, desc: t.desc, minutes: t.minutes, questions: t.questions.map(q => ({ type: q.type })) });
    MS.store.set('received', recv.slice(0, 20));
    doc.title = t.title + ' — ' + SITE;
    MS.quiz.open(page, {
      key: t.key, title: t.title, kicker: t.grade || 'Тест от учителя', desc: t.desc, minutes: t.minutes, count: t.questions.length,
      generated: t.questions.some(q => q.type === 'gen'), test: t, src: { kind: 'code', code }, mode: t.mode, resume: route.resume
    });
    route.resume = false;
  }
  function notFound(page, msg) {
    page.innerHTML = '<div class="card empty">' + icon('alert') + '<h2 class="sec-title">Упс</h2><p>' + esc(msg) + '</p><p class="mt"><a class="btn primary" href="#tests">К тестам</a></p></div>';
  }

  /* ---------- игры ---------- */
  function gamesPage(page) {
    page.innerHTML = '<div class="page-head"><div><h1 class="page-title">Игры</h1><p class="page-sub">Устный счёт, внимание и память. Рекорды сохраняются на этом устройстве — попробуйте побить свой.</p></div></div>' +
      gameCardsHtml() +
      '<section class="sec card"><div class="sec-head"><h2 class="sec-title">Зачем играть на уроке математики</h2></div>' +
      '<ol class="how"><li><b>Кляксы</b> — быстрый устный счёт: сложение, вычитание, таблица умножения, деление, уравнения.</li>' +
      '<li><b>Верно или неверно</b> — внимание и прикидка: заметить ошибку бывает сложнее, чем посчитать.</li>' +
      '<li><b>Пары</b> — связь между записями: степень и её значение, дробь и десятичная запись, процент и доля.</li>' +
      '<li>Игры работают и с клавиатуры, и на телефоне. Звук можно выключить кнопкой в игре.</li></ol></section>';
  }
  function gamePage(page, id) {
    const g = GAMES.find(x => x.id === id), mod = MS.games && MS.games[id];
    page.innerHTML = '<div class="game-wrap"><div class="game-head"><h1 class="page-title">' + esc(g.title) + '</h1><a class="back" href="#games">' + icon('arrowL') + 'Все игры</a></div><div data-game></div></div>';
    if (mod) current = mod.mount($('[data-game]', page), { best: g.best });
    return g.title;
  }

  /* ---------- старт ---------- */
  function start(data) {
    data = data || {};
    try { if (data.attempt && !MS.store.attempt()) MS.store.saveAttempt(data.attempt); } catch (e) { /* без восстановления */ }
    drawNav();
    applyTeacherName();
    doc.addEventListener('click', e => {
      const sk = e.target.closest('[data-skip]');
      if (sk) { e.preventDefault(); const m = $('#app'); m.focus(); return; }
    });
    root.addEventListener('hashchange', () => { applyTeacherName(); route(); });
    root.addEventListener('mdiyor:settings', applyTeacherName);
    if (data.running) route.resume = true;
    route.keepScroll = !!data.y;
    route();
    if (data.y) setTimeout(() => root.scrollTo(0, data.y), 50);
    try {
      if (root.claude && root.claude.hot && root.claude.hot.snapshot) {
        root.claude.hot.snapshot(() => ({ attempt: MS.store.attempt(), running: !!$('.qbar'), y: root.scrollY }));
      }
    } catch (e) { /* среда без горячей перезагрузки */ }
  }
  MS.app = { route, GAMES, blobPath };
  const hot = root.claude && root.claude.hot;
  if (hot && hot.ready) hot.ready(start); else start((hot && hot.data) || {});
})(window);
